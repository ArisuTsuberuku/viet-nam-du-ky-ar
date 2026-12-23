"""Bộ dựng khối địa danh v3: hình học bằng numpy, đổ bóng khuất (AO) nướng vào màu đỉnh, nền nướng thành một ảnh riêng,
xuất GLB lượng tử hoá. Đơn vị dựng: 1 = 1 cm trên khay 156 x 124 (nhân 0,01 khi xuất). Trục Y hướng lên, mặt tiền nhìn về +Z.
Cần Python có numpy, scipy, Pillow và mathutils (đi kèm Blender/bpy)."""
import os,io,json,math,struct,zlib
import numpy as np
np.seterr(divide='ignore',invalid='ignore')
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from noise import fbm,sm,normal
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'tex')+'/'
HX,HZ=78.,62.; DE=4.5      # nua khay; be day khay
A=np.array; pi=math.pi
def hx(c):
    if isinstance(c,str): return A([int(c[i:i+2],16)/255 for i in(1,3,5)])
    return A(c,float)
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def nrm(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ry(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
def font(sz,bold=True,serif=False):
    n=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    for d in('/usr/share/fonts/truetype/dejavu/','C:/Windows/Fonts/'):
        for f in(n,'timesbd.ttf' if serif else 'arialbd.ttf'):
            if os.path.exists(d+f): return ImageFont.truetype(d+f,sz)
    return ImageFont.load_default()
# vat lieu: ten -> (anh, anh phap tuyen, o anh rong bao nhieu cm, nham, kim loai, kieu)
MAT={
 'vua':('vua','vua_n',26,.86,0,''),'vuacu':('vuacu','vuacu_n',34,.92,0,''),'gach':('gach','gach_n',13,.9,0,''),'da':('da','da_n',26,.9,0,''),
 'datho':('datho','datho_n',22,.92,0,''),'ngoi':('ngoi','ngoi_n',12,.74,0,''),'ngoiong':('ngoiong','ngoiong_n',12,.74,0,''),'go':('go','go_n',14,.62,0,''),
 'tranh':('tranh','tranh_n',17,.95,0,''),'lat':('lat',None,16,.7,0,''),'co':('co',None,30,1,0,''),'nuoc':('nuoc','nuoc_n',40,.30,.0,''),'tron':(None,None,1,.55,0,''),'kim':(None,None,1,.34,.75,''),'son':(None,None,1,.36,.08,''),'nhua':(None,None,1,.85,0,''),'bong':(None,None,1,.18,.05,''),
 'la':('la',None,1,.85,0,'mask'),'lanho':('lanho',None,1,.85,0,'mask'),'lathong':('lathong',None,1,.85,0,'mask'),'taudua':('taudua',None,1,.8,0,'mask'),
 'at':('@at',None,1,.7,0,''),'atm':('@at',None,1,.7,0,'mask'),'nen':('@nen',None,1,.95,0,''),'den':(None,None,1,.5,0,'glow')}
class S:
    def __init__(s,ten,seed=1):
        s.ten=ten; s.T=[]; s.M=[(np.eye(3),np.zeros(3))]; s.g='CORE_MAIN'; s.r=np.random.default_rng(seed); s.cells=[]; s.G=None; s.noao=False; s.seed=seed; s.jit=.0; s.sc=1.35; s.used=None; s.only=(); s.imgs={}; s.loi=4.6; s.tint={}; s.tenmat={}; s.tienmat='MAT_V3_'
    # --- he toa do long nhau
    def at(s,x=0,y=0,z=0,r=0,k=1.,R=None):
        s2=s
        class C:
            def __enter__(c):
                R0,t0=s2.M[-1]; Rm=(ry(r) if R is None else R)*(k if np.isscalar(k) else A(k)); s2.M.append((R0@Rm,R0@A([x,y,z],float)+t0))
            def __exit__(c,*a): s2.M.pop()
        return C()
    def env(s):
        s2=s
        class C:
            def __enter__(c): c.g=s2.g; s2.g='ENV_SURROUND'
            def __exit__(c,*a): s2.g=c.g
        return C()
    def add(s,m,P,N,U,col,ao=1.,flip=False):
        """P,N (n,3,3); U (n,3,2) theo cm; col mau sRGB (3,) hoac (n,3,3)"""
        P=np.asarray(P,float); N=np.asarray(N,float); R,t=s.M[-1]
        if len(P)==0: return
        P=P@R.T+t; Ni=np.linalg.inv(R); N=nrm(N@Ni)
        if np.linalg.det(R)<0: flip=not flip
        if flip: P=P[:,::-1];N=N[:,::-1]; U=None if U is None else np.asarray(U)[:,::-1]
        c=hx(col) if isinstance(col,str) else np.asarray(col,float); C=np.broadcast_to(c,P.shape).copy(); C=C[:,::-1].copy() if flip and c.ndim==3 else C
        if s.jit: C*=1+s.r.uniform(-s.jit,s.jit)
        s.T.append((s.g,m,P,N,np.zeros(P.shape[:2]+(2,)) if U is None else np.asarray(U,float),C,ao))
    # --- mat luoi
    def grid(s,m,X,col,U=None,N=None,ao=1.,flip=False,smooth=False):
        """X (a,b,3) luoi diem; chieu (a tang) x (b tang) la phap tuyen"""
        X=np.asarray(X,float); a,b=X.shape[:2]
        if N is None and smooth:
            du=np.gradient(X,axis=0) if a>1 else 0; dv=np.gradient(X,axis=1); N=nrm(np.cross(du,dv))
        def tr(Z): return np.concatenate([np.stack([Z[:-1,:-1],Z[1:,:-1],Z[1:,1:]],2).reshape(-1,3,Z.shape[-1]),np.stack([Z[:-1,:-1],Z[1:,1:],Z[:-1,1:]],2).reshape(-1,3,Z.shape[-1])])
        P=tr(X); 
        if N is None: n=nrm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); n2=np.repeat(n[:,None],3,1)
        else: n2=tr(np.broadcast_to(N,X.shape))
        ok=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-7
        Uu=None if U is None else tr(np.asarray(U,float))[ok]; C=col if isinstance(col,str) or np.ndim(col)==1 else tr(np.asarray(col))[ok]
        if flip: n2=-n2
        s.add(m,P[ok],n2[ok],Uu,C,ao,flip)
    def quad(s,m,a,b,c,d,col,sub=11,uv=None,ao=1.,both=False,uo=(0,0)):
        """a b c d nguoc chieu kim dong ho nhin tu ngoai; a->b la ngang (u), a->d la doc (v)"""
        a,b,c,d=(A(p,float) for p in(a,b,c,d)); w=max(np.linalg.norm(b-a),np.linalg.norm(c-d)); h=max(np.linalg.norm(d-a),np.linalg.norm(c-b)); sub=sub*s.sc; nu=max(1,round(w/sub)); nv=max(1,round(h/sub))
        u=np.linspace(0,1,nu+1)[:,None,None]; v=np.linspace(0,1,nv+1)[None,:,None]; X=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v
        if uv is None: U=np.concatenate([np.broadcast_to(u*w+uo[0],X.shape[:2]+(1,)),np.broadcast_to(-v*h+uo[1],X.shape[:2]+(1,))],2)
        else: u0,v0,u1,v1=uv; U=np.concatenate([np.broadcast_to(u0+(u1-u0)*u,X.shape[:2]+(1,)),np.broadcast_to(v1+(v0-v1)*v,X.shape[:2]+(1,))],2)
        s.grid(m,X,col,U,ao=ao)
        if both: s.grid(m,X,col,U,ao=ao,flip=True)
    def box(s,m,x,y,z,w,h,d,col,sub=11,top=True,bot=False,topm=None,topc=None,b=0.,taper=0.,ao=1.):
        """hop dat day o y, tam (x,z); b vat canh; taper thu nho dinh"""
        w2,d2=w/2,d/2; w3,d3=w2-taper,d2-taper
        if b>0:
            s.loft(m,[(-w2,-d2),(w2,-d2),(w2,d2),(-w2,d2)],[(0,0),(0,h-b),(-b,h)],col,x,y,z,sub=sub); s.poly(topm or m,[(x-w2+b,z-d2+b),(x+w2-b,z-d2+b),(x+w2-b,z+d2-b),(x-w2+b,z+d2-b)],y+h,topc or col); 
            if bot: s.poly(m,[(x-w2,z-d2),(x+w2,z-d2),(x+w2,z+d2),(x-w2,z+d2)],y,col,up=False)
            return
        q=lambda sx,sz,t:(x+sx*(w3 if t else w2),y+(h if t else 0),z+sz*(d3 if t else d2)); Q=lambda a,b_,c,e,**k:s.quad(m,a,b_,c,e,col,sub,ao=ao,**k)
        Q(q(-1,1,0),q(1,1,0),q(1,1,1),q(-1,1,1),uo=(x,-y)); Q(q(1,-1,0),q(-1,-1,0),q(-1,-1,1),q(1,-1,1),uo=(x,-y)); Q(q(1,1,0),q(1,-1,0),q(1,-1,1),q(1,1,1),uo=(z,-y)); Q(q(-1,-1,0),q(-1,1,0),q(-1,1,1),q(-1,-1,1),uo=(z,-y))
        if top: s.quad(topm or m,q(-1,1,1),q(1,1,1),q(1,-1,1),q(-1,-1,1),topc or col,sub,ao=ao)
        if bot: s.quad(m,q(-1,-1,0),q(1,-1,0),q(1,1,0),q(-1,1,0),col,sub,ao=ao)
    def poly(s,m,pts,y,col,up=True,ao=1.,sub=None):
        """da giac (x,z) nam ngang, cat tai (ear clipping)"""
        p=[A(q,float) for q in pts]; ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
        if ar<0: p=p[::-1]
        T=ear(p); P=A([[ (q[0],y,q[1]) for q in t] for t in T],float); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1]; 
        f=(n>0)!=up; P[f]=P[f][:,::-1]
        for _ in range(0 if not sub else 6):
            e=np.linalg.norm(P-np.roll(P,-1,1),axis=2).max(1); big=e>sub
            if not big.any(): break
            q=P[big]; k=np.linalg.norm(q-np.roll(q,-1,1),axis=2).argmax(1); i=np.arange(len(q)); a,b,c=q[i,k],q[i,(k+1)%3],q[i,(k+2)%3]; M=(a+b)/2; P=np.concatenate([P[~big],np.stack([a,M,c],1),np.stack([M,b,c],1)])
        N=np.zeros_like(P); N[...,1]=1 if up else -1; s.add(m,P,N,P[...,[0,2]],col,ao)
    def loft(s,m,poly,prof,col,x=0,y=0,z=0,sub=14,smooth=False,cap=False,capm=None,capc=None,botcap=False,ao=1.,cols=None):
        """quet mat cat [(lech ra ngoai, cao)] quanh da giac loi (x,z); goc noi chuan nhu phao chi"""
        p=A(poly,float); n=len(p); ar=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n)); p=p if ar>0 else p[::-1]
        e=nrm(np.roll(p,-1,0)-p); on=np.stack([e[:,1],-e[:,0]],1); mi=[]
        for i in range(n):
            a,b=on[i-1],on[i]; q=a+b; mi.append(q/max(q@b,1e-6))
        mi=A(mi); ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))])
        for j in range(len(prof)-1):
            (o0,h0),(o1,h1)=prof[j],prof[j+1]; c=col if cols is None else cols[j]
            sv=sum(math.hypot(prof[k+1][0]-prof[k][0],prof[k+1][1]-prof[k][1]) for k in range(j))
            for i in range(n):
                k=(i+1)%n; a0,b0=p[i]+mi[i]*o0,p[k]+mi[k]*o0; a1,b1=p[i]+mi[i]*o1,p[k]+mi[k]*o1
                s.quad(m,(b0[0]+x,y+h0,b0[1]+z),(a0[0]+x,y+h0,a0[1]+z),(a1[0]+x,y+h1,a1[1]+z),(b1[0]+x,y+h1,b1[1]+z),c,sub,uo=(ln[i],-y-h0),ao=ao)
        if cap: s.poly(capm or m,[tuple(q+mi[i]*prof[-1][0]+A([x,z])) for i,q in enumerate(p)],y+prof[-1][1],capc or col,sub=sub*1.6 if sub else None)
        if botcap: s.poly(m,[tuple(q+mi[i]*prof[0][0]+A([x,z])) for i,q in enumerate(p)],y+prof[0][1],col,up=False)
    def rect(s,w,d,c=0):
        a,b=w/2,d/2
        return [(-a,-b),(a,-b),(a,b),(-a,b)] if not c else [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    def ngon(s,r,n=8,a0=None): a0=pi/n if a0 is None else a0; return [(r*math.sin(a0+2*pi*i/n),r*math.cos(a0+2*pi*i/n)) for i in range(n)]
    def lathe(s,m,prof,x=0,y=0,z=0,seg=12,col='#ffffff',crease=40,ao=1.,cols=None,k=(1,1)):
        pr=A(prof,float); d=np.diff(pr,axis=0); L=np.hypot(*d.T); sn=np.stack([d[:,1],-d[:,0]],1)/np.maximum(L,1e-9)[:,None]; th=np.linspace(0,2*pi,seg+1); cu=np.concatenate([[0],np.cumsum(L)]); rm=max(pr[:,0].max(),.1)
        def vn(i,e):
            a=sn[i]; o=i-1 if e==0 else i+1
            if 0<=o<len(sn) and a@sn[o]>math.cos(math.radians(crease)): return nrm(a+sn[o])
            return a
        for i in range(len(pr)-1):
            X=[];N=[];U=[]
            for e in(0,1):
                r,h=pr[i+e]; n=vn(i,e); X.append(np.stack([np.sin(th)*r*k[0]+x,np.full_like(th,y+h),np.cos(th)*r*k[1]+z],1)); N.append(np.stack([np.sin(th)*n[0],np.full_like(th,n[1]),np.cos(th)*n[0]],1)); U.append(np.stack([th*rm,np.full_like(th,-cu[i+e])],1))
            s.grid(m,np.stack(X,1),col if cols is None else cols[i],np.stack(U,1),N=np.stack(N,1),ao=ao)
    def tube(s,m,pts,r,col,seg=6,cap=True,ao=1.,k=1.):
        """ong theo duong; r so hoac danh sach"""
        P=A(pts,float); n=len(P); r=np.broadcast_to(r,(n,)); t=nrm(np.gradient(P,axis=0)) ; up=A([0,1.,0]) if abs(t[0][1])<.9 else A([1.,0,0]); a=[];b=[]
        for i in range(n): x=nrm(np.cross(up,t[i])); y=np.cross(t[i],x); up=y; a.append(x);b.append(y)
        th=np.linspace(0,2*pi,seg+1); N=np.cos(th)[None,:,None]*A(a)[:,None]+np.sin(th)[None,:,None]*A(b)[:,None]; X=P[:,None]+N*A(r)[:,None,None]*A([1,k,1]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); U=np.stack(np.broadcast_arrays(L[:,None],(th*r.max())[None]),2)
        s.grid(m,X,col,U,N=N,ao=ao)
        if cap:
            for i,sg in((0,-1),(-1,1)):
                if r[i]>.05: q=X[i,:-1]; T=[[q[0],q[j],q[j+1]] for j in range(1,seg-1)]; T=A(T); T=T if sg>0 else T[:,::-1]; T=T[:,::1]; s.add(m,T,np.broadcast_to(t[i]*sg,T.shape),None,col,ao)
    def bar(s,m,a,b,w,col,h=None,sub=20,up=(0,1,0),ao=1.):
        """thanh chu nhat tu a den b"""
        a,b=A(a,float),A(b,float); h=h or w; t=nrm(b-a); x=np.cross(up,t); x=nrm(x if np.linalg.norm(x)>1e-3 else np.cross((1,0,0),t)); y=np.cross(t,x); q=[x*w/2+y*h/2,-x*w/2+y*h/2,-x*w/2-y*h/2,x*w/2-y*h/2]
        for i in range(4): j=(i+1)%4; s.quad(m,a+q[j],b+q[j],b+q[i],a+q[i],col,sub,ao=ao)
        s.quad(m,a+q[3],a+q[2],a+q[1],a+q[0],col,99,ao=ao); s.quad(m,b+q[0],b+q[1],b+q[2],b+q[3],col,99,ao=ao)
    def silh(s,m,pts,col,t=1.,side=True,ao=1.):
        """tam cat hinh (x,y) day t, dat o z=0"""
        p=[A(q,float) for q in pts]; ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); p=p if ar>0 else p[::-1]; T=ear(p)
        P=A([[(q[0],q[1],t/2) for q in k] for k in T],float); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,2]; P[n<0]=P[n<0][:,::-1]; N=np.zeros_like(P);N[...,2]=1; s.add(m,P,N,P[...,:2]*A([1,-1]),col,ao)
        Q=P[:,::-1]*A([1,1,-1]); s.add(m,Q,-N,Q[...,:2]*A([1,-1]),col,ao)
        if side:
            for i in range(len(p)): a,b=p[i],p[(i+1)%len(p)]; s.quad(m,(a[0],a[1],t/2),(a[0],a[1],-t/2),(b[0],b[1],-t/2),(b[0],b[1],t/2),col,99,ao=ao)
    # --- tuong co cua
    def wall(s,m,w,h,t,ops,col,trim=None,sub=11,back=True,y0=0.,fill=None,seg=8,tm='vua',rev=None,top=False,dau=True):
        """tuong mat truoc o z=0, day t ve -z, tam x=0. ops: dict(x,w,h(chan vom),y=0,k='vom'|'nhon'|'dai'|'vuong',f=(vat lieu cua, mau, uv)|None,trim=be rong phao)"""
        ops=sorted(ops,key=lambda o:o['x']); X=[-w/2]; 
        def arch(o,n=seg):
            x,ww,hh,y=o['x'],o['w'],o['h'],o.get('y',0); k=o.get('k','vom'); a=np.linspace(-1,1,n+1)
            if k=='vom': yy=np.sqrt(np.clip(1-np.sin(a*pi/2)**2,0,1))*ww/2*o.get('dai',1); xx=np.sin(a*pi/2)
            elif k=='nhon': xx=np.concatenate([np.linspace(-1,0,n//2+1),np.linspace(0,1,n//2+1)[1:]]); yy=np.sqrt(np.clip(4-(1+np.abs(xx))**2,0,9))*ww/2
            else: xx=A([-1.,1.]); yy=A([0.,0.])
            return x+xx*ww/2,y+hh+yy
        def face(z,fl):
            cx=-w/2
            def strip(xs,lo,hi):
                xs=A(xs,float); lo=np.broadcast_to(lo,xs.shape); hi=np.broadcast_to(hi,xs.shape); nv=max(1,round((hi-lo).max()/sub)); v=np.linspace(0,1,nv+1)[None]; Y=lo[:,None]*(1-v)+hi[:,None]*v; Xx=np.broadcast_to(xs[:,None],Y.shape); P=np.stack([Xx,Y+y0,np.full_like(Y,z)],2); N=np.zeros_like(P); N[...,2]=-1 if fl else 1; s.grid(m,P,col,np.stack([Xx,-Y-y0],2),N=N*(-1 if fl else 1),flip=fl)
            def full(a,b):
                if b-a>1e-3: strip(np.linspace(a,b,max(1,round((b-a)/sub))+1),0,h)
            for o in ops:
                ax,ay=arch(o); full(cx,ax[0]); strip(ax,ay,h)
                if o.get('y',0)>0: strip([ax[0],ax[-1]],0,o['y'])
                cx=ax[-1]
            full(cx,w/2)
        face(0,False)
        if back: face(-t,True)
        if dau: s.quad(m,(w/2,y0,0),(w/2,y0,-t),(w/2,y0+h,-t),(w/2,y0+h,0),col,sub); s.quad(m,(-w/2,y0,-t),(-w/2,y0,0),(-w/2,y0+h,0),(-w/2,y0+h,-t),col,sub)
        if top: s.quad(m,(-w/2,y0+h,0),(w/2,y0+h,0),(w/2,y0+h,-t),(-w/2,y0+h,-t),col,sub)
        for o in ops:
            ax,ay=arch(o); y=o.get('y',0); rx_=np.concatenate([[ax[0]],ax,[ax[-1]]]); ry_=np.concatenate([[y],ay,[y]])+y0; td=o.get('t',t); q=np.stack([np.stack([rx_,ry_,np.full_like(rx_,0.)],1),np.stack([rx_,ry_,np.full_like(rx_,-td)],1)],1); s.grid(m,q,o.get('rc',rev or col),np.stack([np.stack([ry_,rx_*0],1),np.stack([ry_,rx_*0-td],1)],1),flip=True)
            if y>0: s.quad(m,(ax[0],y+y0,0),(ax[-1],y+y0,0),(ax[-1],y+y0,-td),(ax[0],y+y0,-td),rev or col,sub)
            f=o.get('f',fill)
            if f:
                mm,cc,uv=(f+(None,))[:3]; z=-o.get('in',min(t*.6,2.)); xs=ax; lo=np.full_like(xs,y+y0); hi=ay+y0; Yt=hi.max(); u=(xs-xs[0])/(xs[-1]-xs[0]); P=np.stack([np.stack([xs,lo,np.full_like(xs,z)],1),np.stack([xs,hi,np.full_like(xs,z)],1)],1)
                if uv: uv=s.uv(uv) if isinstance(uv,str) else uv; U=np.stack([np.stack([uv[0]+(uv[2]-uv[0])*u,np.full_like(u,uv[3])],1),np.stack([uv[0]+(uv[2]-uv[0])*u,uv[3]+(uv[1]-uv[3])*(hi-lo)/(Yt-lo)],1)],1)
                else: U=np.stack([np.stack([xs,-lo],1),np.stack([xs,-hi],1)],1)
                N=np.zeros_like(P);N[...,2]=1; s.grid(mm,P,cc,U,N=N)
            tr=o.get('trim',trim)
            if tr:
                tw,tz,tc=(tr+('#ffffff',))[:3]; cxx=o['x']; cen=y+o['h']
                out=[]
                for i in range(len(rx_)):
                    X0,Y0=rx_[i],ry_[i]-y0
                    if Y0<=cen+1e-6 or o.get('k')=='vuong' : dv=A([np.sign(X0-cxx),1. if (o.get('k')=='vuong' and Y0>y+.01) else 0.])
                    elif o.get('k')=='nhon': dv=nrm(A([X0-cxx,(Y0-cen)*.8+.3*o['w']*(abs(X0-cxx)<.01)]))
                    else: dv=nrm(A([X0-cxx,Y0-cen]))
                    out.append((X0+dv[0]*tw,Y0+dv[1]*tw+y0))
                out=A(out); I=np.stack([rx_,ry_],1); z1=np.full((len(I),1),tz); z0=np.zeros((len(I),1)); a=np.concatenate([I,z0],1); b=np.concatenate([I,z1],1); c=np.concatenate([out,z1],1); d=np.concatenate([out,z0],1)
                vv=[b,c,d] if tz<=.5 else [a,b,c,d]; s.grid(tm,np.stack(vv,1),tc,np.stack([np.stack([I[:,1],I[:,0]*0+k],1) for k in range(len(vv))],1),flip=True)
    # --- mai ngoi
    def roof(s,outer,inner,y,h,col,m='ngoi',lift=3.,cong=1.35,over=0.,sub=5,nv=5,pw=3.2,day=1.1,soffit='#5a3a26',lipc=None,hip=None,hipr=.9,sides=None,x=0,z=0,dao=True,sofm='go',nu0=4):
        """mai cong tong quat: tu mep (da giac outer) len dinh (inner cung so dinh). lift nang goc dao, cong do vong long mai. hip mau bo dai"""
        O=A(outer,float); I=A(inner,float); n=len(O); ar=sum(O[i][0]*O[(i+1)%n][1]-O[(i+1)%n][0]*O[i][1] for i in range(n))
        if ar<0: O=O[::-1]; I=I[::-1]
        O=O+A([x,z]); I=I+A([x,z]); col=hx(col); out=[]
        cen=O.mean(0)
        for i in range(n):
            a,b,c,d=O[i],O[(i+1)%n],I[(i+1)%n],I[i]; L=np.linalg.norm(b-a); nu=max(nu0,round(L/sub)); nu+=nu%2; u=np.linspace(-1,1,nu+1); u=np.sign(u)*(1-(1-np.abs(u))**1.25); uu=(u+1)/2; v=np.linspace(0,1,nv+1); V,Uu=np.meshgrid(v,uu); F=np.abs(Uu*2-1)
            g=(1-V)**1; ex=lift*F**pw*(1-V)**2.2
            B=(a*(1-Uu[...,None])+b*Uu[...,None])*(1-V[...,None])+(d*(1-Uu[...,None])+c*Uu[...,None])*V[...,None]
            # goc dao vuon ra
            od=nrm(B-cen); B=B+od*(ex*.45)[...,None]
            Y=y+h*V**cong+ex; X=np.stack([B[...,0],Y,B[...,1]],2)
            e=nrm(b-a); uc=(B-a)@e; sl=np.concatenate([np.zeros((len(uu),1)),np.cumsum(np.linalg.norm(np.diff(X,axis=1),axis=2),axis=1)],1); Ut=np.stack([uc,-sl],2)
            if sides is None or i in sides:
                Co=col*(1-.10*(1-V[...,None])*1)*(1+.06*np.sin(uc*1.7+i)[...,None]); s.grid(m,X,Co,Ut,smooth=True,flip=False) if ccw(X) else s.grid(m,X,Co,Ut,smooth=True,flip=True)
                X2=X.copy(); X2[...,1]-=day; lp=np.stack([X2[:,0],X[:,0]],1); s.grid('ngoi' if m!='ngoi' else m,lp,hx(lipc) if lipc is not None else col*.8,np.stack([np.stack([uc[:,0],uc[:,0]*0],1),np.stack([uc[:,0],uc[:,0]*0-day],1)],1),flip=not ccw2(lp,cen))
                if soffit: k=max(2,nv//2+1); X3=X2[:,:k]; s.grid(sofm,X3,soffit,np.stack([sl[:,:k],uc[:,:k]],2),smooth=True,flip=ccw(X3))
            out.append(X)
        if hip is not None:
            for i in range(n):
                q=out[i][0]+A([0,hipr*.55,0]); 
                if dao: t0=nrm(q[0]-q[1]); q=np.concatenate([[q[0]+t0*hipr*2.6+A([0,hipr*2.4,0]),q[0]+t0*hipr*1.4+A([0,hipr*.9,0])],q]); r=np.concatenate([[hipr*.25,hipr*.7],np.full(len(q)-2,hipr)])
                else: r=hipr
                s.tube('vua',q,r,hip,seg=5 if hipr>.6 else 3,cap=hipr>.6)
        return out
    def ridge(s,w,y,z,col,r=1.3,cong=1.2,ends='kim',mid=None,x=0,ax='x',m='vua'):
        """bo noc theo truc x, hai dau vuon len, co con kim va mat troi o giua"""
        with s.at(x,0,z,0 if ax=='x' else 90):
            xs=np.linspace(-w/2,w/2,9); P=np.stack([xs,y+cong*np.abs(xs/(w/2))**3,xs*0],1); s.tube(m,P,r,col,seg=6,k=1.25)
            k=r/1.3
            if ends=='kim':
                for sg in(-1,1):
                    with s.at(sg*w/2,y+cong,0,0,(sg*k,k,k)): s.silh(m,[(-3.4,-.6),(.6,-.8),(1.6,.8),(1.2,2.4),(2.4,3.6),(2.2,5.6),(.4,6.6),(-.8,5.8),(.5,5.0),(.2,3.8),(-1.4,3.4),(-3.0,1.4)],col,1.5)
            if mid=='nguyet':
                with s.at(0,y+r,0,0,k):
                    s.lathe_x(m,0,3.2,0,2.0,.9,col)
                    for a in range(-60,61,24): t=math.radians(a); s.silh(m,[(math.sin(t-.13)*2,3.2+math.cos(t-.13)*2),(math.sin(t+.13)*2,3.2+math.cos(t+.13)*2),(math.sin(t)*3.5,3.2+math.cos(t)*3.5)],col,.5)
                    for sg in(-1,1):
                        with s.at(sg*3.2,0,0,0,(sg,1,1)): s.dragon(m,col)
    def dragon(s,m,col,L=13.,t=1.1):
        """rong uon luon tren bo noc (cat hinh day), dau quay ve goc"""
        n=15; u=np.linspace(0,1,n); x=u*L; y=1.0+1.5*np.sin(u*pi*2.6+.4)*(1-.35*u)+.5; w=1.15*(1-u)**.6+.18; up=[(x[i],y[i]+w[i]) for i in range(n)]; dn_=[(x[i],y[i]-w[i]) for i in range(n)]
        s.silh(m,[(-2.2,3.2),(-2.6,4.2),(-1.0,4.9),(-.6,6.0),(.6,4.6)]+up+dn_[::-1]+[(-.8,2.0)],col,t)
        for i in(2,5,8,11): s.silh(m,[(x[i]-.6,y[i]+w[i]*.8),(x[i]+.6,y[i]+w[i]*.8),(x[i]+.9,y[i]+w[i]+1.3)],col,.5)
    def lathe_x(s,m,x,y,z,r,t,col,seg=14):
        a=np.linspace(0,2*pi,seg+1)[:-1]; s2=[(x+r*math.cos(q),y+r*math.sin(q)) for q in a]
        with s.at(0,0,z): s.silh(m,s2,col,t)
    # --- cac chi tiet lap
    def stairs(s,m,x,y0,y1,z0,z1,w,n,col,cheek=0,cc=None,ch=2.,cm=None):
        """bac thang tu z0 (thap, phia truoc) den z1; cheek be rong tuong lan can"""
        dy=(y1-y0)/n; dz=(z1-z0)/n
        for i in range(n):
            zz=z0+dz*i; yb=y0+dy*i; s.quad(m,(x-w/2,yb,zz),(x+w/2,yb,zz),(x+w/2,yb+dy,zz),(x-w/2,yb+dy,zz),col,20) if dz<0 else s.quad(m,(x+w/2,yb,zz),(x-w/2,yb,zz),(x-w/2,yb+dy,zz),(x+w/2,yb+dy,zz),col,20)
            a,b=(zz,zz+dz) if dz<0 else (zz+dz,zz); s.quad(m,(x-w/2,yb+dy,a),(x+w/2,yb+dy,a),(x+w/2,yb+dy,b),(x-w/2,yb+dy,b),col,20)
        for sg in(-1,1):
            if cheek:
                X=x+sg*(w/2+cheek/2); q=[(X-cheek/2,z) for z in(z0,z1)]
                za,zb=z0-(dz)*.6,z1; Yt=lambda z:y0+(y1-y0)*(z-z0)/(z1-z0)+ch
                M=cm or m; c=cc or col; f=1 if dz<0 else -1
                xa,xb=X-cheek/2,X+cheek/2; A0=(za,y0);T0=(za,max(y0+ch*.9,Yt(za)));T1=(zb,y1+ch)
                for xx_,fl in((xb,1),(xa,-1)):
                    P=[(xx_,y0,za),(xx_,y0,zb),(xx_,T1[1],zb),(xx_,T0[1],za)]
                    if fl*f<0: P=[P[1],P[0],P[3],P[2]]
                    s.quad(M,*P,c,10)
                P=[(xa,T0[1],za),(xb,T0[1],za),(xb,T1[1],zb),(xa,T1[1],zb)]; P=P if f>0 else [P[1],P[0],P[3],P[2]]; s.quad(M,*P,c,10)
                P=[(xa,y0,za),(xb,y0,za),(xb,T0[1],za),(xa,T0[1],za)]; P=P if f>0 else [P[1],P[0],P[3],P[2]]; s.quad(M,*P,c,10)
    def rail(s,pts,y,h,col,cell='contien',post=None,closed=False,pw=1.7,cap=True,pm='vua',tile=None,every=None,knob=True,capw=1.5):
        """lan can: dai co hoa van (o trong at), tay vin, tru"""
        p=[A(q,float) for q in pts]; seg=list(zip(p,p[1:]+([p[0]] if closed else []))); 
        for a,b in seg[:len(p) if closed else len(p)-1]:
            L=np.linalg.norm(b-a); u=s.uvw(cell); rep=u['w']/u['h']*h*.86 if tile is None else tile; k=max(1,round(L/rep)); e=(b-a)/k
            for i in range(k):
                q0,q1=a+e*i,a+e*(i+1); s.quad('atm',(q0[0],y,q0[1]),(q1[0],y,q1[1]),(q1[0],y+h*.86,q1[1]),(q0[0],y+h*.86,q0[1]),col,99,uv=u['uv'],both=True)
            if cap: s.bar(pm,(a[0],y+h*.92,a[1]),(b[0],y+h*.92,b[1]),capw,col,h=h*.16,sub=30)
            m=max(1,round(L/(every or 1e9))) if every else 1
            if post is not None:
                for i in range(m+1):
                    q=a+(b-a)*i/m; s.box(pm,q[0],y,q[1],pw,h*1.12,pw,post or col,sub=30); 
                    if knob: s.lathe(pm,[(pw*.62,0),(pw*.66,h*.07),(pw*.3,h*.12),(pw*.52,h*.24),(pw*.34,h*.36),(0,h*.44)],q[0],y+h*1.12,q[1],6,post or col)
    def col(s,m,x,y,z,r,h,c,seg=10,base=None,ent=.06,cap=None,bm='datho',ground=True):
        b=0
        if base: s.lathe(bm,[(r*1.55,0),(r*1.5,r*.6),(r*1.05,r*1.05)],x,y,z,seg,base); b=r
        s.lathe(m,[(r,b),(r*(1-ent),h)] if h<13 else [(r,b),(r*(1+ent*.4),h*.4),(r*(1-ent),h)],x,y,z,seg,c)
        if cap: s.lathe('vua',[(r*(1-ent),h-r*1.6),(r*1.15,h-r*1.3),(r*1.0,h-r*1.1),(r*1.5,h-r*.4),(r*1.55,h)],x,y,z,seg,cap)
    def flag(s,x,y,z,h,w=9,col='#c0392b',r=0,pole='#d9dce0',star=True,ph=0.):
        s.lathe('kim',[(.45,0),(.3,h),(.0,h+.1)],x,y,z,6,pole); s.lathe('kim',[(0,0),(.7,.6),(0,1.2)],x,y+h,z,6,'#d9b24a')
        with s.at(x,y,z,r):
            hh=w*2/3; n=6; u=np.linspace(0,1,n+1); X=np.stack([np.stack([.4+u*w,np.full_like(u,h-.6-hh)-u*.5+np.sin(u*5+ph)*.2,np.sin(u*6.2+ph)*1.0*u],1),np.stack([.4+u*w,np.full_like(u,h-.6)-u*.5+np.sin(u*5+ph)*.2,np.sin(u*6.2+ph)*1.0*u],1)],1)
            if star: uv=s.uv('coto'); U=np.stack([np.stack([uv[0]+(uv[2]-uv[0])*u,u*0+uv[3]],1),np.stack([uv[0]+(uv[2]-uv[0])*u,u*0+uv[1]],1)],1); m,c='at','#ffffff'
            else: U=None; m,c='tron',col
            s.grid(m,X,c,U,ao=.4); s.grid(m,X,c,U,ao=.4,flip=True)
    # --- dia hinh, mat nuoc, nui da
    def terrain(s,fn,cf,nx=30,nz=24,x0=-HX,x1=HX,z0=-HZ,z1=HZ,m='datho',skirt='#84765c',base=-DE,sides='lrfb',ao=1.):
        """fn(X,Z)->Y mang; cf(X,Z,Y,doc)->mau (…,3)"""
        X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z1,z0,nz),indexing='ij'); Y=fn(X,Z); gx,gz=np.gradient(Y); dx,dz=(x1-x0)/(nx-1),(z1-z0)/(nz-1); sl=np.hypot(gx/dx,gz/dz); P=np.stack([X,Y,Z],2); N=nrm(np.stack([-gx/dx,np.ones_like(Y),gz/dz],2)); U=np.stack([np.cumsum(np.concatenate([X[:1]*0+x0,np.hypot(dx,np.diff(Y,axis=0))]),0),np.cumsum(np.concatenate([X[:,:1]*0,np.hypot(dz,np.diff(Y,axis=1))],1),1)],2); s.grid(m,P,cf(X,Z,Y,sl),U,N=N,ao=ao)
        for c,q,fl in(('l',P[0],True),('r',P[-1],False),('f',P[:,0],False),('b',P[:,-1],True)):
            if c in sides: b=q.copy(); b[:,1]=np.minimum(base,b[:,1]); k=0 if c in 'fb' else 2; s.grid(m,np.stack([b,q],1),skirt,np.stack([b,q],1)[...,[k,1]]*A([1,-1]),flip=fl)
        return lambda x,z:float(fn(A([[x*1.]]),A([[z*1.]]))[0,0])
    def sea(s,col='#3d8f97',nong='#8fd0c4',fn=None,side='#2b6f7a',y=0.,nx=14,nz=11,x0=-HX,x1=HX,z0=-HZ,z1=HZ,sides=True):
        """khoi nuoc; fn(X,Z) in 0..1 = do nong (gan bo sang hon)"""
        X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z1,z0,nz),indexing='ij'); t=np.clip(fn(X,Z) if fn else X*0,0,1)[...,None]; P=np.stack([X,np.full_like(X,y),Z],2); s.grid('nuoc',P,hx(col)*(1-t)+hx(nong)*t,P[...,[0,2]],ao=.7)
        if sides: s.loft('tron',[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[(0,-DE),(0,-DE*.45),(0,y)],side,0,0,0,sub=40,cols=[hx(side)*.72,side],ao=0.)
    def karst(s,x,z,R,h,seed=0,y=0,k=.62,xanh='#5c8f42',da='#aaa99b',sub=3,tufts=8,clip=True):
        """nui da voi: than doc co khe ranh dung, go bac, dinh lom chom phu cay"""
        na,nt=(20,9) if R>26 else (15,7); q=np.random.default_rng(seed+4); th=np.linspace(0,2*pi,na+1); t=np.linspace(0,1,nt); w=[(int(q.integers(2,4)),.17,q.uniform(0,6)),(int(q.integers(4,7)),.12,q.uniform(0,6)),(9,.07,q.uniform(0,6))]; X=np.zeros((na+1,nt,3)); D=np.zeros((na+1,nt)); px,pz=q.uniform(-.2,.2,2)
        for i,a in enumerate(th):
            a=a%(2*pi); fl=sum(A_*math.sin(n_*a+p_) for n_,A_,p_ in w)
            for j,v in enumerate(t):
                e=(1-v**2.7)**.62; led=.05*math.sin(v*11+seed+2*math.sin(a+seed)); r=R*(e*(1+fl*(.5+.7*v))+led*e); X[i,j]=(x+px*R*v+r*math.sin(a),y+h*v*(1+.10*math.sin(2*a+seed)*v*(1-v)*2),z+pz*R*v+r*k*math.cos(a)); D[i,j]=fl+led*4
        if clip: X[...,2]=np.clip(X[...,2],-HZ,HZ); X[...,0]=np.clip(X[...,0],-HX,HX)
        du=np.stack([(X[(i+1)%na]-X[(i-1)%na]) for i in range(na+1)]); dv=np.gradient(X,axis=1); N=nrm(np.cross(du,dv)); N[:,-1]=(0,1,0); V=np.broadcast_to(t,(na+1,nt)); g=np.clip((N[...,1]-.30)*2.6+.8*np.clip(V-.62,0,1)+D*.5,0,1)[...,None]; c=hx(da)*(1+.55*np.clip(D,-.4,.3))[...,None]*(.86+.2*V)[...,None]*(1-g)+hx(xanh)*g*(1+.12*np.sin(X[...,:1]*.7+seed))
        s.grid('datho',X,c,np.stack([np.broadcast_to(th[:,None]*R*.75,X.shape[:2]),X[...,1]*.8],2),N=N)
        for i in range(tufts):
            a=q.uniform(-1.9,1.9); j=int(q.choice([nt-3,nt-2,nt-2,nt-1,nt-4])); ii=int(round((a%(2*pi))/(2*pi)*na))%na; p=X[ii,j]; r=R*q.uniform(.24,.36); s.crown(p[0],p[1]+r*.15,p[2],r,hx(xanh)*q.uniform(.85,1.15),'lanho',7,seed*17+i,.72,core=.7)
    # --- cay coi
    def blob(s,m,x,y,z,r,col,seed=0,sq=1.,sub=2,n=.16,ao=1.,flat=False):
        V,F=ico(sub); q=np.random.default_rng(abs(int(seed*13))); k=q.uniform(-1,1,(5,3))*2.1; ph=q.uniform(0,6,5); d=sum(np.sin(V@k[i]+ph[i]) for i in range(5))/5; X=V*(1+n*d*1.8)[:,None]*A([r,r*sq,r]) if np.isscalar(r) else V*(1+n*d*1.8)[:,None]*A(r)
        P=X[F]; fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N=np.zeros_like(X); [np.add.at(N,F[:,i],fn) for i in range(3)]; N=nrm(N)[F] if not flat else np.repeat(nrm(fn)[:,None],3,1); P=P+A([x,y,z]); s.add(m,P,N,np.stack([P[...,0]+P[...,2]*.7,P[...,1]],2),col,ao)
    def crown(s,x,y,z,R,col,m='la',n=16,seed=0,sq=.8,core=.62,size=.95,cc=None,up=.15,core_sub=None):
        """tan cay: loi dac toi mau + cac tam la quay ra ngoai, phap tuyen theo tam tan nen bat sang nhu khoi tron"""
        core_sub=(0 if R<s.loi else 1) if core_sub is None else core_sub; q=np.random.default_rng(abs(int(seed*97))+7); c=hx(col); cen=A([x,y,z],float); s.blob('tron',x,y,z,R*core,hx(cc) if cc is not None else c*.46,seed,sq,core_sub,.12)
        ga=pi*(3-5**.5); P=[];N=[];U=[];C=[]
        for i in range(n):
            v=1-2*(i+.5)/n; v=v*.86+up; v=np.clip(v,-.8,1); th=i*ga+q.uniform(-.3,.3); rr=math.sqrt(max(0,1-v*v)); d=nrm(A([rr*math.cos(th),v,rr*math.sin(th)])); p=cen+d*A([R,R*sq,R])*q.uniform(.60,.74); w=R*size*q.uniform(.82,1.12)*.5*1.35
            f=nrm(d+q.normal(0,.28,3)); t=nrm(np.cross(f,q.normal(0,1,3))); b=np.cross(f,t); k=[p-t*w-b*w,p+t*w-b*w,p+t*w+b*w,p-t*w+b*w]; nn=[nrm((j-cen)/A([1,sq,1])) for j in k]; uu=[(0,1),(1,1),(1,0),(0,0)]; g=q.uniform(.86,1.1)
            shade=[np.clip(.60+.44*((j[1]-y)/(R*sq))*.5+.22*np.linalg.norm((j-cen)/A([1,sq,1]))/R,.42,1.12)*g for j in k]
            for a in((0,1,2),(0,2,3)): P.append([k[j] for j in a]);N.append([nn[j] for j in a]);U.append([uu[j] for j in a]);C.append([np.clip(c*shade[j],0,1) for j in a])
        s.add(m,P,N,U,A(C),0.)
    def tree(s,x,z,h=26,R=11,col='#5f8f3a',m='la',seed=0,y=0,trunk='#6b4c33',n=13,k=3,sq=.78,tr=1.2,cl=.38):
        """cay than go phan canh, nhieu cum tan"""
        q=np.random.default_rng(abs(int(seed*7))+3); ty=h-R*sq; bend=q.uniform(-1.6,1.6,2); base=A([x,y,z]); top=base+A([bend[0],ty,bend[1]]); mid=base+A([bend[0]*.2,ty*.45,bend[1]*.2]); s.tube('go',[base+A([0,-.3,0]),base+A([0,1.2,0]),mid,top],[tr*1.7,tr*1.15,tr*.9,tr*.55],trunk,seg=6,cap=False)
        cs=[(0,0,0,1.)]+[(math.cos(a)*R*cl*1.5,-R*.16+q.uniform(-.12,.16)*R,math.sin(a)*R*cl*1.5,.74) for a in np.linspace(0,2*pi,k,endpoint=False)+q.uniform(0,6)] if k else [(0,0,0,1.)]
        for i,(dx,dy,dz,kk) in enumerate(cs):
            c=top+A([dx,dy,dz])*1.; r=R*kk*(.72 if k else 1.)
            if i: s.tube('go',[mid+(top-mid)*.35,c],[tr*.6,tr*.3],trunk,seg=4,cap=False)
            s.crown(c[0],c[1]+r*.1,c[2],r,hx(col)*q.uniform(.92,1.08),m,n if i==0 else max(8,int(n*.75)),seed*31+i,sq)
    def pine(s,x,z,h=30,R=9,col='#4f7a4a',seed=0,y=0,tiers=5,trunk='#6a4a36'):
        q=np.random.default_rng(abs(int(seed))+90); s.tube('go',[(x,y-.3,z),(x+.3,y+h*.5,z),(x,y+h*.94,z)],[1.3,.85,.3],trunk,seg=6,cap=False); c=hx(col)
        for i in range(tiers):
            t=i/(tiers-1); yy=y+h*(.30+.64*t); r=R*(1-.74*t); s.crown(x+q.uniform(-.4,.4),yy,z+q.uniform(-.4,.4),r,c*(.9+.16*t),'lathong',8,seed*13+i,.42,core=.46,size=1.15,core_sub=0)
    def palm(s,x,z,h=30,R=11,seed=0,y=0,col='#7d9a45',n=9,lean=2.5,trunk='#8b7a63',r=1.0,sag=.75):
        q=np.random.default_rng(abs(int(seed))+50); a=q.uniform(0,6.28); dx,dz=math.cos(a)*lean,math.sin(a)*lean; t=np.linspace(0,1,5); P=np.stack([x+dx*t**2,y-.3+h*t,z+dz*t**2],1); s.tube('go',P,np.interp(t,[0,.08,1],[r*1.5,r,r*.72]),trunk,seg=6,cap=False); top=P[-1]; c=hx(col)
        for i in range(n):
            th=2*pi*i/n+q.uniform(-.2,.2); e=q.uniform(.25,1.0) if i%2 else q.uniform(-.1,.35); L=R*q.uniform(.9,1.12); u=np.linspace(0,1,4); d=A([math.cos(th),0,math.sin(th)]); sd=A([-math.sin(th),0,math.cos(th)]); Q=top+d*(L*u)[:,None]*.95+A([0,1.,0])*(L*(e*u-(.45+e*.5+sag*.5)*u**2.1))[:,None]; w=L*.40; X=np.stack([Q-sd*w*.5+A([0,-w*.13,0]),Q,Q+sd*w*.5+A([0,-w*.13,0])],1); U=np.stack([np.stack([u,u*0+1.],1),np.stack([u,u*0+.5],1),np.stack([u,u*0+.0],1)],1); C=c*(np.array([.82,.95,1.05,1.1])[:,None,None]*q.uniform(.86,1.1))*np.ones((4,3,1)); up=np.broadcast_to(nrm(d*.35+A([0,1.,0])),X.shape); s.grid('taudua',X,np.clip(C,0,1),U,N=up,ao=0.,flip=False)
        s.blob('tron',top[0],top[1]-.4,top[2],r*1.7,c*.55,seed,.8,1)
    def cau(s,x,z,h=34,seed=0,y=0,**k): s.palm(x,z,h,k.pop('R',7),seed,y,k.pop('col','#6f9440'),k.pop('n',7),1.0,'#a39a86',.62,.45)
    def bush(s,x,z,r=3.5,col='#5c8a3c',seed=0,y=0,m='lanho',sq=.8): s.crown(x,y+r*sq*.75,z,r,col,m,9,seed,sq,core=.78,size=1.0)
    def hedge(s,x0,z0,x1,z1,w=3,h=3,col='#4f7d35',y=0):
        a,b=A([x0,z0],float),A([x1,z1],float); L=np.linalg.norm(b-a); n=max(1,round(L/ (w*1.5))); r=math.degrees(math.atan2(-(b-a)[1],(b-a)[0]))
        with s.at((a+b)[0]/2,y,(a+b)[1]/2,r):
            s.box('tron',0,0,0,L*.98,h*.86,w*.8,hx(col)*.6,sub=9); c=hx(col)
            for i in range(n):
                X=-L/2+(i+.5)*L/n
                for sg in(-1,1): s.quad('lanho',(X-sg*L/n*.62,0,sg*w*.46),(X+sg*L/n*.62,0,sg*w*.46),(X+sg*L/n*.62,h*1.12,sg*w*.36),(X-sg*L/n*.62,h*1.12,sg*w*.36),c*s.r.uniform(.85,1.05),99,uv=(.12,.12,.88,.88),ao=.5)
                s.quad('lanho',(X-L/n*.62,h*.95,w*.62),(X+L/n*.62,h*.95,w*.62),(X+L/n*.62,h*.95,-w*.62),(X-L/n*.62,h*.95,-w*.62),np.clip(c*s.r.uniform(1.05,1.25),0,1),99,uv=(.12,.12,.88,.88),ao=.3)
    def pot(s,x,z,k=1.,y=0,col='#a5512f',plant='bonsai',pc='#4d7d38',seed=0):
        s.lathe('vua',[(1.6*k,0),(2.5*k,1.9*k),(2.95*k,2.9*k),(2.4*k,2.9*k),(0,2.5*k)],x,y,z,9,col)
        if plant=='bonsai':
            s.tube('go',[(x,y+2.4*k,z),(x+.7*k,y+5*k,z),(x-.3*k,y+7.6*k,z),(x+.2*k,y+10*k,z)],[.5*k,.42*k,.34*k,.2*k],'#6b4a30',seg=5,cap=False)
            for i,(dx,yy,dz,r) in enumerate(((1.6,5.4,.4,1.9),(-1.6,7.4,-.3,1.7),(.6,9.2,.6,1.5),(.1,11.2,0,1.3))): s.crown(x+dx*k,y+yy*k,z+dz*k,r*k*1.15,pc,'lanho',7,seed+i,.55,core=.7)
        elif plant=='tue':
            for i in range(9): a=2*pi*i/9+seed; s.frond(x,y+3*k,z,a,6.5*k,.9 if i%2 else .45,pc)
        elif plant=='hoa': s.crown(x,y+4.4*k,z,2.6*k,pc,'lanho',9,seed,.8,core=.7)
    def frond(s,x,y,z,th,L,e,col,wk=.34):
        u=np.linspace(0,1,4); d=A([math.cos(th),0,math.sin(th)]); sd=A([-math.sin(th),0,math.cos(th)]); Q=A([x,y,z])+d*(L*u)[:,None]*.95+A([0,1.,0])*(L*(e*u-(.3+e*.55)*u**2.1))[:,None]; w=L*wk; X=np.stack([Q-sd*w*.5,Q+sd*w*.5],1); U=np.stack([np.stack([u,u*0+1.],1),np.stack([u,u*0+.0],1)],1); s.grid('taudua',X,hx(col),U,N=np.broadcast_to(nrm(d*.3+A([0,1.,0])),X.shape),ao=0.)
    def rock(s,x,z,r,y=0,col='#8d8a82',seed=0,sq=.7,m='datho',sub=2): s.blob(m,x,y+r*sq*.45,z,r,col,seed,sq,sub,.30,flat=False)
    def lamp(s,x,z,h=16,y=0,col='#3c4046',two=False):
        s.lathe('kim',[(1.0,0),(1.0,.6),(.5,1.2),(.32,h*.96),(.32,h)],x,y,z,6,col)
        for sg in((-1,1) if two else (0,)): 
            if two: s.bar('kim',(x,y+h*.96,z),(x+sg*2.6,y+h,z),.3,col)
            s.lathe('den',[(0,0),(.9,.5),(1.1,1.4),(.6,2.2),(0,2.4)],x+sg*2.6,y+h*(1 if not two else .985),z,8,'#fff2cf',ao=0.)
    def boat(s,x,z,L=16,r=0,y=0,col='#7a4a2c',kind='mui',c2='#c9a868'):
        with s.at(x,y,z,r):
            n=9; u=np.linspace(-1,1,n); hw=L*.105*(1-np.abs(u)**2.6)+.12; sh=.7+1.5*np.abs(u)**2.4; k=[]
            for i in range(n): k.append([(u[i]*L/2,sh[i]+.8,-hw[i]),(u[i]*L/2*.97,sh[i]*.4-.2,-hw[i]*.72),(u[i]*L/2*.95,-.5+sh[i]*.25,0),(u[i]*L/2*.97,sh[i]*.4-.2,hw[i]*.72),(u[i]*L/2,sh[i]+.8,hw[i])])
            k=A(k); s.grid('go',k,col,k[...,[0,1]]*A([1,-1]),smooth=True,flip=not ccwout(k)); kk=k.copy(); kk[...,2]*=.86; kk[...,1]+=.02; s.grid('go',kk[:,1:4]*A([1,1,1])+A([0,.5,0]),hx(col)*.7,kk[:,1:4][...,[0,2]],smooth=True,flip=ccwout(k))
            for sg in(0,4): s.tube('go',k[:,sg],.22,hx(col)*1.15,seg=4)
            if kind=='mui':
                a=np.linspace(0,pi,8); X=np.stack([np.stack([np.full_like(a,xx_),1.2+np.sin(a)*L*.15,np.cos(a)*L*.10],1) for xx_ in np.linspace(-L*.2,L*.16,3)],0); s.grid('go',X,c2,np.stack([X[...,0],np.broadcast_to(a*3,X.shape[:2])],2),smooth=True,flip=True); s.grid('go',X*A([1,.98,.98]),hx(c2)*.5,None,smooth=True)
            elif kind=='cho':
                s.box('go',-L*.12,.9,0,L*.42,L*.11,L*.15,c2,sub=9); s.box('ngoi',-L*.12,.9+L*.11,0,L*.48,.5,L*.19,'#7b8288',sub=9)
    # --- tuong da tac san (art/statues/<ten>.glb, 1 don vi = 1 m, mat nhin +Z)
    def tuong(s,name,x,y,z,k,r=0,px=(640,512),q=(80,72),ao=.7,tint='#ffffff',rough=None,metal=None,giam=1.):
        """dat tuong tac san, k = cm khoi cho moi don vi tuong; tra ve hop (min,max) sau khi dat"""
        f=next(p for p in(os.path.join(HERE,'..','..',*q_,'art','statues',*e_,name+'.glb') for e_ in(('nhe',),()) for q_ in((),('R',))) if os.path.exists(p)); d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); b=d[28+n:]
        def ac(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; c={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]; dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; return np.frombuffer(b,dt,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float)
        pr=J['meshes'][0]['primitives'][0]; I=ac(pr['indices']).astype(int).reshape(-1,3); P,N,U=(ac(pr['attributes'][q_]) for q_ in('POSITION','NORMAL','TEXCOORD_0')); mt=J['materials'][pr['material']]; pb=mt['pbrMetallicRoughness']
        def im(t,sz,ql): v=J['textures'][t['index']]; v=v.get('source',v.get('extensions',{}).get('EXT_texture_webp',{}).get('source')); v=J['bufferViews'][J['images'][v]['bufferView']]; g=Image.open(io.BytesIO(b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'); e=min(1,sz/max(g.size)); return webp(g.resize((round(g.width*e),round(g.height*e)),Image.LANCZOS),ql)
        m='$'+name; s.tint.update({m:tint} if tint!='#ffffff' else {}); s.imgs['@$'+name]=im(pb['baseColorTexture'],px[0],q[0]); s.imgs['@$'+name+'_n']=im(mt['normalTexture'],px[1],q[1]); MAT[m]=('@$'+name,'@$'+name+'_n',1,rough if rough is not None else pb.get('roughnessFactor',1.),metal if metal is not None else pb.get('metallicFactor',1.),'')
        P3,N3,U3=P[I],N[I],U[I]
        if giam<1:      # giam luoi: gop dinh theo vi tri, collapse co giu duong noi UV, phap tuyen muot lai
            _,iv=np.unique(np.round(P,5),axis=0,return_inverse=True); iv=iv.reshape(-1); V=np.zeros((iv.max()+1,3)); V[iv]=P; F=iv[I]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],F[ok].tolist()); uvl=me.uv_layers.new(name='u'); uvl.data.foreach_set('uv',U3[ok].reshape(-1)); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); md=o.modifiers.new('d','DECIMATE'); md.ratio=giam; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); nl=len(e.loops); lu=np.empty(nl*2); e.uv_layers[0].data.foreach_get('uv',lu); lu=lu.reshape(-1,2); vv=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',vv); vv=vv.reshape(-1,3); vn=np.empty(len(e.vertices)*3); e.vertices.foreach_get('normal',vn); vn=vn.reshape(-1,3); T3=A([list(q.vertices) for q in e.loop_triangles]); L3=A([list(q.loops) for q in e.loop_triangles]); P3,N3,U3=vv[T3],vn[T3],lu[L3]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        with s.at(x,y,z,r,k): s.add(m,P3,N3,U3,tint,ao)
        return P.min(0)*k,P.max(0)*k
    # --- o hoa van rieng (atlas)
    def cell(s,name,w,h,fn,px=8.):
        """fn(draw,W,H) ve o rong w x h cm"""
        s.cells.append((name,w,h,fn,px)); 
    def _pack(s):
        s.pos={}; 
        if not s.cells: s.at_img=None; return
        its=sorted([(max(4,round(w*px)),max(4,round(h*px)),n,fn,w,h) for n,w,h,fn,px in s.cells],key=lambda t:-t[1]); area=sum((a+4)*(b+4) for a,b,*_ in its); W=128
        while True:
            x=y=rh=0; pos={}; ok=True
            for a,b,n,fn,w,h in its:
                if a+4>W: ok=False; break
                if x+a+4>W: x=0;y+=rh;rh=0
                pos[n]=(x+2,y+2,a,b); x+=a+4; rh=max(rh,b+4)
            if ok and y+rh<=W: break
            if ok and y+rh<=W*2 and W>=512: break
            W*=2
        Hh=W if y+rh<=W else 2*W
        if y+rh<=W/2: Hh=W//2
        im=Image.new('RGBA',(W,Hh),(200,190,175,0))
        for a,b,n,fn,w,h in its:
            k=4 if a*b<90000 else 2; t=Image.new('RGBA',(a*k,b*k),(0,0,0,0)); fn(ImageDraw.Draw(t),a*k,b*k,t) if fn.__code__.co_argcount>3 else fn(ImageDraw.Draw(t),a*k,b*k); t=t.resize((a,b),Image.LANCZOS); x,y,_,_=pos[n]
            big=t.resize((a+4,b+4)); im.paste(big,(x-2,y-2)); im.paste(t,(x,y)); s.pos[n]=(x/W,y/Hh,(x+a)/W,(y+b)/Hh,w,h)
        s.at_img=im
    def uv(s,n):
        if s.used is not None: s.used.add(n); return (0.,0.,1.,1.)
        if not hasattr(s,'pos'): s._std(); s._pack()
        return s.pos[n][:4]
    def uvw(s,n):
        u=s.uv(n)
        if s.used is not None: w,h=next(((c[1],c[2]) for c in s.cells if c[0]==n),None) or STD[n][:2]; return dict(uv=u,w=w,h=h)
        return dict(uv=u,w=s.pos[n][4],h=s.pos[n][5])
    def _std(s):
        """chi giu cac o hoa van co dung (do luot dung thu ghi lai)"""
        s.cells=[c for c in s.cells if c[0] in s.only]; have={c[0] for c in s.cells}
        for n in s.only:
            if n not in have: w,h,fn,px=STD[n]; s.cells.append((n,w,h,fn,px))
    def pic(s,n,x,y,z,w,h,col='#ffffff',m='at',r=0,both=False,ao=1.):
        with s.at(x,y,z,r): s.quad(m,(-w/2,0,0),(w/2,0,0),(w/2,h,0),(-w/2,h,0),col,99,uv=s.uv(n),both=both,ao=ao)
    # --- nen
    def ground(s,base='co',tint='#7fae4e',seed=3,W=512,side='#8a6d4b',top=0.,hole=None,sidem='datho'): s.G=Ground(s,base,tint,seed,16 if s.used is not None else W); s.side=side; s.sidem=sidem; return s.G
    def finish(s,out,ao_rays=30,verbose=True):
        if not hasattr(s,'pos'): s._std(); s._pack()
        return export(s,out,ao_rays,verbose)
def build(ten,fn,out,**k):
    seed=sum(map(ord,ten)); a=S(ten,seed); a.used=set(); fn(a); s=S(ten,seed); s.only=sorted(a.used); fn(s); return s.finish(out,**k)
def ccw(X): 
    n=np.cross(X[1,0]-X[0,0],X[0,1]-X[0,0]) if np.linalg.norm(X[0,1]-X[0,0])>1e-6 else np.cross(X[1,1]-X[0,1],X[0,1]-X[0,0]); a,b=X.shape[0]//2,0; n=np.cross(X[a+1,b]-X[a,b],X[a,b+1]-X[a,b]); return n[1]>0
def ccw2(X,cen): a=X.shape[0]//2; n=np.cross(X[a+1,0]-X[a,0],X[a,1]-X[a,0]); m=X[a,0]; return (n[[0,2]]@(m[[0,2]]-cen))>0
def ccwout(k): i=k.shape[0]//2; n=np.cross(k[i+1,2]-k[i,2],k[i,3]-k[i,2]); return n[1]<0
def ear(p):
    p=[tuple(q) for q in p]; ix=list(range(len(p))); T=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); g=0
    while len(ix)>3 and g<9999:
        ok=False
        for i in range(len(ix)):
            a,b,c=p[ix[i-1]],p[ix[i]],p[ix[(i+1)%len(ix)]]
            if cr(a,b,c)<=1e-9: continue
            if any(cr(a,b,q)>-1e-9 and cr(b,c,q)>-1e-9 and cr(c,a,q)>-1e-9 for j,q in((j,p[j]) for j in ix) if q not in(a,b,c)): continue
            T.append((a,b,c)); ix.pop(i); ok=True; break
        if not ok: ix.pop(0) if cr(p[ix[-1]],p[ix[0]],p[ix[1]])<=1e-9 else (T.append((p[ix[-1]],p[ix[0]],p[ix[1]])),ix.pop(0))
        g+=1
    T.append(tuple(p[i] for i in ix[:3])); return T
_ico={}
def ico(n):
    if n in _ico: return _ico[n]
    t=(1+5**.5)/2; V=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]; F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[nrm(v) for v in V]
    for _ in range(n-1):
        c={};G=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: V.append(nrm(V[a]+V[b])); c[k]=len(V)-1
            return c[k]
        for a,b,d in F: x,y,z=mid(a,b),mid(b,d),mid(d,a); G+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        F=G
    _ico[n]=(A(V),A(F)); return _ico[n]
# ---------------- nen: mot anh ve tu tren xuong, co bong khuat nuong san
_tx={}
def texrgb(n):
    if n not in _tx: _tx[n]=np.asarray(Image.open(TEX+n+'.webp').convert('RGB')).astype(np.float32)/255
    return _tx[n]
class Ground:
    def __init__(g,s,base,tint,seed,W):
        g.s=s; g.W=W; g.H=round(W*HZ/HX); g.x,g.z=np.meshgrid((np.arange(W)+.5)/W*2*HX-HX,(np.arange(g.H)+.5)/g.H*2*HZ-HZ); g.a=np.ones((g.H,W,3),np.float32)*.5; g.n=[fbm((g.H,W),(4,5),seed+i*11,6) for i in range(2)]; g.f=fbm((g.H,W),(64,80),seed+5,2); g.holes=[]; g.y=0.; g.paint(None,base,tint)
    def t(g,n,cm,rot=False):
        T=texrgb(n); a,b=(g.z,g.x) if rot else (g.x,g.z); return T[np.floor(b/cm*256).astype(int)%256,np.floor(a/cm*256).astype(int)%256]
    def mask(g,shape,soft=.35,rough=0.):
        k=shape[0]; X=g.x+g.n[0]*rough*3; Z=g.z+g.n[1]*rough*3
        if k=='r': _,x0,z0,x1,z1=shape; d=np.minimum.reduce([X-x0,x1-X,Z-z0,z1-Z])
        elif k=='c': _,cx,cz,r=shape[:4]; q=shape[4] if len(shape)>4 else 1.; d=r-np.hypot(X-cx,(Z-cz)/q)
        elif k=='ring': _,cx,cz,r0,r1=shape; h=np.hypot(X-cx,Z-cz); d=np.minimum(h-r0,r1-h)
        elif k=='p':
            S=3; im=Image.new('L',(g.W*S,g.H*S),0); ImageDraw.Draw(im).polygon([((x+HX)/(2*HX)*g.W*S,(z+HZ)/(2*HZ)*g.H*S) for x,z in shape[1]],fill=255); m=np.asarray(im.resize((g.W,g.H),Image.BOX)).astype(np.float32)/255; 
            if rough: m=sm(.5-.2,.5+.2,nd.gaussian_filter(m,rough*3)+g.n[0]*.35)
            return m
        elif k=='path':
            _,pts,w=shape; d=np.full(g.x.shape,1e9,np.float32)
            for (x0,z0),(x1,z1) in zip(pts,pts[1:]): vx,vz=x1-x0,z1-z0; t=np.clip(((X-x0)*vx+(Z-z0)*vz)/max(vx*vx+vz*vz,1e-6),0,1); d=np.minimum(d,np.hypot(X-x0-vx*t,Z-z0-vz*t))
            d=w/2-d
        return sm(-soft,soft,d)
    def paint(g,shape,kind,tint,cm=None,soft=.35,rough=0.,edge=None,ew=1.,rot=False,al=1.):
        """to mot vung bang vat lieu: co, lat, gach, dat, cat, nhua, bt(be tong), da, soi"""
        t=lin(1.)*0+hx(tint); n0,n1=g.n
        if kind=='co': c=g.t('co',cm or 26)*1.18*t; c=c*(1+.26*n0+.16*g.f)[...,None]*A([1+0*1,1,1]); c=c*(1+A([.10,.02,-.06])*n1[...,None]*1.6)
        elif kind=='lat': c=g.t('lat',cm or 14,rot)*1.08*t*(1+.10*n0)[...,None]
        elif kind=='gach': c=g.t('gach',cm or 11,rot)*1.14*t*(1+.12*n0)[...,None]
        elif kind=='da': c=g.t('da',cm or 22,rot)*1.2*t*(1+.12*n0)[...,None]
        elif kind=='dat': c=(.86+.22*n0+.20*g.f)[...,None]*t*(1+A([.05,0,-.05])*n1[...,None]*2)
        elif kind=='cat': c=(.95+.08*n0+.10*g.f)[...,None]*t
        elif kind=='nhua': c=(.96+.05*n0+.10*g.f)[...,None]*t
        elif kind=='bt': c=(.95+.10*n0+.05*g.f)[...,None]*t
        else: c=np.ones(g.a.shape)*t
        m=np.ones(g.x.shape) if shape is None else g.mask(shape,soft,rough); m=m*al
        if edge is not None and shape is not None and shape[0] in 'rc':
            sh=('r',shape[1]-ew,shape[2]-ew,shape[3]+ew,shape[4]+ew) if shape[0]=='r' else ('c',shape[1],shape[2],shape[3]+ew)+tuple(shape[4:]); g.paint(sh,'bt',edge,soft=.25)
        g.a=g.a*(1-m[...,None])+np.clip(c,0,1.2)*m[...,None]; return g
    def lines(g,L,w,col,al=.8):
        for a,b in L: g.paint(('path',[a,b],w),'mau',col,soft=.2,al=al)
        return g
    def flowers(g,shape,cols,dens=.10,seed=1):
        r=np.random.default_rng(seed); m=g.mask(shape); q=r.random(m.shape)<dens*m; q=nd.maximum_filter(q,2); lab=r.integers(0,len(cols),m.shape); lab=nd.maximum_filter(lab*q,2)
        for i,c in enumerate(cols): g.a[q&(lab==i)]=hx(c)*.95
        return g
    def hole(g,poly): g.holes.append(poly); return g      # vung nuoc: khoet nen (chi la danh dau mau), nuoc dat rieng
def raycast(bvh,P,N,n,dist,seed=1,bias=.12):
    r=np.random.default_rng(seed); K=64; i=np.arange(n)+.5; ph=i*pi*(3-5**.5); ct=np.sqrt(1-i/n); st=np.sqrt(i/n); D=np.stack([np.cos(ph)*st,np.sin(ph)*st,ct],1); o=np.zeros(len(P)); rc=bvh.ray_cast
    h=np.where(np.abs(N[:,1:2])<.9,A([[0,1.,0]]),A([[1.,0,0]])); t=nrm(np.cross(h,N)); b=np.cross(N,t); rot=r.uniform(0,2*pi,len(P)); 
    for k in range(len(P)):
        c,s_=math.cos(rot[k]),math.sin(rot[k]); x=D[:,0]*c-D[:,1]*s_; y=D[:,0]*s_+D[:,1]*c; W=x[:,None]*t[k]+y[:,None]*b[k]+D[:,2:3]*N[k]; p=Vector(P[k]+N[k]*bias); q=0.
        for w in W:
            hit=rc(p,Vector(w),dist)
            if hit[0] is not None: q+=(1-hit[3]/dist)**.8 if hit[1].dot(Vector(w))<0 or True else 1
        o[k]=q/n
    return o
def _ao_job(a):
    T,P,N,n,dist,seed=a; b=BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(T))]); return raycast(b,P,N,n,dist,seed)
def ao_all(T,P,N,n,dist):
    from multiprocessing import get_context
    k=min(4,os.cpu_count() or 1); ch=np.array_split(np.arange(len(P)),k)
    if len(P)<400: return _ao_job((T,P,N,n,dist,1))
    try:
        with get_context('fork').Pool(k) as p: return np.concatenate(p.map(_ao_job,[(T,P[c],N[c],n,dist,i) for i,c in enumerate(ch)]))
    except ValueError: return _ao_job((T,P,N,n,dist,1))
_gn={}
def gain(im):
    """anh vat lieu hoi toi hon trang: bu lai de mau trung binh dung bang mau da chon"""
    if im is None or im[0]=='@': return 1.
    if im not in _gn: a=np.asarray(Image.open(TEX+im+'.webp').convert('RGBA')).astype(np.float32)/255; w=a[...,3]>.5; _gn[im]=float(np.clip(1/lin(a[...,:3][w]).mean(),1,1.9))
    return _gn[im]
def webp(im,q=80,**k): b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6,**k); return b.getvalue()
def export(s,out,ao_rays,verbose):
    imgs=dict(s.imgs)
    # khay nen
    if s.G is not None:
        g=s.G; s.M=[(np.eye(3),np.zeros(3))]; s.g='ENV_SURROUND'; s.quad('nen',(-HX,0,HZ),(HX,0,HZ),(HX,0,-HZ),(-HX,0,-HZ),'#ffffff',400,uv=(0,0,1,1),ao=0.)
        s.loft(s.sidem,s.rect(2*HX,2*HZ),[(0,-DE),(0,0)],s.side,sub=22)
    occ=np.concatenate([t[2] for t in s.T if t[1] not in('la','lanho','lathong','taudua','atm','den','nuoc')]+[np.zeros((0,3,3))]); 
    # cac tam la tinh nhu vat can mo: dung loi tan la du
    # lay mau bong khuat hoi lui vao trong tung tam giac (khong mac ket o goc), roi lay trung binh theo dinh
    Ps=[];ix=[]
    for k,(g_,m,P,N,U,C,ao) in enumerate(s.T):
        if ao>0: c=P.mean(1,keepdims=True); Ps.append(np.concatenate([P.reshape(-1,3),N.reshape(-1,3),(P+(c-P)*.30).reshape(-1,3)],1)); ix.append(k)
    Q=np.concatenate(Ps); _,u,inv=np.unique(np.round(Q[:,3:],2),axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); o=ao_all(occ,Q[u,6:],Q[u,3:6],ao_rays,34.)[inv]
    _,iv=np.unique(np.round(Q[:,:6],2),axis=0,return_inverse=True); iv=iv.reshape(-1); o=(np.bincount(iv,o)/np.maximum(np.bincount(iv),1))[iv]; j=0
    for k in ix:
        g_,m,P,N,U,C,ao=s.T[k]; n=P.shape[0]*3; f=np.clip(1-1.0*ao*o[j:j+n],.2,1).reshape(-1,3,1); j+=n; warm=1-(1-f)*A([.92,1.0,1.06]); s.T[k]=(g_,m,P,N,U,np.clip(C,0,1.3)*warm,ao)
    if s.G is not None:
        w,h=192,round(192*HZ/HX); x,z=np.meshgrid((np.arange(w)+.5)/w*2*HX-HX,(np.arange(h)+.5)/h*2*HZ-HZ); P=np.stack([x.ravel(),np.zeros(w*h)+.02,z.ravel()],1); N=np.zeros_like(P);N[:,1]=1
        cano=[t[2] for t in s.T if t[1] in('la','lathong','taudua')]; occ2=np.concatenate([occ]+cano[:0]); a=ao_all(occ2,P,N,28,30.).reshape(h,w); a=nd.gaussian_filter(a,.8); a=np.asarray(Image.fromarray(a.astype(np.float32)).resize((g.W,g.H),Image.BICUBIC)); f=np.clip(1-1.0*a,.2,1)[...,None]; f=1-(1-f)*A([.94,1.,1.05]); im=(np.clip(g.a*f,0,1)*255).astype(np.uint8); imgs['@nen']=webp(Image.fromarray(im),64)
    if s.at_img is not None: imgs['@at']=webp(s.at_img,86,exact=True)
    return write(s,out,imgs,verbose)
def write(s,out,imgs,verbose):
    J={'asset':{'version':'2.0','generator':'landmarks_v3'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{}],'textures':[],'images':[],'samplers':[{'wrapS':10497,'wrapT':10497,'magFilter':9729,'minFilter':9987},{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}],'extensionsUsed':['KHR_mesh_quantization','KHR_texture_transform','EXT_texture_webp'],'extensionsRequired':['KHR_mesh_quantization','KHR_texture_transform','EXT_texture_webp']}; B=bytearray(); ti={}; mi={}
    def bv(d,**k):
        while len(B)%4: B.append(0)
        J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(d),**k}); B.extend(d); return len(J['bufferViews'])-1
    def tex(n):
        if n not in ti:
            d=imgs.get(n) or open(TEX+n+'.webp','rb').read(); J['images'].append({'bufferView':bv(d),'mimeType':'image/webp','name':(s.ten+n).replace('@$','_tuong_').replace('@','_') if n[0]=='@' else 'v3_'+n}); J['textures'].append({'sampler':1 if n[0]=='@' or n.startswith('la') and n!='lat' or n=='taudua' else 0,'extensions':{'EXT_texture_webp':{'source':len(J['images'])-1}}}); ti[n]=len(J['textures'])-1
        return ti[n]
    KU=64.
    def mat(m):
        if m not in mi:
            im,no,cm,ro,me,kind=MAT[m]; p={'roughnessFactor':ro,'metallicFactor':me}; tr={'KHR_texture_transform':{'scale':[KU,KU]}}; d={'name':s.tenmat.get(m) or s.tienmat+(m.upper() if m[0]!='$' else 'TUONG_'+m[1:].upper()),'pbrMetallicRoughness':p}
            if m[0]=='$': p['baseColorTexture']={'index':tex(im)}; d['normalTexture']={'index':tex(no),'scale':1.}; p.update({'baseColorFactor':[float(v) for v in lin(hx(s.tint[m]))]+[1.]} if m in s.tint else {})
            else:
                if im: p['baseColorTexture']={'index':tex(im),'extensions':tr}
                if no: d['normalTexture']={'index':tex(no),'scale':.9 if m!='nuoc' else .45,'extensions':tr}
            if kind=='mask': d['alphaMode']='MASK'; d['alphaCutoff']=.42 if m!='atm' else .5; d['doubleSided']=m!='atm'
            if kind=='glow': d['emissiveFactor']=[.9,.72,.38]
            mi[m]=len(J['materials']); J['materials'].append(d)
        return mi[m]
    tris=0; lo=np.full(3,1e9);hi=-lo; kids=[]; allP=np.concatenate([t[2] for t in s.T]); SC=float(np.abs(allP).max()*.01*1.0001); nv=0
    for grp in('CORE_MAIN','ENV_SURROUND'):
        by={}
        for t in s.T:
            if t[0]==grp: by.setdefault(t[1],[]).append(t)
        if not by: continue
        pr=[]
        for m,L in by.items():
            P=np.concatenate([t[2] for t in L]).reshape(-1,3)*.01; N=np.concatenate([t[3] for t in L]).reshape(-1,3); U=np.concatenate([t[4] for t in L]).reshape(-1,2); C=np.concatenate([t[5] for t in L]).reshape(-1,3); im,no,cm=MAT[m][:3]
            tr3=P.reshape(-1,3,3); fnn=np.repeat(nrm(np.cross(tr3[:,1]-tr3[:,0],tr3[:,2]-tr3[:,0])),3,0); hong=np.linalg.norm(N,axis=1)<.3; N=np.where(hong[:,None],fnn,N); N[np.linalg.norm(N,axis=1)<.3]=(0,1,0)   # phap tuyen 0 -> NaN trong shader -> man hinh den
            if im is None: U=U*0
            elif im[0]!='@' and MAT[m][5]!='mask':
                U=np.concatenate([(lambda a:a-np.floor(a.reshape(-1,2).mean(0)))(t[4]/cm) for t in L]).reshape(-1,2)
            lo=np.minimum(lo,P.min(0));hi=np.maximum(hi,P.max(0))
            qp=np.round(P/SC*32767).astype(np.int16); qn=np.round(nrm(N)*127).astype(np.int8); qu=np.round(np.clip(U/(1. if m[0]=='$' else KU),-1,1)*32767).astype(np.int16); qc=(np.round(np.clip(lin(np.clip(C,0,1))*gain(im),0,1)*63.75)*4).clip(0,255).astype(np.uint8)
            row=np.zeros(len(P),dtype=[('p','<i2',4),('n','i1',4),('u','<i2',2),('c','u1',4)]); row['p'][:,:3]=qp; row['n'][:,:3]=qn; row['u']=qu; row['c'][:,:3]=qc; row['c'][:,3]=255
            if m[0]=='$': row['c']=255      # tuong: bong khuat da nuong san trong anh, khoi luu mau dinh
            uq,inv=np.unique(row.view((np.void,row.dtype.itemsize)),return_inverse=True); inv=inv.reshape(-1); R=uq.view(row.dtype).reshape(-1); F=inv.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
            # sap dinh theo thu tu dung
            od=np.full(len(R),-1); fl=F.reshape(-1); _,fi=np.unique(fl,return_index=True); se=fl[np.sort(fi)]; od[se]=np.arange(len(se)); R=R[se]; F=od[F]; nv+=len(R)
            def acc(d,ct,ty,norm,stride,mm=False):
                a={'bufferView':bv(d.tobytes(),target=34962,byteStride=stride),'componentType':ct,'count':len(R),'type':ty,**({'normalized':True} if norm else {})}
                if mm: a['min']=[int(v) for v in d[:,:3].min(0)]; a['max']=[int(v) for v in d[:,:3].max(0)]
                J['accessors'].append(a); return len(J['accessors'])-1
            at={'POSITION':acc(R['p'],5122,'VEC3',True,8,True),'NORMAL':acc(R['n'],5120,'VEC3',True,4),**({'COLOR_0':acc(R['c'],5121,'VEC4',True,4)} if m[0]!='$' else {})}
            if im: at['TEXCOORD_0']=acc(R['u'],5122,'VEC2',True,4)
            f=F.reshape(-1).astype(np.uint16 if len(R)<65536 else np.uint32); J['accessors'].append({'bufferView':bv(f.tobytes(),target=34963),'componentType':5123 if f.dtype==np.uint16 else 5125,'count':len(f),'type':'SCALAR'}); tris+=len(F)
            pr.append({'attributes':at,'indices':len(J['accessors'])-1,'material':mat(m)})
        J['meshes'].append({'name':grp+'_MERGED','primitives':pr}); J['nodes'].append({'name':grp+'_MERGED','mesh':len(J['meshes'])-1,'scale':[SC]*3}); J['nodes'].append({'name':grp,'children':[len(J['nodes'])-1]}); kids.append(len(J['nodes'])-1)
    J['nodes'].append({'name':'ROOT_'+s.ten.upper(),'children':kids}); J['scenes'][0]['nodes']=[len(J['nodes'])-1]
    while len(B)%4: B.append(0)
    J['buffers'][0]['byteLength']=len(B); js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); d=struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B); open(out,'wb').write(d)
    im=sum(J['bufferViews'][i['bufferView']]['byteLength'] for i in J['images'])
    if verbose: print(f"{s.ten:14s} tris {tris:6d}  dinh {nv:6d}  {len(d)/1024:6.1f} KB (anh {im/1024:.0f})  hop {np.round(hi-lo,3)} y0 {lo[1]:.3f} vat lieu {len(J['materials'])}",flush=True)
    return tris,len(d)/1024
# ---------------- hoa van ve san cho o atlas
def _p(d,W,H,x0,y0,x1,y1,f,o=None,w=0): d.rectangle((x0*W,y0*H,x1*W,y1*H),fill=f,outline=o,width=max(1,int(w*W)) if o else 0)
def cua_ban(n=4,c='#6d3b22',c2='#54291a',c3='#8a5230',song=True):
    """bo cua thuong song ha ban n canh"""
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill='#2a1a12')
        for i in range(n):
            x0,x1=i/n+.012,(i+1)/n-.012; _p(d,W,H,x0,.01,x1,1,c); w=x1-x0; _p(d,W,H,x0+w*.14,.05,x1-w*.14,.60,'#1c120d' if song else c2)
            if song:
                for k in range(5): xx=x0+w*(.14+.72*(k+.5)/5); _p(d,W,H,xx-w*.045,.05,xx+w*.045,.60,c3)
                for yy in(.22,.42): _p(d,W,H,x0+w*.14,yy,x1-w*.14,yy+.014,c3)
            _p(d,W,H,x0+w*.14,.65,x1-w*.14,.74,c2); _p(d,W,H,x0+w*.20,.665,x1-w*.20,.725,c3); _p(d,W,H,x0+w*.14,.78,x1-w*.14,.95,c2); _p(d,W,H,x0+w*.22,.80,x1-w*.22,.93,c3)
    return f
def cua_chop(c='#3f8fae',c2='#2f6e88',c3='#62abc6',n=2,mo=None):
    """canh cua chop"""
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=c2)
        for i in range(n):
            x0,x1=i/n+.02,(i+1)/n-.02; _p(d,W,H,x0,.01,x1,.99,c); w=x1-x0
            for a,b in((.05,.47),(.53,.95)):
                _p(d,W,H,x0+w*.14,a,x1-w*.14,b,c2); k=11
                for j in range(k): y=a+(b-a)*(j+.15)/k; _p(d,W,H,x0+w*.14,y,x1-w*.14,y+(b-a)/k*.55,c3)
    return f
def cua_kinh(khung='#e8e2d2',kinh='#2c4048',nx=2,ny=3,kinh2='#4a6670'):
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=khung)
        for i in range(nx):
            for j in range(ny):
                x0=(i+.10)/nx;x1=(i+.90)/nx;y0=(j+.08)/ny;y1=(j+.92)/ny; _p(d,W,H,x0,y0,x1,y1,kinh); d.polygon([(x0*W,y0*H),((x0*.45+x1*.55)*W,y0*H),(x0*W,(y0*.45+y1*.55)*H)],fill=kinh2)
    return f
def con_tien(c='#ffffff',n=5,nen=None):
    def f(d,W,H):
        if nen: d.rectangle((0,0,W,H),fill=nen)
        _p(d,W,H,0,0,1,.08,c); _p(d,W,H,0,.90,1,1,c)
        for i in range(n):
            x=(i+.5)/n*W; q=W/n; P=[(.0,.20),(.12,.24),(.2,.13),(.34,.17),(.55,.33),(.72,.36),(.84,.20),(.92,.28),(1.,.28)]; L=[(x-q*r,H*(.05+.88*t)) for t,r in P]+[(x+q*r,H*(.05+.88*t)) for t,r in P[::-1]]; d.polygon(L,fill=c); d.polygon([(x+q*r*.35,H*(.05+.88*t)) for t,r in P]+[(x+q*r,H*(.05+.88*t)) for t,r in P[::-1]],fill='#c4bfb4' if c=='#ffffff' else c)
    return f
def hoa_chanh(c='#ffffff',nx=4,ny=1):
    def f(d,W,H):
        _p(d,W,H,0,0,1,.07,c); _p(d,W,H,0,.93,1,1,c); a=W/nx; b=H/ny; w=int(a*.13)
        for i in range(nx):
            for j in range(ny):
                cx,cy=(i+.5)*a,(j+.5)*b; d.line([(i*a,j*b),((i+1)*a,(j+1)*b)],fill=c,width=w); d.line([(i*a,(j+1)*b),((i+1)*a,j*b)],fill=c,width=w); r=a*.2; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
            d.rectangle((i*a-w*.6,0,i*a+w*.6,H),fill=c)
        d.rectangle((W-w*.6,0,W,H),fill=c)
    return f
def song_sat(c='#2f3437',n=6,mui=True):
    def f(d,W,H):
        w=max(2,W/n*.11); 
        for y in(.16,.26,.90): d.rectangle((0,H*y-w*.6,W,H*y+w*.6),fill=c)
        for i in range(n):
            x=(i+.5)*W/n; d.rectangle((x-w,H*.08,x+w,H),fill=c)
            if mui: d.polygon([(x-w*2.4,H*.10),(x,0),(x+w*2.4,H*.10)],fill=c)
            r=W/n*.30; y=H*.21; d.ellipse((x+W/n*.5-r*.55,y-r*.55,x+W/n*.5+r*.55,y+r*.55),outline=c,width=int(max(1,w)))
    return f
def co_to(d,W,H):
    d.rectangle((0,0,W,H),fill='#c8202a'); R=H*.30; P=[]
    for i in range(10): a=-pi/2+i*pi/5; r=R if i%2==0 else R*.382; P.append((W/2+r*math.cos(a),H/2+r*math.sin(a)))
    d.polygon(P,fill='#ffd83a')
def bien(txt,bg='#7c1a16',fg='#f0cf7a',bd='#d9ae4e',serif=True,lh=.62,bold=True):
    """bang ten mot hay nhieu dong"""
    L=txt.split('\n')
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=bg); b=max(1,int(H*.05)); 
        if bd: d.rectangle((b,b,W-b,H-b),outline=bd,width=b)
        n=len(L); sz=int(H*lh/n*1.1)
        while sz>6 and max(d.textlength(t,font=font(sz,bold,serif)) for t in L)>W*.88: sz=int(sz*.94)
        for i,t in enumerate(L): d.text((W/2,H*(.5+(i-(n-1)/2)*(.80/n))),t,font=font(sz,bold,serif),fill=fg,anchor='mm')
    return f
def cau_doi(bg='#efe6d2',fg='#4a3a2a',n=7,seed=1,bd='#b89a5e'):
    """cot cau doi: cac o chu cach dieu (net ngang doc), khong phai chu doc duoc"""
    def f(d,W,H):
        r=np.random.default_rng(seed); d.rectangle((0,0,W,H),fill=bg); 
        if bd: d.rectangle((W*.06,H*.012,W*.94,H*.988),outline=bd,width=max(1,int(W*.05)))
        for i in range(n):
            y0=H*(.04+.92*(i+.12)/n); y1=H*(.04+.92*(i+.88)/n); x0,x1=W*.24,W*.76; w=max(1,int(W*.075))
            for k in range(3): y=y0+(y1-y0)*(k+.5)/3+r.uniform(-1,1)*H*.002; a=r.uniform(0,.25); d.line([(x0+(x1-x0)*a,y),(x1-(x1-x0)*r.uniform(0,.2),y)],fill=fg,width=w)
            for k in range(2): x=x0+(x1-x0)*r.uniform(.2,.8); d.line([(x,y0),(x+r.uniform(-.1,.1)*W,y1)],fill=fg,width=w)
    return f
def chu_tho(c='#d9ae4e',bg=None):
    def f(d,W,H):
        if bg: d.rectangle((0,0,W,H),fill=bg)
        m=min(W,H); cx,cy=W/2,H/2; r=m*.46; w=int(m*.07); d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=c,width=w)
        for y in(-.24,-.08,.08,.24): l=math.sqrt(max(0,.36**2-y*y)); d.line([(cx-l*m,cy+y*m),(cx+l*m,cy+y*m)],fill=c,width=w)
        d.line([(cx,cy-.40*m),(cx,cy+.40*m)],fill=c,width=w)
        for sx in(-.18,.18): d.line([(cx+sx*m,cy-.24*m),(cx+sx*m,cy+.24*m)],fill=c,width=w)
    return f
def ra_du(bg='#6b4a30',c='#8d6540',n=9):
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=bg)
        for i in range(n): _p(d,W,H,(i+.25)/n,0,(i+.75)/n,1,c)
    return f
STD={'coto':(9,6,co_to,12),'contien':(12,7,con_tien(),9),'hoachanh':(16,4.6,hoa_chanh(),9),'songsat':(12,9,song_sat(),9),'cuaban':(14,14,cua_ban(),10),'chutho':(6,6,chu_tho(),12)}
