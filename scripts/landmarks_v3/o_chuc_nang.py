"""Mau dat tren cac o chuc nang cua ban 56 o: ruong Le Hoi, tram Hanh Trinh, thue, bon o goc.
python o_chuc_nang.py <ten nut...> --out thu_muc.  Ten ham = ma nut trong board_graph. Don vi 1 = 1 cm mo hinh, mat truoc +Z."""
import sys,os,math
from mau import *
from khoi_11 import oto
import quan_co
from quan_co import poly_z
V='#e8b344'; VD='#ffd166'; GO='#7d4524'; GOD='#54290f'
MAT.update({'vang':(None,None,1,.3,.62,''),'dong':(None,None,1,.4,.55,''),'sonmai':('@at',None,1,.22,.05,''),'nhung':(None,None,1,.95,0,''),'da2':(None,None,1,.6,0,''),'ngoc':(None,None,1,.2,0,''),'min':(None,None,1,.72,0,'')})
# ---------- do nghe
def nen(f):              # vat trang tri quanh mau chinh: xep vao nhom ENV_SURROUND
    def g(s,*a,**k):
        with s.env(): return f(s,*a,**k)
    return g
def o_xu(d,W,H):
    c=W/2; e=lambda r,**k:d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),**k); e(1,fill='#b98526'); e(.95,fill='#e9b949'); e(.84,fill='#c08c2c'); e(.80,fill='#dda93c'); q=.24*c; d.rectangle((c-q*1.25,c-q*1.25,c+q*1.25,c+q*1.25),fill='#f3cf72'); d.rectangle((c-q,c-q,c+q,c+q),fill='#5a3a12')
    for t,(x,y) in zip('VNDK',((0,-.52),(.52,0),(0,.52),(-.52,0))): d.text((c+x*c,c+y*c),t,font=font(int(W*.17),True,True),fill='#7a5316',anchor='mm')
def dia(s,cell,x,y,z,r,n=18,m='at',col='#ffffff',rx=1.):
    """mat tron nam ngang boi anh cell"""
    u0,v0,u1,v1=s.uv(cell); a=np.linspace(0,2*pi,n+1); X=np.stack([np.stack([x+q*r*rx*np.sin(a),a*0+y,z+q*r*np.cos(a)],1) for q in(0,1)],1); U=np.stack([np.stack([(u0+u1)/2+(u1-u0)/2*q*np.sin(a),(v0+v1)/2+(v1-v0)/2*q*np.cos(a)],1) for q in(0,1)],1); s.grid(m,X,col,U,flip=True,ao=.6)
def xu(s,x,y,z,r=3.,t=.9,rot=None,R=None,n=14):
    with s.at(x,y,z,0 if rot is None else rot,1.,R): s.lathe('vang',[(r*.96,0),(r,t*.25),(r,t*.75),(r*.96,t)],0,0,0,n,VD); dia(s,'xu',0,t,0,r*.96,n)
@nen
def chong(s,x,z,n,r=3.,t=1.,y=0,seed=1):
    q=np.random.default_rng(seed)
    for i in range(n):
        dx,dz=q.uniform(-.35,.35,2)
        if i<n-1: s.lathe('vang',[(r*.95,0),(r,t*.22),(r,t*.78),(r*.95,t)],x+dx,y+i*t,z+dz,14,V if i%2 else VD)
        else: xu(s,x+dx,y+i*t,z+dz,r,t,q.uniform(0,90))
def be(s,w,d,h=4.,col=GO,c=3.):
    """de go cham hai tang, chi vang"""
    p=s.rect(w,d,c); s.loft('go',p,[(0,0),(0,h*.42),(-.8,h*.6)],col,0,0,0,cap=False,sub=20); s.loft('vang',p,[(-.8,h*.6),(-.5,h*.68),(-.8,h*.78)],V,0,0,0,sub=99); s.loft('go',p,[(-1.4,h*.78),(-1.4,h)],hx(col)*1.15,0,0,0,cap=True,sub=20)
def canhhoa(s,x,y,z,r,col,c2,n=5,m='nhua',R=None):
    with s.at(x,y,z,0,1.,R):
        for j in range(n):
            t=2*pi*j/n; P=[(0,0,.0),(r*.62*math.cos(t-.55),r*.62*math.sin(t-.55),r*.22),(r*math.cos(t),r*math.sin(t),r*.30),(r*.62*math.cos(t+.55),r*.62*math.sin(t+.55),r*.22)]; s.quad(m,*P,col,99,ao=.0,both=True)
        s.blob('nhua',0,0,r*.15,r*.22,c2,1,1,1,0,ao=0.)
@nen
def canhcay(s,x,y,z,h,col,c2,seed=1,n=16,lean=(4,2),la=True):
    """canh mai / canh dao cam lo: canh nau chia nhanh, hoa nam canh"""
    r=np.random.default_rng(seed); t=np.linspace(0,1,7); L=[]
    def nhanh(p0,d,L_,w,k):
        q=A(p0)+d*(L_*t)[:,None]+np.stack([np.sin(t*4+k)*L_*.05,-t*t*L_*.05,np.cos(t*3+k)*L_*.05],1); s.tube('nhua',q,np.linspace(w,w*.35,7),'#5b3a26',5,ao=.3); return q
    g=nhanh((x,y,z),nrm(A([lean[0],h,lean[1]])),h,.75,seed)
    for i in range(6):
        k=int(1+i*.8); a=i*2.4+seed; d=nrm(A([math.cos(a)*.8,.85,math.sin(a)*.8])); L.append(nhanh(g[min(k,5)],d,h*r.uniform(.34,.5),.42,i))
    P=[q[j] for q in L for j in(2,3,4,5,6)]+[g[6],g[5]]; r.shuffle(P)
    for i,p in enumerate(P[:n]):
        d=nrm(p-A([x+lean[0]*.5,y+h*.45,z])+A([0,.2,.6])); e=nrm(np.cross([0,1,0],d)); canhhoa(s,*(p+d*.6),r.uniform(1.9,2.7),col,c2,R=np.stack([e,np.cross(d,e),d],1))
    if la:
        for p in P[n:n+8]: s.quad('nhua',p,p+A([1.2,.5,.4]),p+A([2.2,1.8,.6]),p+A([.6,1.4,.3]),'#6f9a3a',99,ao=0.,both=True)
@nen
def denlong(s,x,y,z,R,H,col,nb=8):
    with s.at(x,y,z):
        N=nb*2; q=np.linspace(0,2*pi,N+1); v=np.linspace(0,1,8); rad=R*(.34+.66*np.sin(pi*(v*.92+.04))**.75); X=np.stack([np.stack([rad*(1-.05*(i%2))*math.sin(t),H*v,rad*(1-.05*(i%2))*math.cos(t)],1) for i,t in enumerate(q)]); s.grid('ngoc',X,np.clip(hx(col)*(1.18-.25*np.abs(np.linspace(-1,1,8)))[None,:,None],0,1)*np.ones(X.shape),None,smooth=True,ao=.15)
        s.lathe('go',[(R*.42,-.4),(R*.46,.3),(R*.3,.9)],0,H-.2,0,10,GO); s.lathe('go',[(R*.28,-1),(R*.46,-.3),(R*.42,.3)],0,0,0,10,GO); s.tube('nhua',[(0,-.8,0),(0,-H*.62,0)],[R*.12,R*.2],'#d8a32a',6)
def nong(P):return P
def ruong(s):
    """ruong go kham xa cu mo nap: dai dong, dinh tan, khoa tron, ngan nhung, day xu, thoi vang, chuoi ngoc, bao li xi"""
    s.cell('xu',6,6,o_xu,14)
    def kham(d,W,H):
        d.rectangle((0,0,W,H),fill='#2a120a'); b=H*.07; d.rectangle((b,b,W-b,H-b),outline='#d9b45a',width=int(H*.03)); r=np.random.default_rng(4); C=['#dfeee6','#bfe3d8','#f0dfe8','#cfe0f2']
        def hoa(x,y,q,n=8):
            for lop,(k,c) in enumerate(((1,C[0]),(.68,C[2]),(.38,C[1]))):
                for i in range(n): t=2*pi*(i+lop*.5)/n; u=x+q*k*.55*math.cos(t),y+q*k*.55*math.sin(t); w=q*k*.30; d.ellipse((u[0]-w,u[1]-w,u[0]+w,u[1]+w),fill=c,outline='#2a120a',width=max(2,int(H*.008)))
            d.ellipse((x-q*.16,y-q*.16,x+q*.16,y+q*.16),fill='#e8c25a')
        for sg in(-1,1):
            x0=W/2+sg*W*.27; hoa(x0,H*.5,H*.24)
            for i in range(7): t=i/6; x=W/2+sg*W*(.12+.33*t); y=H*(.5+.30*math.sin(t*6+1)); d.line((x,y,x+sg*W*.055,y+H*.30*math.cos(t*6+1)*.7),fill=C[1],width=int(H*.022)); [d.ellipse((x+k*W*.012-W*.013,y+k*H*.09-H*.035,x+k*W*.012+W*.013,y+k*H*.09+H*.035),fill=C[(i+j)%4]) for j,k in enumerate((-1,1))]
    s.cell('kham',44,14,kham,8)
    be(s,92,62,5.)
    W,D,H=58.,34.,22.; y=5.; z0=1.; 
    # than: hoi loe len, van go ngang
    s.loft('go',s.rect(W,D),[(-1.6,0),(-1.2,1.),(0,H)],GO,0,y,z0,sub=13); s.loft('go',s.rect(W,D),[(-2.6,H),(-2.6,H-6)],GOD,0,y,z0,sub=20) if 0 else None
    for sg in(-1,1): s.quad('nhung',(sg*(W/2-2.4),y+H-7,z0-sg*(D/2-2.4)),(sg*(W/2-2.4),y+H-7,z0+sg*(D/2-2.4)),(sg*(W/2-2.4),y+H,z0+sg*(D/2-2.4)),(sg*(W/2-2.4),y+H,z0-sg*(D/2-2.4)),'#8c1f24',99,both=True,ao=.5)
    for sg in(-1,1): s.quad('nhung',(-W/2+2.4,y+H-7,z0+sg*(D/2-2.4)),(W/2-2.4,y+H-7,z0+sg*(D/2-2.4)),(W/2-2.4,y+H,z0+sg*(D/2-2.4)),(-W/2+2.4,y+H,z0+sg*(D/2-2.4)),'#8c1f24',99,both=True,ao=.5)
    s.quad('nhung',(-W/2+2,y+H-6.5,z0+D/2-2),(W/2-2,y+H-6.5,z0+D/2-2),(W/2-2,y+H-6.5,z0-D/2+2),(-W/2+2,y+H-6.5,z0-D/2+2),'#7a181e',30,ao=.4)
    for z in(z0+D/2-1.2,z0-D/2+1.2): s.box('go',0,y+H-1.4,z,W,1.6,2.4,GOD,sub=20)
    for x in(-W/2+1.2,W/2-1.2): s.box('go',x,y+H-1.4,z0,2.4,1.6,D-4.8,GOD,sub=20)
    s.pic('kham',0,y+4,z0+D/2-.35,44,14,m='sonmai',ao=.4)
    # dai dong doc + dinh tan + goc
    for x in(-W/2+3,-W*.155*0-14.5*0-W/2+3,W/2-3): 
        s.box('vang',x,y+.2,z0+D/2-.6,3.4,H-1.6,1.3,V); [s.lathe_x('vang',0,0,0,.01,.01,V) if 0 else s.blob('vang',x,y+3+k*5.2,z0+D/2+.8,.75,VD,1,1,1,0) for k in range(4)]
    for sx in(-1,1):
        s.box('vang',sx*(W/2-.4),y+.2,z0+D/2-3,1.4,H-1.6,3.4,V); s.box('vang',sx*(W/2-.4),y+.2,z0-D/2+3,1.4,H-1.6,3.4,V)
        a=np.linspace(0,pi,8); s.tube('vang',np.stack([a*0+sx*(W/2+1.4),y+13-4.6*np.sin(a),z0+5.4*np.cos(a)],1),.65,V,6); s.box('vang',sx*(W/2+.2),y+11.4,z0+5.4,1.6,3,2,V); s.box('vang',sx*(W/2+.2),y+11.4,z0-5.4,1.6,3,2,V)
    s.box('vang',0,y+.1,z0,W-1,1.5,D-1,V,top=False)
    # khoa tron
    with s.at(0,y+H-3.4,z0+D/2+.2): s.lathe_x('vang',0,0,.4,4.4,1.2,V,18); s.lathe_x('go',0,0,1.05,3.2,.5,'#5e1f14',16); s.lathe_x('vang',0,0,1.3,2.5,.5,VD,14); s.box('nhua',0,-1.8,1.6,.7,2.2,.3,'#2a1408'); s.lathe_x('nhua',0,.5,1.62,.7,.3,'#2a1408',8)
    # nap mo ngua sau
    with s.at(0,y+H+.4,z0-D/2+.6,R=rx(-108)):
        a=np.linspace(0,pi,11); R=D/2; x=np.linspace(-W/2,W/2,5); arc=np.stack([R-R*np.cos(a),R*.62*np.sin(a)],1)
        X=np.stack([np.stack([a*0+q,arc[:,1],arc[:,0]],1) for q in x]); U=np.stack([X[...,0],np.broadcast_to(a*R,X.shape[:2])],2); s.grid('go',X,GO,U,smooth=True,flip=True); Xi=X*A([.94,.86,.9])+A([0,-.2,R*.1]); s.grid('nhung',Xi,'#b02a30',None,smooth=True,ao=.5)
        for q in(-W/2+2.4,-W/6,W/6,W/2-2.4): 
            B=np.stack([np.stack([a*0+q+e,arc[:,1]*1.045+.1,R+(arc[:,0]-R)*1.035],1) for e in(-1.6,1.6)]); s.grid('vang',B,V,None,smooth=True); s.grid('vang',B,V,None,smooth=True,flip=True); [s.blob('vang',q,arc[i,1]*1.05+.3,R+(arc[i,0]-R)*1.05,.7,VD,1,1,1,0) for i in(2,5,8)]
        for sg in(-1,1):
            P=[(sg*W/2,0,0)]+[(sg*W/2,arc[i,1],arc[i,0]) for i in range(11)]; f=[]; c=A([sg*W/2,2.,R])
            for i in range(10): f.append([c,A(P[i+1]),A(P[i+2])])
            f=A(f,float); n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])[:,0]; f[n*sg<0]=f[n*sg<0][:,::-1]; N=np.zeros_like(f); N[...,0]=sg; s.add('go',f,N,f[...,[2,1]],GOD); s.add('nhung',f[:,::-1]-A([sg*1.6,0,0]),-N,None,'#7a181e')
        s.box('go',0,-1,R*2-1.2,W,1.6,2.4,GO,bot=True); [s.box('go',sg*(W/2-1.2),-1,R,2.4,1.6,R*2-4,GO,bot=True) for sg in(-1,1)]; s.box('go',0,-1,.9,W,1.6,2.8,GO,bot=True); s.box('vang',0,-1.4,2*R+.2,7,4.6,1.2,V)
    # cua cai: dong xu cao giua
    r=np.random.default_rng(8); base=lambda x,z:y+H-5.5+6.6*max(0,1-(x/27)**2)*max(0,1-((z-z0)/16.5)**2)**.6
    Xg,Zg=np.meshgrid(np.linspace(-26,26,12),np.linspace(z0+14.2,z0-14.2,7),indexing='ij'); Yg=np.vectorize(base)(Xg,Zg)-.6; s.grid('vang',np.stack([Xg,Yg,Zg],2),'#b9832a',None,smooth=True,ao=.8)
    for i in range(46):
        x=r.uniform(-24,24); z=z0+r.uniform(-12.5,12.5); t=rx(r.uniform(-34,34))@rz(r.uniform(-34,34)); xu(s,x,base(x,z)-.2,z,r.uniform(2.5,3.2),.8,None,t,12)
    for x,z,q in((-11,6,20),(9,8,-24),(-3,-5,70),(15,-4,10)):   # thoi vang
        with s.at(x,base(x,z)+.5,z,q): s.loft('vang',s.rect(8,4,.8),[(-.6,0),(0,.5),(-.9,3.0)],'#ffd675',0,0,0,cap=True,sub=99)
    for x,z,q,k in((-19,4,24,0),(-16.5,-2,40,1),(19,3,-30,2)):   # bao li xi
        with s.at(x,base(x,z)+2.4,z,q,1.,ry(q)@rx(-38)): s.box('nhua',0,-4,0,6.4,9.4,.5,'#d2232a'); s.box('vang',0,3.0,.1,6.5,.7,.6,VD); s.lathe_x('vang',0,.6,.34,1.7,.2,VD,12)
    t=np.linspace(0,1,15); q=np.stack([4+t*20,np.interp(t,[0,.55,.72,1],[y+H+2.2,y+H+.7,y+H-1.5,y+9]),z0+10+np.interp(t,[0,.6,.75,1],[-6,5.0,8.6,8.4])],1); [s.blob('ngoc',*p,.95,'#f6f1e8',1,1,1,0,ao=.4) for p in q]
def _de_le(s): pass
def khi_van_nam(s):
    """Le hoi phuong Nam: ruong + canh mai vang, dua hau, trai dua"""
    s.jit=0.; ruong(s); s.lathe('men' if 0 else 'ngoc',[(2.2,0),(4.2,2.2),(5.0,5.5),(3.6,9),(2.2,10.6),(2.9,12)],-38,5,-14,14,'#3a72a8'); s.lathe('ngoc',[(4.62,3.4),(5.08,5.5),(4.7,6.6)],-38,5,-14,14,'#f0ece0'); canhcay(s,-38,16,-14,34,'#ffd21f','#e08a1a',3,20,(-3,3))
    with s.at(37,5,14): s.blob('ngoc',0,5.4,0,6.6,'#2f7d3a',2,.84,2,.01); [s.tube('nhua',[(6.68*math.sin(p)*math.cos(t),5.4+5.6*math.cos(p),6.68*math.sin(p)*math.sin(t)) for p in np.linspace(.25,pi-.5,8)],.42,'#174a22',4,cap=False,ao=.5) for t in np.arange(7)*2*pi/7]
    with s.at(36,5,-10): s.blob('nhua',0,4.4,0,5,'#6f9a3a',3,.95,2,.03); s.lathe('nhua',[(1.8,8.4),(1.4,9.2),(0,9.3)],0,0,0,8,'#8a6a3a'); s.blob('nhua',-6,3.4,8.6,3.6,'#c98a3a',3,1,2,.03)
def khi_van_tay(s):
    """Le hoi Tay Nguyen: ruong + gia cong chieng, cay neu"""
    ruong(s); x=38; s.g='ENV_SURROUND'
    for z in(-17,17): s.tube('go',[(x,5,z),(x+.5,45,z)],[1.3,1.0],GO,7); s.lathe('go',[(2.4,0),(2.4,1.4),(1.4,2)],x,5,z,8,GOD)
    s.tube('go',[(x+.4,41,-21),(x+.4,41,21)],1.1,GO,7)
    for z,r,yy in((-8.6,7.6,29.5),(9.2,5.8,31.5)):
        with s.at(x+.6,yy,z,72): s.lathe_x('dong',0,0,0,r,1.6,'#c08a3a',22); s.lathe_x('dong',0,0,1.0,r*.72,.7,'#a87228',20); s.blob('vang',0,0,1.2,r*.27,VD,1,.99,2,0); s.tube('nhua',[(-r*.5,r*.8,0),(0,41-yy,0),(r*.5,r*.8,0)],.28,'#c0392b',4,cap=False)
    x=-39; s.tube('go',[(x,5,-12),(x+.6,40,-12),(x+5,56,-11)],[1.1,.8,.35],'#8a6a3e',7)
    for i in range(6): s.lathe('nhua',[(1.45,0),(1.45,2.2)],x+.1*i,9+i*5,-12,8,('#c0392b','#1f1a18','#f1ece0')[i%3])
    s.lathe('nhua',[(4.4,0),(4.8,.5),(4.4,1)],x+.5,38,-12,14,'#c9a45a'); [s.tube('nhua',[(x+.5+4.6*math.cos(t),38,-12+4.6*math.sin(t)),(x+.5+5.0*math.cos(t),30.5,-12+5.0*math.sin(t))],[.3,.75],('#c0392b','#f2c230','#1f6f8a')[i%3],4) for i,t in enumerate(np.arange(9)*2*pi/9)]; s.tube('nhua',[(x+5,56,-11),(x+6.4,47,-10)],[.2,1.2],'#f1ece0',6)
def khi_van_bac(s):
    """Le hoi thu do: ruong + trong hoi, canh dao"""
    s.cell('mtrong',12,12,lambda d,W,H:[d.ellipse((0,0,W,H),fill='#f1e0bd'),d.ellipse((W*.1,H*.1,W*.9,H*.9),outline='#c89a5a',width=int(W*.02))]+[d.polygon([(W/2+W*(.27 if i%2==0 else .10)*math.sin(i*pi/14),H/2-H*(.27 if i%2==0 else .10)*math.cos(i*pi/14)) for i in range(28)],fill='#b3221f'),d.ellipse((W*.42,H*.42,W*.58,H*.58),fill='#e0a93a'),d.ellipse((W*.17,H*.17,W*.83,H*.83),outline='#b3221f',width=int(W*.014))],10); ruong(s)
    with s.at(38,5,-4,-26):
        for sx in(-1,1): s.bar('go',(sx*6.5,0,-6),(sx*4.6,10,3),1.2,GO); s.bar('go',(sx*6.5,0,6),(sx*4.6,10,-3),1.2,GO)
        with s.at(0,18.5,0,R=rx(90-16)):
            s.lathe('son',[(9.2,-7.5),(10.8,-3),(10.9,3),(9.4,7.5)],0,0,0,22,'#b3221f'); s.lathe('go',[(9.6,6.4),(9.9,7.2),(9.5,8)],0,0,0,22,'#6b2a16'); s.lathe('go',[(9.5,-8),(9.9,-7.2),(9.6,-6.4)],0,0,0,22,'#6b2a16'); dia(s,'mtrong',0,8,0,9.5,22); [s.blob('vang',9.9*math.sin(t),6.2,9.9*math.cos(t),.6,VD,1,1,1,0) for t in np.arange(16)*2*pi/16]
        s.bar('go',(-7,27,7),(5,29,9),.7,'#caa06a')
    s.lathe('ngoc',[(2.4,0),(4.6,2.6),(5.2,6),(3.4,10),(2.2,11.4),(3.1,13)],-38,5,-12,14,'#f0ece2'); s.lathe('ngoc',[(4.9,4),(5.26,6),(4.6,7.6)],-38,5,-12,14,'#2f5f9a'); canhcay(s,-38,17,-12,34,'#f28bab','#c0392b',5,22,(-2,3)); s.lathe('go',[(3.6,0),(3.6,.8),(.6,1.4),(.6,26)],-37,5,15,10,GO); s.tube('go',[(-37,31,15),(-36,34,16),(-34,33.5,18)],.6,GO,6); s.tube('nhua',[(-34,33.5,18),(-34,30,18)],.25,GOD,4); denlong(s,-34,18.5,18,5.4,11,'#d8332a')
def khi_van_dong(s):
    """Le hoi duyen hai: ruong + thuyen thung, dieu, den long"""
    ruong(s)
    with s.at(38,5,4,0):
        s.lathe('tranh',[(6,0),(9.6,3),(10.6,6.6),(10.2,7.2),(9.2,6.4),(6,1.4),(0,1.2)],0,0,0,20,'#b98a4e'); s.tube('go',[(10.5*math.cos(t),7,10.5*math.sin(t)) for t in np.linspace(0,2*pi,21)],.65,'#8a5a30',5,cap=False); s.bar('go',(-6,6.4,-8),(8,12.5,9),.8,'#8a5a30'); s.silh('go',[(-1.6,0),(1.6,0),(1.2,6),(-1.2,6)],'#a87040',.6) if 0 else None
        for i,(x,z) in enumerate(((-3,2),(2.4,-3),(1,4))):   # ca
            with s.at(x,3.2+i*.5,z,i*70): s.blob('ngoc',0,0,0,2.6,'#8fb8c8',i,.55,2,.02); s.silh('ngoc',[(-2.2,0),(-4.6,1.6),(-4.6,-1.6)],'#6f9ab0',.4)
    s.tube('go',[(-39,5,-10),(-38,50,-10),(-31,55,-6)],[1.1,.8,.4],GO,7); s.tube('nhua',[(-37.6,40,-10),(-35,36,-14),(-35,33,-14)],.25,'#5a3a22',4); [denlong(s,x,yy,z,r,h,c) for x,yy,z,r,h,c in((-31,38,-6,6,12,'#f0a02a'),(-35,24,-14,4.6,9,'#d8332a'),(-41,29,-3,4.2,8.4,'#3f8fc0'))]; s.tube('nhua',[(-31,55,-6),(-31,50,-6)],.25,'#5a3a22',4); s.tube('nhua',[(-38,42,-10),(-41,40,-3),(-41,37,-3)],.25,'#5a3a22',4)
# ---------- o Hanh Trinh: cot chi duong, va li da, la ban, ban do, the bai
def tram(s,mien,mau):
    """nen chung: cot chi duong ba tam bien, va li da co nhan dan, la ban dong, cuon ban do, ba the bai xoe"""
    s.cell('laban',16,16,lambda d,W,H:[d.ellipse((0,0,W,H),fill='#f4ead0'),d.ellipse((W*.05,H*.05,W*.95,H*.95),outline='#7a5a2a',width=int(W*.012)),d.ellipse((W*.15,H*.15,W*.85,H*.85),outline='#7a5a2a',width=int(W*.008))]+[d.line((W/2+W*.45*math.sin(i*pi/18),H/2+H*.45*math.cos(i*pi/18),W/2+W*(.38 if i%9==0 else .41)*math.sin(i*pi/18),H/2+H*(.38 if i%9==0 else .41)*math.cos(i*pi/18)),fill='#7a5a2a',width=int(W*.012)) for i in range(36)]+[d.polygon([(W/2+W*r1*math.sin(i*pi/4),H/2-H*r1*math.cos(i*pi/4)),(W/2+W*.08*math.sin(i*pi/4+k*pi/8),H/2-H*.08*math.cos(i*pi/4+k*pi/8)),(W/2,H/2)],fill=c) for i in range(8) for r1 in((.32,) if i%2==0 else (.22,)) for k,c in((1,'#b98a3a'),(-1,'#7a4a22'))]+[d.text((W/2+W*.29*x,H/2+H*.29*y),ch,font=font(int(W*.12),True,True),fill='#8a1f1a',anchor='mm') for ch,x,y in(('B',.72,-.72),('N',-.72,.72),('Đ',.72,.72),('T',-.72,-.72))],11)
    def the(k):
        def f(d,W,H):
            d.rounded_rectangle((0,0,W,H),int(W*.09),fill='#f7efdc'); d.rounded_rectangle((W*.05,H*.035,W*.95,H*.965),int(W*.07),outline='#d2a23a',width=int(W*.03)); d.rounded_rectangle((W*.10,H*.07,W*.90,H*.93),int(W*.05),fill=mau if k==1 else ('#1f5f6b' if k==0 else '#8a1f1a')); cx,cy=W/2,H/2; R=W*.27; p=[(cx+(R if i%2==0 else R*.40)*math.sin(i*pi/14),cy-(R if i%2==0 else R*.40)*math.cos(i*pi/14)) for i in range(28)]; d.ellipse((cx-W*.33,cy-W*.33,cx+W*.33,cy+W*.33),outline='#f0cf7a',width=int(W*.02)); d.polygon(p,fill='#f0cf7a'); d.text((cx,cy),'?',font=font(int(W*.30),True,True),fill='#5a2a12',anchor='mm')
            for sx,sy in((.18,.13),(.82,.13),(.18,.87),(.82,.87)): d.ellipse((W*sx-W*.03,H*sy-W*.03,W*sx+W*.03,H*sy+W*.03),fill='#f0cf7a')
        return f
    for k in range(3): s.cell(f'the{k}',14,20,the(k),7)
    s.cell('bd',22,14,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#ecdcb4'),d.polygon([(W*x,H*y) for x,y in((.42,.08),(.62,.10),(.70,.22),(.56,.32),(.52,.42),(.60,.56),(.66,.70),(.60,.82),(.46,.90),(.44,.84),(.54,.74),(.52,.62),(.44,.48),(.42,.36),(.34,.26),(.30,.14))],fill='#8aa860',outline='#5a4a2a',width=int(H*.012)),d.line([(W*.48,H*.18),(W*.50,H*.38),(W*.58,H*.60),(W*.55,H*.80)],fill='#b3221f',width=int(H*.02))]+[d.ellipse((W*x-H*.012,H*y-H*.012,W*x+H*.012,H*y+H*.012),fill='#5a4a2a') for x,y in((.80,.42),(.83,.45),(.80,.48),(.84,.72),(.88,.75),(.82,.78),(.87,.80))]+[d.text((W*.82,H*.36),'Hoàng Sa',font=font(int(H*.06),True),fill='#5a4a2a',anchor='mm'),d.text((W*.84,H*.88),'Trường Sa',font=font(int(H*.06),True),fill='#5a4a2a',anchor='mm')],10)
    s.cell('vl',34,22,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#9a5a2c')]+[d.rectangle((W*x,H*y,W*(x+w),H*(y+h)),fill=c,outline='#f4ead0',width=int(H*.012)) for x,y,w,h,c in((.27,.10,.20,.30,'#c0392b'),(.52,.56,.24,.32,'#1f6f8a'),(.25,.54,.20,.26,'#3f8a4a'))]+[d.text((W*x,H*y),tx,font=font(int(H*.085),True),fill='#ffffff',anchor='mm') for x,y,tx in((.37,.25,'HUẾ'),(.64,.72,'HỘI AN'),(.35,.67,'SA PA'))]+[d.ellipse((W*.55,H*.12,W*.73,H*.42),outline='#f0cf7a',width=int(H*.02)),d.text((W*.64,H*.27),'VN',font=font(int(H*.10),True,True),fill='#f0cf7a',anchor='mm')],6)
    B=((mien,mau,1),('KHÁM PHÁ','#b3301f',-1),('34 TỈNH THÀNH','#1f5f6b',1))
    for i,(tx,c,_) in enumerate(B): s.cell(f'b{i}',26,6.4,bien(tx,c,'#fff3d2','#f0cf7a',False,.62),9)
    be(s,118,78,5.)
    # cot chi duong
    s.lathe('da',[(5.4,0),(5.0,2.2),(2.4,3.4)],-8,5,-20,10,'#a8a294'); s.tube('go',[(-8,7,-20),(-8,66,-20)],[1.9,1.6],GO,8); s.lathe('vang',[(1.8,0),(2.6,1.2),(2.0,2.8),(0,4.6)],-8,66,-20,10,VD)
    for i,(tx,c,sg) in enumerate(B):
        with s.at(-8,56-i*9.6,-18.4,(10,-9,5)[i]):
            L=29.; x0=-7.; P=[(x0,0),(x0+L,0),(x0+L+5,4),(x0+L,8),(x0,8),(x0+2.4,4)]; P=P if sg>0 else [(-q,w) for q,w in P][::-1]; s.silh('go',P,hx(c)*.95,1.8); s.pic(f'b{i}',sg*(x0+L/2+1),.8,.95,L*.9,6.4,ao=.3); [s.blob('vang',0,4+k,1.1,.6,VD,1,1,1,0) for k in(-2.6,2.6)] if 0 else None
    # va li da
    with s.at(-32,5,-9,14):
        s.loft('min',s.rect(38,14,2.2),[(-.6,0),(0,.8),(0,24.2),(-.6,25)],'#9a5a2c',0,0,0,cap=True,sub=99); s.pic('vl',0,1.5,7.05,34,22,ao=.3); s.tube('min',[(x*18.9*1.0,y_,0) for x,y_ in((-1,12.5),(1,12.5))],.01,'#5a2f16',3) if 0 else None
        for x in(-11.5,11.5): s.loft('min',s.rect(3,14.8,.4),[(0,-.1),(0,25.4)],'#5a2f16',x,0,0,cap=True,sub=99); s.box('vang',x,17,7.6,3.8,3.2,.7,V)
        for sx in(-1,1):
            for sz in(-1,1): [s.blob('vang',sx*17.6,yy,sz*5.8,2.0,V,1,1,1,0) for yy in(1.6,23.4)]
        s.tube('min',[(-6,25,0),(-5,28.4,0),(0,29.4,0),(5,28.4,0),(6,25,0)],1.0,'#5a2f16',7)
        s.box('min',0,25.2,-1,0.1,.1,.1,'#5a2f16')
    # la ban lon dat nghieng tren gia
    with s.at(14,5,17,-8):
        s.box('go',0,0,-2,17,1.6,12,GOD); s.bar('go',(-6,1.4,-6),(-6,11,-4.4),1.4,GO); s.bar('go',(6,1.4,-6),(6,11,-4.4),1.4,GO)
        with s.at(0,8.6,-1.2,0,1.,rx(52)): s.lathe('vang',[(9.6,-1.8),(10.8,-1.2),(11.0,.8),(10.2,1.6),(9.5,1.3),(9.3,.6)],0,0,0,28,V); dia(s,'laban',0,.6,0,9.4,26); [s.silh('nhua',[(0,0),(1.3,0),(0,8.2),(-1.3,0)],'#fff',.1) if 0 else s.grid('son',A([[(-1.2*q,1.5,0),(0,2.0,0),(1.2*q,1.5,0)],[(0,1.5,-8.2*q),(0,1.6,-8.2*q),(0,1.5,-8.2*q)]]),c,None) for q,c in((1,'#c4281f'),(-1,'#2a3f58'))]; s.lathe('vang',[(1.1,1.2),(1.1,2.4),(0,2.8)],0,0,0,10,VD); s.lathe('vang',[(1.4,0),(1.7,1),(1.2,2),(0,2.2)],0,0,-11.6,8,V)
    # ban do trai + cuon
    with s.at(2,5.15,30,3): s.quad('at',(-14,0,5.6),(14,0,5.6),(14,.0,-9.6),(-14,0,-9.6),'#ffffff',99,uv=s.uv('bd'),ao=.5); [s.tube('nhua',[(sg*14.6,1.1,5.8),(sg*14.6,1.1,-9.8)],1.25,'#e2cf9c',9) for sg in(-1,1)]; [s.lathe_z(0) if 0 else s.tube('go',[(sg*14.6,1.1,a),(sg*14.6,1.1,a+(2 if a>0 else -2))],.8,GO,7) for sg in(-1,1) for a in(5.8,-9.8)]
    # ba the bai xoe tren gia
    with s.at(38,5,4,-14):
        s.box('go',0,0,0,30,3.2,9,GOD); s.box('vang',0,3.2,2.6,28,.6,1.2,V)
        for k,(a,x,z) in enumerate(((15,-7.6,-1.4),(0,0,.1),(-15,7.6,1.5))):
            with s.at(x,2.6,z,0,1.,rx(-12)@rz(a)): s.pic(f'the{k}',0,0,.35,20,28.6,m='atm',ao=.25); s.pic(f'the{k}',0,0,-.35,20,28.6,m='atm',r=180,ao=.25); s.loft('nhua',s.rect(18.4,.6),[(0,1),(0,27.6)],'#efe2c2',0,0,0,sub=99)
def co_hoi_nam(s):
    """Hanh trinh phuong Nam: ghe cho no trai cay, cay dua"""
    tram(s,'PHƯƠNG NAM','#2f7d4a'); 
    s.g='ENV_SURROUND'
    with s.at(-35,5,23,0): s.lathe('nuocf',[(19,0),(18,.9),(0,1.1)],0,0,0,20,'#4f9aa8',k=(1.,.62)); s.boat(0,1,32,8,1.4,'#8a4a26','mui','#d8b06a'); [s.blob('ngoc',x,4.6,z,1.5,c,i,1,1,.03) for i,(x,z,c) in enumerate(((8,3,'#f0a020'),(10,2.4,'#5a9a34'),(9,4.4,'#e8622a'),(6.6,2.2,'#d8b83a')))]
    s.palm(-50,-30,46,17,3,5)
def co_hoi_tay(s):
    """Hanh trinh Tay Bac: ruong bac thang, nui, nha san nho"""
    tram(s,'TÂY BẮC','#7a3f8a')
    s.g='ENV_SURROUND'
    with s.at(-36,5,23,0,(1.05,.80,1.1)):
        for i in range(7): r=17.5*(1-i*.125); s.loft('datho',[(r*(1+.13*math.sin(3*t+i*.5))*math.cos(t),r*.62*(1+.10*math.cos(2*t+i*.4))*math.sin(t)) for t in np.linspace(0,2*pi,19)[:-1]],[(0,i*2.6),(-.3,i*2.6+2.6)],'#8a6a3a',i*.8,0,-i*.55,sub=99,smooth=True,cap=True,capm='nhua',capc=('#d9b84a','#8fb84a','#c9c04a','#6fa844')[i%4])
        s.box('go',5,18.2,-3,5,3,4,'#7a4a2a'); s.loft('tranh',s.rect(7.6,6.4),[(0,21.2),(-3.,25.4)],'#8a6f42',5,0,-3,cap=True,sub=99)
    s.pine(-46,-29,42,10,'#3f7a4a',2,5); s.pine(24,-30,30,8,'#4f8a4a',5,5)
def co_hoi_bac(s):
    """Hanh trinh Kinh Bac: cong lang, non quai thao, cay da"""
    tram(s,'KINH BẮC','#b3561f')
    s.g='ENV_SURROUND'
    with s.at(-35,5,25,8,(1,.86,1)):
        s.wall('vuacu',30,16,5,[dict(x=0,w=8,h=6,k='vom'),dict(x=-10.6,w=4.4,h=4.6,k='vom'),dict(x=10.6,w=4.4,h=4.6,k='vom')],'#dcc9a0',seg=6)
        s.loft('ngoi',s.rect(34,8),[(0,16),(0,16.6),(-3.6,20)],'#a8492c',0,0,-2.5,cap=True,sub=9); s.box('vuacu',0,19,-2.5,15,6,4,'#dcc9a0'); s.loft('ngoi',s.rect(20,8),[(0,25),(0,25.6),(-3.8,30)],'#a8492c',0,0,-2.5,cap=True,sub=9); [s.silh('vuacu',[(0,0),(2.4,0),(3.6,3.2),(1.2,1.6)] if sg>0 else [(0,0),(-1.2,1.6),(-3.6,3.2),(-2.4,0)],'#dcc9a0',1) for sg in()]
    with s.at(-44,5,-28): s.tree(0,0,40,13,'#4f8a3a','la',4,0,k=3,n=10)
    with s.at(-9,35.2+31.6,-20): pass
def co_hoi_dong(s):
    """Hanh trinh di san mien Trung: thap Cham, phi lao"""
    tram(s,'DI SẢN','#1f6f8a')
    s.g='ENV_SURROUND'
    with s.at(-37,5,21,10,.52): cham(s,0,0,30,58,'#c8693f',2,3)
    s.palm(-50,-30,44,16,6,5)
def thue_thu_nhap(s):
    """Tram thu thue: ban tinh go, hom thu, so ghi, cot xu"""
    s.cell('xu',6,6,o_xu,14); s.cell('hom',26,9,bien('THUẾ THU NHẬP','#7c1a16','#ffe2a0','#e0b050',True,.52),10); s.cell('so',18,22,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#faf4e2')]+[d.line((W*.08,H*(.12+.075*i),W*.92,H*(.12+.075*i)),fill='#9ab0c0',width=int(H*.005)) for i in range(11)]+[d.line((W*(.12+.05*(i%3)),H*(.105+.075*i),W*(.45+.08*((i*5)%4)),H*(.105+.075*i)),fill='#3a4a6a',width=int(H*.012)) for i in range(11)]+[d.text((W*.88,H*(.10+.075*i)),str((i*37+45)%90+10),font=font(int(H*.05),True),fill='#a8302a',anchor='rm') for i in range(11)],8)
    be(s,118,78,5.)
    with s.at(-30,5,-14,10):   # hom thu thue
        s.loft('go',s.rect(36,24,1.2),[(-1,0),(0,1),(0,24),(-.6,25)],GO,0,0,0,cap=True,sub=13); s.loft('vang',s.rect(37,25,1.2),[(0,1.4),(0,3.2)],V,0,0,0,sub=99); s.loft('vang',s.rect(37,25,1.2),[(0,20.6),(0,22.4)],V,0,0,0,sub=99); s.pic('hom',0,7,12.4,31,10.6,ao=.3); s.box('vang',0,24.8,0,15,.8,4,V); s.box('nhua',0,25.4,0,12,.3,1.4,'#1c1008')
        with s.at(0,30.5,0,18): s.lathe_x('vang',0,0,0,5.2,1.1,VD,18)
    for i,(x,z,n) in enumerate(((2,-22,14),(10.5,-19,10),(5,-13.6,7),(13.4,-11.6,4),(-2.6,-13,3))): chong(s,x,z,n,3.9,1.25,5,i)
    with s.at(36,5,-12,-12):   # so mo + but
        s.box('min',0,0,0,44,1.4,30,'#6a2418'); [s.grid('at',np.stack([np.stack([sg*(k*20.),1.4+2.2*np.sin(np.clip(k,0,1)*pi*.86+.24),k*0+13.5],1) if j==0 else np.stack([sg*(k*20.),1.4+2.2*np.sin(np.clip(k,0,1)*pi*.86+.24),k*0-13.5],1) for j in(0,1)],1),'#ffffff',np.stack([np.stack([s.uv('so')[0]+(s.uv('so')[2]-s.uv('so')[0])*(k if sg>0 else 1-k),k*0+(s.uv('so')[3] if j==0 else s.uv('so')[1])],1) for j in(0,1)],1),smooth=True,flip=sg<0,ao=.5) for sg in(-1,1) for k in [np.linspace(0,1,7)]]
        s.tube('go',[(6,5,10),(17,7.6,-4)],[.3,.9],'#5a2a16',7); s.lathe('ngoc',[(2.6,0),(3.4,1.4),(3.0,3.6),(1.6,4.6),(2.0,5.2)],27,0,-4,12,'#2f5f9a') if 0 else None
    with s.at(4,5,21,0):       # ban tinh go
        W,D=86,24
        for z in(-D/2,D/2): s.box('go',0,0,z,W,5.2,2.6,GO)
        for x in(-W/2+1.3,W/2-1.3): s.box('go',x,0,0,2.6,5.2,D-2.4,GO)
        s.box('go',0,0,-4.4,W-4,5.2,1.8,GOD); s.box('go',0,0,0,W-2,.8,D-2,'#c99a62'); v=[3,1,4,6,0,2,7,5,1,8,3,9,2]
        for i in range(13):
            x=-W/2+7+i*6; s.tube('dong',[(x,2.8,-D/2),(x,2.8,D/2)],.35,'#c9a05a',4,cap=False); a,b=v[i]//5,v[i]%5; C='#b3301f' if i%3==0 else '#5a2414'
            Z=[-10.0+k*2.7+(0 if not a else .0) for k in range(1)]+[-7.0 if a else -10.0][:0]+[-2.0+k*2.4+(0 if k<b else 2.2) for k in range(4)]
            for z in Z: s.lathe_z_(x,z,C) if hasattr(s,'lathe_z_') else _hat(s,x,z,C)
def _hat(s,x,z,C):
    with s.at(x,2.8,z,0,1.,rx(90)): s.lathe('da2',[(1.1,-1.1),(2.6,0),(1.1,1.1)],0,0,0,9,C)
def thue_di_san(s):
    """Quy ton tao di san: cuon thu, tru bieu, dinh huong, hom cong duc"""
    s.cell('xu',6,6,o_xu,14); s.cell('hom',22,8,bien('QUỸ DI SẢN','#7c1a16','#ffe2a0','#e0b050',True,.55),10)
    def ct(d,W,H):
        d.rectangle((0,0,W,H),fill='#b3301f'); b=int(H*.04); d.rectangle((b,b,W-b,H-b),outline='#e8c25a',width=b); cx,cy=W/2,H*.40; r=H*.24; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#e8c25a'); p=[(cx+(r*.9 if i%2==0 else r*.4)*math.sin(i*pi/14),cy-(r*.9 if i%2==0 else r*.4)*math.cos(i*pi/14)) for i in range(28)]; d.polygon(p,fill='#b3301f'); d.ellipse((cx-r*.22,cy-r*.22,cx+r*.22,cy+r*.22),fill='#fff0c0'); d.text((cx,H*.80),'DI SẢN VIỆT NAM',font=font(int(H*.12),True,True),fill='#ffe9b0',anchor='mm')
        for sg in(-1,1):
            for i in range(4): x=cx+sg*W*(.21+.062*i); y=H*(.40+.10*math.sin(i*1.7)); q=H*(.075-.008*i); d.ellipse((x-q,y-q,x+q,y+q),outline='#e8c25a',width=int(H*.022)); d.ellipse((x-q*.35,y-q*.35,x+q*.35,y+q*.35),fill='#e8c25a')
            d.line([(cx+sg*W*(.17+.27*k/12),H*(.60+.025*math.sin(k*1.4))) for k in range(13)],fill='#e8c25a',width=int(H*.02))
    s.cell('cthu',48,24,ct,8); be(s,118,78,5.)
    with s.at(0,5,-20):       # cuon thu
        s.loft('da',s.rect(76,12),[(0,0),(0,2.4),(-1,3.2)],'#b8b0a0',0,0,0,cap=True,sub=14); s.loft('vuacu',s.rect(52,5),[(0,3),(0,31)],'#e4d3ab',0,0,0,cap=True,sub=16); s.pic('cthu',0,5,2.6,48,24,ao=.3)
        for sg in(-1,1): 
            a=np.linspace(-.3,1.55*pi,14); P=[(sg*(30+5.*math.cos(q)*(1-.09*q)),25+5.4*math.sin(q)*(1-.09*q)) for q in a]; s.tube('vuacu',[(x,y,0) for x,y in P],np.linspace(2.2,1.1,14),'#e4d3ab',7); s.loft('vuacu',s.rect(5.6,5.6,.6),[(0,3),(0,34),(1,35),(1,36.4),(-.6,37.4)],'#e4d3ab',sg*27.6,0,0,cap=True,sub=14); s.lathe('vang',[(1.2,0),(2.6,1.6),(3.0,3.2),(1.2,5.6),(0,8)],sg*27.6,37.4,0,8,V)
        with s.at(0,0,0,90): maihoi(s,13,54,31,7,'#b0482a',cong=1.3,vuon=1.6)
    # dinh huong dong
    with s.at(24,5,14): 
        s.lathe('dong',[(0,10),(7,10.4),(9.6,13),(10.2,17),(9.0,20.6),(8.2,21.6),(9.4,22.6),(9.4,23.6),(7.4,23.6),(6.6,21.4)],0,0,0,20,'#b8803a'); [s.tube('dong',[(7*math.sin(t),12,7*math.cos(t)),(9.4*math.sin(t),6.5,9.4*math.cos(t)),(8.2*math.sin(t),0,8.2*math.cos(t))],[2.0,1.4,1.8],'#a87030',7) for t in(0,2*pi/3,4*pi/3)]; [s.tube('dong',[(sg*8.6,22,0),(sg*13,24,0),(sg*13.6,29,0),(sg*10.6,30,0)],.95,'#c9924a',6) for sg in(-1,1)]; s.lathe('nhua',[(6.8,22.4),(0,22.9)],0,0,0,12,'#cfc6b4')
        for i,(x,z) in enumerate(((0,0),(2,-1),(-2,-.8))): s.tube('nhua',[(x*.6,22.6,z*.6),(x,34,z)],.34,'#b3301f',4); s.blob('den',x,34.3,z,.55,'#ffb060',1,1,1,0,ao=0.)
    with s.at(-24,5,14,8):
        s.loft('go',s.rect(28,17,1),[(-.8,0),(0,1),(0,15.4),(1,16),(1,17.4)],'#8a2a1c',0,0,0,cap=True,sub=99); s.loft('vang',s.rect(28.6,17.6,1),[(0,1.6),(0,2.8)],V,0,0,0,sub=99); s.pic('hom',0,4.2,8.7,24,9,ao=.3); s.box('nhua',0,17.3,0,13,.35,1.5,'#1c1008')
        with s.at(0,22,0,30): s.lathe_x('vang',0,0,0,4.6,1.,VD,18)
    for i,(x,z,n) in enumerate(((3,17,7),(-3,22,4),(9,25,3))): chong(s,x,z,n,3.5,1.15,5,i+4)
    s.pot(-50,-8,1.25,5,'#2f5f8a','bonsai','#4d7d38',2); s.pot(50,-8,1.25,5,'#2f5f8a','bonsai','#4d7d38',5)
# ---------- bon o goc (mau dung xoay 45 do, mat quay ra goc ban)
TOC=('#1b1512','#2a1f18')
@nen
def nguoi(s,x,z,ao='#c0392b',quan='#2f3540',r=0,y=0,non=False,h=1.,tay=0,xach=None):
    """hinh nguoi nho cao khoang 11"""
    with s.at(x,y,z,r,h):
        for sg in(-1,1): s.tube('nhua',[(sg*.75,0,0),(sg*.7,2.6,0),(sg*.6,5.2,0)],[.55,.6,.75],quan,6); s.tube('nhua',[(sg*1.5,8.6,0),(sg*2.1,6.9,.3),(sg*(2.2),5.4,.9)] if not(tay and sg>0) else [(1.5,8.6,0),(2.8,9.8,.2),(3.1,12.2,.4)],[.55,.45,.4],ao,5)
        s.lathe('nhua',[(1.35,4.6),(1.5,6),(1.75,8.2),(1.3,9.2),(.5,9.5)],0,0,0,9,ao,k=(1.1,.75)); s.blob('nhua',0,10.8,0,1.25,'#e9b894',1,1.05,2,0); s.blob('nhua',0,11.2,-.25,1.32,TOC[int(abs(x*7+z))%2],2,.95,1,.02)
        if non: s.lathe('tranh',[(3.0,11.4),(0,13.6)],0,0,0,12,'#e8d6a0'); s.lathe('tranh',[(0,13.2),(3.0,11.35)],0,0,0,12,'#b89c62')
        if xach: s.box('min',-2.4,1.2,1.,1.,3.2,3.6,xach)
def goc_ban(s,g,lui): return s.at(-lui*math.sin(math.radians(g)),0,-lui*math.cos(math.radians(g)),g)
def go_khoi_hanh(s):
    """Khoi hanh: cong chao mai ngoi hai tang, cot moc Km 0, san da khac la ban, co va den long"""
    def moc(d,W,H):
        d.rectangle((0,W*.5,W,H),fill='#f7f4ec'); d.pieslice((0,0,W,W),180,360,fill='#c8202a'); d.rectangle((0,W*.49,W,W*.56),fill='#c8202a'); d.text((W/2,W*.36),'VIỆT NAM',font=font(int(W*.135),True),fill='#ffffff',anchor='mm'); d.text((W/2,H*.66),'KM 0',font=font(int(W*.32),True),fill='#1d1d1f',anchor='mm'); d.text((W/2,H*.87),'34 TỈNH THÀNH',font=font(int(W*.095),True),fill='#a8202a',anchor='mm')
    s.cell('moc',24,34,moc,9); s.cell('kh',52,11,bien('KHỞI HÀNH','#a81c1c','#ffe08a','#f0c55c',True,.66),9)
    def san(d,W,H):
        c=W/2; d.rectangle((0,0,W,H),fill='#cfc3a8'); [d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),fill=f,outline='#8a7a5c',width=int(W*.006)) for r,f in((.98,'#b8a888'),(.90,'#ded3ba'),(.62,'#c4b08a'),(.56,'#e8dfc8'))]; [d.line((c+c*.62*math.cos(i*pi/12),c+c*.62*math.sin(i*pi/12),c+c*.90*math.cos(i*pi/12),c+c*.90*math.sin(i*pi/12)),fill='#a8987a',width=int(W*.006)) for i in range(24)]; q=[(c+c*(.52 if i%2==0 else .2)*math.sin(i*pi/14),c-c*(.52 if i%2==0 else .2)*math.cos(i*pi/14)) for i in range(28)]; d.polygon(q,fill='#a8402a',outline='#7a5a2a')
    s.cell('san',60,60,san,4.4)
    with goc_ban(s,45,20):
        s.loft('go',s.rect(150,132,22),[(0,0),(0,2.6),(-1.2,3.4)],GO,0,0,0,sub=22); s.loft('vang',s.rect(150,132,22),[(-1.2,3.4),(-.6,4.0),(-1.4,4.6)],V,0,0,0,sub=99); s.loft('da',s.rect(150,132,22),[(-1.8,4.6),(-1.8,5)],'#c9bda2',0,0,0,cap=True,sub=22)
        dia(s,'san',0,5.12,20,40,32)
        # cong chao: 4 cot son son, xa ngang cham, hai tang mai
        for x in(-54,-25,25,54):
            for z in(-34,-14): s.lathe('da',[(4.4,0),(4.4,1.6),(3.4,3),(2.8,3.6)],x,5,z,12,'#a8a294'); H_=46 if abs(x)<30 else 35; s.lathe('son',[(2.5,3.4),(2.5,H_)],x,5,z,12,'#b3221f'); s.lathe('vang',[(2.7,3.6),(2.9,4.4),(2.7,5.2)],x,5,z,12,V); s.lathe('vang',[(2.7,H_-5),(2.9,H_-4),(2.7,H_-3)],x,5,z,12,V)
        for z in(-34,-14):
            s.box('go',0,43,z,56,5.4,2.4,'#8a2a1c',sub=20); s.box('vang',0,48.4,z,57,.9,2.8,V); [s.box('go',sg*39.5,33,z,31,4.6,2.2,'#8a2a1c',sub=20) for sg in(-1,1)]; [s.box('vang',sg*39.5,37.6,z,31,.8,2.6,V) for sg in(-1,1)]
            [s.silh('go',[(0,0),(sg*7,0),(sg*3,-2),(sg*1.2,-6),(0,-7)] if sg<0 else [(0,-7),(1.2,-6),(3,-2),(7,0),(0,0)],'#c08a3a',1.2) if 0 else None for sg in(-1,1)]
        for x in(-54,-25,25,54): s.box('go',x,(43 if abs(x)<30 else 33),-24,2.2,4.4,20,'#8a2a1c')
        s.box('go',0,32.4,-10.4,50,11.4,1.6,'#5a1c12'); s.pic('kh',0,32.8,-9.5,48,10.6,ao=.1); [s.tube('vang',[(x,43.6,-10.4),(x,47,-13)],.4,V,4) for x in(-18,18)]
        with s.at(0,0,-24,90): maihoi(s,42,70,51,15,'#b0482a',cong=1.45,hoi='#a8301f',vuon=3.2,bor=.9); s.box('vang',0,65.4,0,1.6,2.2,62,V)
        for sg in(-1,1):
            with s.at(sg*41,0,-24,90): maihoi(s,38,34,39.5,11,'#b0482a',cong=1.45,hoi='#a8301f',vuon=2.6,bor=.8)
            s.dragon('vang',V,14,1.2) if 0 else None
        with s.at(0,67.4,-24): [s.tube('vang',[(sg*(4+20*u),1.0+2.2*math.sin(u*9)+2*u,0) for u in np.linspace(0,1,12)],np.linspace(.6,1.35,12),V,6) for sg in(-1,1)]; s.lathe('den',[(0,0),(2.6,1.2),(3.4,3.4),(2.6,5.6),(0,6.8)],0,.6,0,12,'#ffcf5a',ao=0.)
        for x,yy,z in((-39.5,20.5,-12),(39.5,20.5,-12)): s.tube('nhua',[(x,33,z),(x,yy+9.5,z)],.25,GOD,4); denlong(s,x,yy,z,5.2,10,'#e0382c')
        # cot moc Km 0
        with s.at(0,5,20): s.loft('da',s.rect(38,24,2),[(0,0),(0,2.6),(-1,3.2)],'#a39c8a',0,0,0,cap=True,sub=14); s.loft('da',s.rect(32,18,1.5),[(0,3.2),(0,5.8),(-.8,6.4)],'#bdb49e',0,0,0,cap=True,sub=14); a=np.linspace(0,pi,13); w=12.; prof=[(w,6.4)]+[(w*math.cos(q),6.4+22+w*math.sin(q)) for q in a]+[(-w,6.4)]; s.silh('son',prof,'#f2efe6',8.4); s.silh('son',[(w*1.02*math.cos(q),6.4+22+w*1.02*math.sin(q)) for q in a]+[(-w*1.02,6.4+20.4),(w*1.02,6.4+20.4)],'#c8202a',8.7); s.pic('moc',0,6.4,4.42,24,34,m='atm',ao=.25); s.pic('moc',0,6.4,-4.42,24,34,m='atm',r=180,ao=.25)
        for sg in(-1,1): s.flag(sg*60,5,20,46,20,r=-14 if sg>0 else -14,ph=sg); s.pot(sg*36,34,1.5,5,'#2f5f8a','bonsai','#4d7d38',2+sg); s.lathe('da',[(3,0),(3,1.4),(1.4,2.4)],sg*60,5,20,10,'#a8a294')
        nguoi(s,-22,44,'#3f8a5a','#2f3540',30,5,xach='#8a4a2a',tay=1); nguoi(s,24,46,'#d8a02a','#3a4a6a',-24,5,non=True)
def _pha(s,xe=True):
    """pha cho xe hai dau, dai 84"""
    B='#e8ecec'; X_='#1f5f8a'; w=17.
    s.loft('son',[(-40,-10),(-32,-w),(32,-w),(40,-10),(40,10),(32,w),(-32,w),(-40,10)],[(-4,0),(0,3),(0,6.4)],X_,0,0,0,sub=30); s.loft('son',[(-40,-10),(-32,-w),(32,-w),(40,-10),(40,10),(32,w),(-32,w),(-40,10)],[(.3,5.2),(.3,6.2)],'#ffffff',0,0,0,sub=99); s.poly('nhua',[(-40,-10),(-32,-w),(32,-w),(40,-10),(40,10),(32,w),(-32,w),(-40,10)],6.4,'#66747a')
    for k in(-1,1): s.quad('nhua',(-30,6.5,k*.35-.35),(-30,6.5,k*.35+.35),(30,6.5,k*.35+.35),(30,6.5,k*.35-.35),'#f0c040',99) if k>0 else None
    for sg in(-1,1):
        s.box('son',0,6.4,sg*(w-1.4),58,3.4,1.6,B,sub=20); s.box('son',0,9.8,sg*(w-1.4),58,.5,2.0,X_)
        for x in(-20,-7,7,20): s.box('son',x,9.8,sg*(w-1.6),2.2,9.4,1.8,B)
        for x in(-26,-13.5,0,13.5,26): a=np.linspace(0,2*pi,11); s.tube('nhua',[(x+1.7*math.cos(q),8.2+1.7*math.sin(q),sg*(w-.3)) for q in a],.5,'#e8622a',5,cap=False)
    s.box('son',0,19.2,0,48,1.4,w*2,B,sub=20,bot=True); s.box('son',0,20.6,0,48.4,.6,w*2+.4,X_)
    s.box('son',0,21.2,0,26,8.2,20,B,sub=20); [s.box('bong',0,24.6,sg*10.05,24,3,.2,'#22343e') for sg in(-1,1)]; [s.box('bong',sg*13.05,24.6,0,.2,3,17.6,'#22343e') for sg in(-1,1)]; s.box('son',0,29.4,0,29,1.2,23,X_); s.lathe('son',[(2.4,0),(2.1,7)],-6,30.6,0,12,'#c8202a'); s.lathe('son',[(2.35,3),(2.25,4.6)],-6,30.7,0,12,'#ffffff'); s.tube('kim',[(6,30.6,0),(6,40,0)],[.5,.3],'#cfd6da',6); s.flag(9,30.6,4,13,9)
    [s.lathe('nhua',[(.9,0),(.9,.4),(0,.8)],x,21.2,z,6,'#e8622a') for x in(-20,20) for z in(-12,12)]
    for sg in(-1,1): s.quad('nhua',(sg*40,6.4,-9.6*sg),(sg*40,6.4,9.6*sg),(sg*49,15,8.6*sg),(sg*49,15,-8.6*sg),'#5a686e',99,both=True); s.bar('kim',(sg*40,6.6,9),(sg*49,15,8.2),.7,'#cfd6da'); s.bar('kim',(sg*40,6.6,-9),(sg*49,15,-8.2),.7,'#cfd6da')
    if xe:
        with s.at(0,6.5,0): oto(s,-20,-7,0,'#d8a02a','con'); oto(s,-18,7,0,'#c8302a','con'); oto(s,3,6.4,0,'#e8e8e4','xe'); oto(s,6,-7,0,'#2f6f9a','con'); oto(s,22,-6.6,0,'#3f8a5a','con')
def lo_chuyen_pha(s):
    """Lo chuyen pha: pha da roi ben, song bot trang, barie ha, dong ho va hai nguoi lo pha"""
    s.cell('lo',46,9,bien('LỠ CHUYẾN PHÀ','#8a1f1a','#fff0c8','#e8c25a',False,.62),8); s.cell('dh',10,10,lambda d,W,H:[d.ellipse((0,0,W,H),fill='#fbf8ee',outline='#1f2a30',width=int(W*.06))]+[d.line((W/2+W*.40*math.sin(i*pi/6),H/2-H*.40*math.cos(i*pi/6),W/2+W*.33*math.sin(i*pi/6),H/2-H*.33*math.cos(i*pi/6)),fill='#1f2a30',width=int(W*.035)) for i in range(12)]+[d.line((W/2,H/2,W/2+W*.17*math.sin(2.7),H/2-H*.17*math.cos(2.7)),fill='#1f2a30',width=int(W*.06)),d.line((W/2,H/2,W/2+W*.29*math.sin(.5),H/2-H*.29*math.cos(.5)),fill='#c8202a',width=int(W*.04))],12)
    with goc_ban(s,-45,20):
        P=s.rect(152,134,24); s.loft('go',P,[(0,0),(0,4.4),(-1.2,5.2)],GO,0,0,0,sub=22); s.loft('vang',P,[(-1.2,5.2),(-.6,5.8),(-1.6,6.4),(-2.4,6.0),(-2.4,3.4)],V,0,0,0,sub=99)
        # nuoc co song va vet bot
        X,Z=np.meshgrid(np.linspace(-73,73,27),np.linspace(24,-64,19),indexing='ij'); lim=np.clip((np.abs(X)+np.abs(Z)-(76+67-24-3)),0,None); X=X-np.sign(X)*lim*.5; Z=Z-np.sign(Z)*lim*.5; wx=(X-6)*.94+(Z+26)*.17; wz=-(X-6)*.17+(Z+26)*.94; Y=4.4+.5*np.sin(X*.16+Z*.09)+.35*np.sin(Z*.21-X*.05); bot=np.clip(1.2-np.abs(np.abs(wz)-(13+np.clip(-wx-30,0,60)*.22))/3.2,0,1)*(wx<38)*np.clip(1.25-np.clip(-wx-30,0,99)/55,0,1); bot=np.maximum(bot,np.clip(1-np.abs(wz)/11,0,1)*(wx<-36)*np.clip(1.1-(-wx-36)/40,0,1)*.8); Y=Y+bot*.5; C=hx('#2f8296')*(1-bot[...,None])+hx('#f2fafa')*bot[...,None]; g=np.clip(1-(24-Z)/16,0,1)[...,None]; C=C*(1-g*.45)+hx('#9fd4cc')*g*.45; s.grid('nuocf',np.stack([X,Y,Z],2),C,np.stack([X,Z],2),smooth=True,ao=.5)
        with s.at(6,1.0,-26,10): _pha(s)
        # bo ben be tong doc xuong nuoc
        s.loft('da',[(-72,24),(-72,40),(-52,63),(52,63),(72,40),(72,24)],[(0,3),(0,8.4),(-.6,9)],'#b8b2a4',0,0,0,cap=True,sub=20); s.quad('nhua',(-15,9.1,61),(15,9.1,61),(15,9.1,24),(-15,9.1,24),'#6a6e70',30); s.quad('nhua',(-15,9.1,24),(15,9.1,24),(15,3.6,8),(-15,3.6,8),'#7c8082',30); [s.quad('nhua',(-1,9.2,z+5),(1,9.2,z+5),(1,9.2,z),(-1,9.2,z),'#f2f0e6',99) for z in(28,39,50)]; [s.box('datho',sg*16,3.6,16,2,5.6,16,'#a59f90',sub=14) for sg in(-1,1)]
        # barie
        s.box('son',-20,9,33,4,9,4,'#e8e4da'); s.box('son',-20,18,33,4.6,1.2,4.6,'#c8202a'); [s.bar('son',(-18+i*5,15.4,33),(-18+(i+1)*5,15.4,33),1.5,'#c8202a' if i%2==0 else '#f6f4ee') for i in range(8)]; s.box('son',21.4,9,33,1.8,6.6,1.8,'#8a9094'); s.lathe('den',[(1.5,0),(1.6,1.4),(0,2.4)],-20,19.2,33,8,'#ff4a34',ao=0.)
        # bien + dong ho
        for x in(-62,-26): s.tube('kim',[(x,9,42),(x,36,42)],.95,'#7a8286',7)
        s.box('go',-44,27,42,48,11,1.6,GO); s.pic('lo',-44,28,42.95,46,9,ao=.2); s.pic('lo',-44,28,41.05,46,9,r=180,ao=.2)
        s.lathe('son',[(2.6,0),(2.6,1.4),(1.2,2.4),(1.0,24)],52,9,38,10,'#1f3a42'); 
        with s.at(52,39,38,-14): s.lathe_x('vang',0,0,0,7.2,3.4,V,22); s.pic('dh',0,-6,1.8,12,12,m='atm',ao=0.); s.pic('dh',0,-6,-1.8,12,12,m='atm',r=180,ao=0.)
        nguoi(s,28,46,'#d8562a','#2f3540',170,9,h=1.25,tay=1,xach='#8a4a2a'); nguoi(s,38,50,'#3f7fae','#e8e2d2',160,9,h=1.2,tay=1,non=True); s.lamp(64,34,26,9); s.pot(-60,30,1.2,9,'#a5512f','bonsai','#4d7d38',4)
def tram_dung_nghi_cao_toc(s):
    """Tram dung nghi cao toc: nha dich vu mai cong, tru xang, bai do co vach, xe khach, xe con, bien P"""
    s.cell('ten',60,9,bien('TRẠM DỪNG NGHỈ','#14663a','#ffffff','#e8f4ea',False,.66),7); s.cell('P',10,10,lambda d,W,H:[d.rounded_rectangle((0,0,W,H),int(W*.12),fill='#1f5fae'),d.rounded_rectangle((W*.06,H*.06,W*.94,H*.94),int(W*.08),outline='#ffffff',width=int(W*.04)),d.text((W/2,H*.52),'P',font=font(int(H*.72),True),fill='#ffffff',anchor='mm')],10); s.cell('kinh',14,12,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#e6ebea')]+[d.rectangle((W*(.05+.32*i),H*.06,W*(.31+.32*i),H*.94),fill=('#3a6470','#46707c','#345c68')[i]) for i in range(3)]+[d.rectangle((W*(.07+.32*i),H*(.52+.14*j),W*(.29+.32*i),H*(.60+.14*j)),fill=('#e8a040','#d8503a','#5aa860','#e8d060')[(i*3+j)%4]) for i in(0,2) for j in range(3)]+[d.polygon([(W*(.07+.32*i),H*.42),(W*(.17+.32*i),H*.08),(W*(.22+.32*i),H*.08),(W*(.12+.32*i),H*.42)],fill='#8fb4bc') for i in range(3)],8)
    s.cell('cafe',20,5,bien('CÀ PHÊ · PHỞ','#7c3a1a','#ffe9c0',None,False,.7),8); s.cell('xang',24,5,bien('XĂNG DẦU','#c8202a','#ffffff',None,False,.72),8)
    with goc_ban(s,45,20):
        P=s.rect(152,134,24); s.loft('go',P,[(0,0),(0,2.6),(-1.2,3.4)],GO,0,0,0,sub=22); s.loft('vang',P,[(-1.2,3.4),(-.6,4.0),(-1.6,4.6)],V,0,0,0,sub=99); s.loft('nhua',P,[(-1.8,4.6),(-1.8,5)],'#5c6164',0,0,0,cap=True,sub=22)
        s.loft('lat',[(-70,-44),(-52,-64),(52,-64),(70,-44),(70,-22),(-70,-22)],[(0,5),(0,6.4)],'#cfc6b2',0,0,0,cap=True,sub=22)
        [s.quad('nhua',(x-.5,5.12,62),(x+.5,5.12,62),(x+.5,5.12,36),(x-.5,5.12,36),'#f4f2ea',99) for x in(-44,-30,-16,-2,12)]; s.quad('nhua',(-44,5.12,36.5),(12,5.12,36.5),(12,5.12,35.5),(-44,5.12,35.5),'#f4f2ea',99); [s.quad('nhua',(x,5.12,17.5),(x+7,5.12,17.5),(x+7,5.12,16.3),(x,5.12,16.3),'#f0c040',99) for x in range(-68,66,13)]
        # nha dich vu
        with s.at(-12,6.4,-42):
            s.box('vua',0,0,-2,84,17,26,'#efe9da',sub=20); [s.pic('kinh',-33.6+i*13.4,1,11.15,12.6,12.4,ao=.3) for i in range(6)]; s.box('go',0,14.2,12.2,84,1.,3.4,'#8a5a34'); 
            u=np.linspace(-1,1,13); f=lambda e:np.stack([np.stack([u*47,17.6+7.5*(1-u*u)+e,u*0+z],1) for z in(19,2,-18)],1); s.grid('son',f(1.2),'#2f8a57',None,smooth=True); s.grid('go',f(0),'#d9b98a',None,smooth=True,flip=True); [s.grid('son',np.stack([f(1.2)[:,k],f(0)[:,k]],1),'#f4f2ea',None,flip=k==0) for k in(0,2)]
            for z in(18.6,): s.poly_z('vua',[(47*q,17.6+7.5*(1-q*q)) for q in u]+[(42,16.8),(-42,16.8)],9.8,'#efe9da')
            for x in(-41,-21,21,41): s.tube('kim',[(x,0,17),(x,18+7.0*(1-(x/47)**2),17)],.8,'#d8dcdc',7)
            s.box('son',0,24.5,16.4,64,10.4,1.6,'#14663a'); s.pic('ten',0,25.2,17.25,60,9,ao=.1); s.pic('cafe',-27,14.4,13.95,20,4.6,ao=.2)
            for x in(-30,-12,24): s.lathe('go',[(3.4,5.2),(3.4,5.8),(0,5.9)],x,0,22,12,'#a8703a'); s.lathe('kim',[(1.6,0),(.4,.6),(.4,5.2)],x,0,22,8,'#8a9094'); s.lathe('nhua',[(6.4,13),(0,16.4)],x,0,22,10,('#c8302a','#e8a030','#c8302a')[int(x)%3]); s.lathe('nhua',[(0,16.2),(6.4,12.9)],x,0,22,10,'#8a2a20'); s.tube('kim',[(x,5.8,22),(x,15,22)],.3,'#d8dcdc',5); [s.box('go',x+a,0,22+b,1.8,3.2,1.8,'#7a4a2a') for a,b in((5,0),(-5,0))]
        # cay xang
        with s.at(50,5,-10,0):
            s.box('son',0,27,0,38,4.6,28,'#f4f2ea',sub=20,bot=True); s.box('son',0,28,0,38.4,2.2,28.4,'#c8202a'); s.pic('xang',0,27.1,14.35,24,4.4,ao=.1); [s.box('kim',x,0,0,2.2,27,2.2,'#dfe3e3') for x in(-12,12)]; s.box('vua',0,0,0,32,1.2,7,'#d8d2c2')
            for x in(-6,5): s.box('son',x,1.2,0,5,11,4,'#c8202a'); s.box('bong',x,8.2,2.05,3.8,2.8,.2,'#1f2a30'); s.box('son',x,12.2,0,5.4,1.2,4.4,'#f4f2ea'); s.tube('nhua',[(x+2.6,9,0),(x+4.6,5,1),(x+3.6,3.4,1),(x+2.7,6,1)],.35,'#1f2226',5)
            with s.at(0,0,12.5,0,1.4): oto(s,0,0,180,'#e8b02a','con')
        for x,r_,c_ in((-37,90,'#c8302a'),(-9,90,'#2f6f9a'),(5,-90,'#e8e8e4')):
            with s.at(x,5,49,0,1.5): oto(s,0,0,r_,c_,'con')
        with s.at(-32,5,8,0,1.6): oto(s,0,0,0,'#2f8a57','xe'); [s.box('son',0,3.9+e,sg*2.63,16.6,.5,.06,'#f0c040') for sg in(-1,1) for e in(1.6,)]
        with s.at(42,5,46,-20,1.2): s.box('son',-3.4,1.4,0,17,8.6,6.6,'#e8e4da',sub=20); s.box('son',8.2,1.2,0,5,6.6,6.2,'#1f6f8a'); s.box('bong',10.75,4.4,0,.12,2.6,5.6,'#22343e'); [s.tube('tron',[(x,1.3,sg*3.3),(x,1.3,sg*2.3)],1.4,'#22252a',9) for x in(-9,-4,8) for sg in(-1,1)]
        s.tube('kim',[(-56,5,30),(-56,37,30)],.9,'#c8cfd2',7); [s.pic('P',-56,28,30+e,13,13,r=r) for e,r in((1.0,0),(-1.0,180))]; s.box('son',-56,28,30,13,13,1.8,'#1f5fae')
        [s.tree(x,z,h,r,'#5f9a3f','la',i,5) for i,(x,z,h,r) in enumerate(((-60,-8,30,10),(58,-46,34,11),(62,22,26,8)))]; s.hedge(-46,28.5,-18,28.5,3,3,'#4f8a3a',5); nguoi(s,20,26,'#d8562a','#2f3540',30,5,xach='#3a5a8a'); nguoi(s,28,24,'#e8e2d2','#3a4a6a',-40,5); nguoi(s,-52,46,'#3f8a5a','#2f3540',60,5)
def ben_pha_cho_gio(s):
    """Ben pha cho gio: cau tau chu L om o cho, nha ve mai ngoi, co gio, phao cuu sinh, den bien nho. Truc trung voi o goc (khong xoay)"""
    s.cell('ben',44,9,bien('BẾN PHÀ CHỜ GIÓ','#0e5f74','#fff0c8','#e8c25a',False,.60),8); s.cell('ve',10,6,bien('BÁN VÉ','#a8301f','#ffe9c0',None,False,.6),9)
    G='#a87a4c'; h=9.
    def san(x0,x1,z0,z1,doc):
        n=int(round(((x1-x0) if doc else (z1-z0))/5.6)); q=np.random.default_rng(3)
        for i in range(n):
            c=hx(G)*q.uniform(.86,1.10)
            if doc: a=x0+(x1-x0)*(i+.5)/n; s.box('go',a,h-1.4,(z0+z1)/2,(x1-x0)/n-.5,1.6,z1-z0,c,sub=30)
            else: a=z0+(z1-z0)*(i+.5)/n; s.box('go',(x0+x1)/2,h-1.4,a,x1-x0,1.6,(z1-z0)/n-.5,c,sub=30)
    s.loft('datho',[(16,-16),(16,-132),(118,-132),(132,-118),(132,-16)],[(0,0),(0,h-.6),(-1,h)],'#b3aa98',0,0,0,cap=True,capm='lat',capc='#cfc5b0',sub=20); s.loft('vang',[(16,-16),(16,-132),(118,-132),(132,-118),(132,-16)],[(.3,h-3),(.6,h-2.4),(.3,h-1.8)],V,0,0,0,sub=99)
    san(18,62,-16,76,False); san(-76,16,-62,-18,True)
    for x,z in((20,-2),(20,34),(20,74),(60,34),(60,74),(-2,-20),(-38,-20),(-74,-20),(-38,-60),(-74,-60)):
        s.lathe('go',[(2.0,0),(1.9,h+9),(1.5,h+10)],x,0,z,9,'#7a4e2e'); s.lathe('vua',[(2.1,h+5.6),(2.1,h+8)],x,0,z,9,'#f2efe6')
    day=lambda a,b:s.tube('nhua',[(a[0]+(b[0]-a[0])*u,h+7-3.4*4*u*(1-u),a[1]+(b[1]-a[1])*u) for u in np.linspace(0,1,8)],.5,'#d8c08a',5,cap=False)
    [day(a,b) for a,b in(((60,34),(60,74)),((60,-2),(60,34)),((-38,-60),(-74,-60)),((-2,-60),(-38,-60)),((20,74),(60,74)),((-74,-20),(-74,-60)))]
    for x,z in((20,34),(-38,-20)): s.tube('nhua',[(x+3.4*math.cos(q)*(1 if z<0 else .25)-(0 if z<0 else 2.4),h+3.6+3.4*math.sin(q),z+3.4*math.cos(q)*(0 if z<0 else 1)+(2.4 if z<0 else 0)) for q in np.linspace(0,2*pi,13)],1.05,'#e8562a',6,cap=False)
    # nha ve quay ve o cho
    with s.at(80,h,-80,-45):
        s.box('vua',0,0,-4,56,20,30,'#e8dcc0',sub=16); s.box('datho',0,0,-4,57,3,31,'#a59a86',sub=14); [s.box('go',x,3,11.1,8,14,.6,'#2f6f7a') for x in(-20,20)]; [s.box('bong',x,9,11.5,6.4,6.6,.2,'#2a4650') for x in(-20,20)]; s.box('nhua',0,7,11.1,15,8.6,.4,'#22343a'); s.box('go',0,6.2,12.6,18,1.,3.4,GO); s.pic('ve',0,16.2,11.4,12,4.4,ao=.1); nguoi(s,0,9.0,'#e8e2d2','#2f3540',0,-.6,h=1.1) if 0 else None
        for x in(-29,-10,10,29): s.lathe('go',[(1.3,0),(1.1,20)],x,0,22,8,'#7a4526')
        with s.at(0,0,2,90): maihoi(s,48,68,20,17,'#b0482a',cong=1.35,hoi='#d8c8a4',vuon=2.2,bor=.9)
        s.box('go',0,20.6,25.4,48,10.4,1.4,GOD); s.pic('ben',0,21.4,26.2,45,9,ao=.1)
        for x in(-17,17): s.box('go',x,4,18,12,1.2,4,'#8a5a34'); [s.box('go',x+a,0,18,1.2,4,3.4,'#6a4226') for a in(-4.6,4.6)]
        nguoi(s,-17,18.4,'#c8502a','#2f3540',0,-1.4,non=True,h=1.15); nguoi(s,24,28,'#3f7fae','#e8e2d2',-10,0,h=1.2,xach='#8a4a2a')
    # cot co gio
    s.lathe('son',[(2.6,0),(2.6,1.2),(1.1,2),(.7,58)],-62,h,-46,9,'#f2efe6'); s.lathe('vang',[(0,0),(1.6,1.4),(0,3)],-62,h+58,-46,8,V)
    u=np.linspace(0,1,6)
    for i in range(5): a,b=i/5,(i+1)/5; f=lambda q:(-62+q*26,h+54-q*q*9,-46+2.4*math.sin(q*4)); s.tube('nhua',[f(a),f((a+b)/2),f(b)],[4.4-2.6*a,4.4-2.6*(a+b)/2,4.4-2.6*b],'#e8562a' if i%2==0 else '#f8f4ea',10,cap=i==4)
    # den hieu, thung hang, chau cay
    s.lathe('son',[(4.6,0),(3.4,22)],40,h,58,14,'#f2efe6'); s.lathe('son',[(4.05,8),(3.62,15.4)],40,h,58,14,'#c8202a'); s.lathe('son',[(5,22),(5,23.4)],40,h,58,14,'#1f3a42'); s.lathe('den',[(2.8,23.4),(2.8,28)],40,h,58,12,'#ffdf8a',ao=0.); s.lathe('son',[(4,28),(0,32)],40,h,58,14,'#c8202a')
    s.box('go',50,h,10,10,8,9,'#9a6a3c'); s.box('go',49,h+8,11,7.4,6,7,'#b07c48',b=0); s.lathe('tranh',[(3.6,0),(4.4,3),(3.8,7),(0,7.4)],-20,h,-52,12,'#c9a05a'); s.lathe('tranh',[(3,0),(3.8,2.6),(3.2,5.6),(0,6)],-12,h,-54,12,'#b98a4a'); s.pot(122,-28,1.6,h,'#2f5f8a','bonsai','#4d7d38',2); s.pot(28,-122,1.6,h,'#2f5f8a','bonsai','#4d7d38',3); s.lamp(-8,-56,26,h)
if __name__=='__main__':
    a=sys.argv[1:]; out='/tmp/qc'
    if '--out' in a: i=a.index('--out'); out=a[i+1]; del a[i:i+2]
    T={k:v for k,v in globals().items() if callable(v) and getattr(v,'__module__','')=='__main__' and (k[:3] in('khi','co_','thu') or k in('go_khoi_hanh','ben_pha_cho_gio','tram_dung_nghi_cao_toc','lo_chuyen_pha'))}
    for n in a or T:
        def g(s,n=n):
            s.loi=99.
            with s.at(0,0,0,0,1.26 if n[:3]=='khi' else 1.): T[n](s)
        build(n,g,f'{out}/{n}.glb')
