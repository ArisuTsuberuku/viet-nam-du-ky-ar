"""Từng nhân vật tượng theo ảnh thật."""
from paths import HI, OUT, REPO, WORK
from vnkit import *
import os
HL=[None]
P1=str(WORK/'prop0.npz')
def uncle_head(h,scale=.55,dz=0.,dy=0.,turn=0.,nod=0.,zc=.405,rc=.205):
    """đầu + cổ áo lấy từ tượng bán thân 'TUONG+BAC+HO' (vanchonxxx13, CC BY 4.0), đặt đúng trục cổ"""
    d=np.load(P1); V=d['V'].astype(float);F=d['F']; hh=V[:,2].max()-V[:,2].min(); c=(V.min(0)+V.max(0))/2; V=(V-[c[0],c[1],V[:,2].min()])/hh
    neck=V[(np.abs(V[:,2]-.58)<.02)]; ny=(neck[:,1].min()+neck[:,1].max())/2
    r=np.hypot(V[:,0]/1.0,(V[:,1]-ny)/.9); m=(V[:,2]>zc)&((V[:,2]>.60)|(r<rc)); F=F[m[F].all(1)]; V,F,_=compact(V,F)
    R=rot([0,0,1],turn)@rot([1,0,0],nod); V=(V-[0,ny,.52])*scale; V=V@R.T
    p=h.bone_pt('neck01',.35); return shell(V+p+A(0,dy,dz),F,.012)
def finish_cloth(vt,sm=2,th=.012):
    V,T=vt; return shell(bsmooth(smoothv(V,T,sm,.45),T,10),T,th)
def rest_patch(cl,vt,fn,off=.004,th=.012):
    """miếng nổi chọn theo toạ độ gốc của vải (đi theo nếp vải)"""
    V,T=vt; c=cl.V[T].mean(1); n=vnormals(cl.V,T)[T].mean(1); m=fn(c,n); f=T[m]
    if not len(f): return np.zeros((0,3)),np.zeros((0,3),int)
    N=vnormals(V,T); v,f2,u=compact(V,f); 
    v=bsmooth(v,f2,14); return shell(v+N[u]*off,f2,off+th)
class rect:
    """miếng chữ nhật theo toạ độ may gốc (x0..x1, z0..z1) ở thân trước/sau"""
    def __init__(s,x0,x1,z0,z1,front=True): s.b=(x0,x1,z0,z1);s.front=front
    def __call__(s,c,n): x0,x1,z0,z1=s.b; return (c[:,0]>x0)&(c[:,0]<x1)&(c[:,2]>z0)&(c[:,2]<z1)&((c[:,1]<-.02) if s.front else (c[:,1]>.02))&(np.abs(n[:,1])>.35)
def grid_patch(cl,vt,r,off,th):
    """tấm nổi viền thẳng, bo góc, chạy theo nếp vải: nội suy từ toạ độ may sang vị trí sau mô phỏng"""
    from scipy.interpolate import LinearNDInterpolator
    V,T=vt; x0,x1,z0,z1=r.b; n0=vnormals(cl.V,T); m=((cl.V[:,1]<-.0) if r.front else (cl.V[:,1]>0))&(np.abs(n0[:,1])>.12)&(cl.V[:,0]>x0-.05)&(cl.V[:,0]<x1+.05)&(cl.V[:,2]>z0-.05)&(cl.V[:,2]<z1+.05)
    if m.sum()<8: return np.zeros((0,3)),np.zeros((0,3),int)
    N=vnormals(*[smoothv(V,T,6),T]); ip=LinearNDInterpolator(cl.V[m][:,[0,2]],np.c_[V[m],N[m]]); nx=max(5,int((x1-x0)/.005)); nz=max(5,int((z1-z0)/.005)); X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz)); q=ip(np.c_[X.ravel(),Z.ravel()]); ok=np.isfinite(q[:,0])
    F=np.array([(a*nx+b,a*nx+b+1,(a+1)*nx+b+1,(a+1)*nx+b) for a in range(nz-1) for b in range(nx-1)]); P=q[:,:3].copy(); P[~ok]=0; Q=q[:,3:].copy(); Q[~ok]=0; F=tri(F); F=F[ok[F].all(1)]
    v,f2,u=compact(P,F); 
    if len(f2)<4: return np.zeros((0,3)),np.zeros((0,3),int)
    v=bsmooth(smoothv(v,f2,3,.4),f2,2); g=vnormals(v,f2); s=np.sign((g*Q[u]).sum(1).mean()) or 1; f2=f2 if s>0 else f2[:,::-1]; return shell(v+Q[u]*off,f2,off+th)
_rest_patch=rest_patch
def rest_patch(cl,vt,fn,off=.004,th=.012): return grid_patch(cl,vt,fn,off,th) if isinstance(fn,rect) else _rest_patch(cl,vt,fn,off,th)
def push_out(outer,inner,gap=.007,zmin=-9):
    """lớp áo ngoài không bị lớp trong đâm thủng"""
    V,T=outer; I,J=inner; N=vnormals(smoothv(I,J,2),J); t=cKDTree(I); V=V.copy()
    for _ in range(3):
        d,i=t.query(V,k=4); w=1/(d+1e-3); w/=w.sum(1,keepdims=True); p=(I[i]*w[...,None]).sum(1); n=nrm_rows((N[i]*w[...,None]).sum(1)); s=((V-p)*n).sum(1); near=(d[:,0]<.05); a=np.where(near&(s<gap),gap-s,0); V+=n*np.minimum(a,.03)[:,None]
    return smoothv(V,T,2,.4),T
nrm_rows=lambda v:v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
def dedupe_pockets(M,flap=True):
    c=M['sh'][2]-.135; h=M['crotch']+.10; R=[]
    for s in(-1,1):
        a,b=sorted((s*.045,s*.125)); R+=[(a,b,c-.075,c+.03,.004),(a-.004,b+.004,c+.012,c+.04,.007)]
        a,b=sorted((s*.055,s*.15)); R+=[(a,b,h-.10,h+.03,.004),(a-.004,b+.004,h+.008,h+.038,.007)]
    return R
def uncle(pose,open_=False,ideal=.75,head=None,down=.07):
    h=Human(mix={'old':.55,'young':.45},ideal=ideal); M=marks(h); tr=g_trousers(h,hem=.045,ease1=.040)
    cl=[tr]
    if open_:
        sh=g_jacket(h,down=.07,ease=.017,sleeve=0); ja=g_jacket(h,down=.12,ease=.036,sleeve=.012,open_=.05,flare=.045); cl+=[sh,ja]
    else: ja=g_jacket(h,down=down,ease=.028,sleeve=.012); cl+=[ja]
    out=simulate(h,pose,cl,shrink=-.05); X=h.pose(pose)
    for k in range(1,len(out)): out[k]=push_out(out[k],out[k-1],.009)
    parts=[part_body(h,X,lambda c,w:(bw(h,w,'head','neck','jaw','eye','tongue','orbic','oculi','temporal','levator','oris','risor','special')>.5)|(c[:,2]<.06)),shoes(h)]
    parts+=[finish_cloth(o) for o in out]; J=out[-1]
    for a,b,z0,z1,off in dedupe_pockets(M): 
        if open_ and b*a>0 and min(abs(a),abs(b))<.06: a,b=(a if a>0 else a),(b)
        parts.append(rest_patch(ja,J,rect(a,b,z0,z1),off))
    if open_:
        parts.append(rest_patch(ja,J,lambda c,n:(c[:,1]<-.02)&(np.abs(c[:,0])<.078)&(c[:,2]<M['neck']),.004))
        parts.append(rest_patch(sh,out[1],rect(-.012,.012,.7,M['neck']-.02),.005))
    else:
        parts.append(rest_patch(ja,J,rect(-.016,.016,.5,M['neck']-.03),.006))
    # cổ tay áo
    parts.append(rest_patch(ja,J,lambda c,n:(np.abs(c[:,0])>.385)&(np.abs(c[:,0])<.47),.004))
    parts.append(uncle_head(h,**(head or {})))
    return h,X,parts

HEAD=dict(scale=.52,dy=-.045,dz=-.018)
STAND={'uleg.R':(-.05,-.05,-1),'lleg.R':(-.01,.03,-1),'uleg.L':(.04,.0,-1),'lleg.L':(.01,.05,-1),'toe.R':-9,'toe.L':10}
def fig(f):
    """gộp 1 nhân vật thành khối kín (mét, chân ở z=0)"""
    return f
def nghe_an():
    P={'uarm.R':(-.26,.16,-1),'larm.R':(-.05,-.10,-1),'hand.R':((0.05,-.1,-1),(1,.2,0)),'grip.R':.35,
       'uarm.L':(.36,.22,-1),'larm.L':(-.16,-.80,-.02),'hand.L':((-.5,-1,-.15),(-.8,.3,-.6)),'grip.L':.75,**STAND}
    return uncle(P,open_=True,head=HEAD)[2]
def hoa_binh():
    """theo ảnh thật: tay phải buông xuôi hơi ra trước, ngón trỏ chỉ xuống lòng sông, đầu cúi nhìn theo, chân trái bước nhẹ"""
    P={'uarm.R':(-.24,-.04,-1),'larm.R':(-.05,-.30,-1),'hand.R':((.02,-.34,-1),(.95,-.25,.05)),'grip.R':[.35,.03,.42,.55,.62],
       'uarm.L':(.26,.12,-1),'larm.L':(.03,-.14,-1),'hand.L':((0,-.10,-1),(-1,.1,0)),'grip.L':.35,**STAND,'uleg.R':(-.005,-.02,-1),'uleg.L':(.012,-.15,-1),'lleg.L':(.0,.03,-1)}
    return uncle(P,open_=False,head=dict(HEAD,nod=15,turn=-8),down=.075)[2]
def lc_uncle():
    P={'uarm.R':(-.62,.02,-1),'larm.R':(-.42,-.30,-1),'hand.R':((-.55,-.35,-.75),(.2,.2,-1)),'grip.R':.25,
       'uarm.L':(.42,.02,-1),'larm.L':(-.72,-.62,.62),'hand.L':((-1,-.35,.05),(.1,.45,-.9)),'grip.L':.30,**STAND}
    return uncle(P,open_=False,head=dict(HEAD,turn=-6),down=.10)[2]

# ---------- nhân vật chung ----------
def person(pose,gender='male',age='young',muscle='averagemuscle',weight='averageweight',mix=None,ideal=.8,garb=None,extras=None,shoe='shoe',boot=None,sim={},eyes=True,scale=1.,drop=None,layered=False):
    """garb(h,M)->(danh sách Cloth, hàm vẽ thêm(h,M,X,cloths,out)->parts)"""
    h=Human(gender,age,muscle,weight,ideal,mix); M=marks(h); cl,post=garb(h,M); out=simulate(h,pose,cl,**sim) if cl else []; X=h.pose(pose)
    if len(out)>1 and layered: out[1]=push_out(out[1],out[0],.007)
    HL[0]=(h,scale)
    for c,o in zip(cl,out): TORSO[id(o[0])]=arms(h,c.W)<.35
    parts=[part_body(h,X,(lambda c,w:c[:,2]<.055) if shoe else drop)]
    if eyes: parts.append(part_eyes(h,X))
    if shoe: parts.append(shoes(h,boot=boot))
    parts+=[finish_cloth(o) for o in out]; parts+=post(h,M,X,cl,out)
    return [(v*scale,f) for v,f in parts]
def belt(h,X,z=None,w=.022,r=1.0,k=.012,buckle=True,over=None):
    """thắt lưng ôm theo vải (over=(V,T) đã mô phỏng) tại cao độ z"""
    z=marks(h)['waist']+.0 if z is None else z; i=h.b('spine04'); P=np.concatenate([o[0][TORSO[id(o[0])]] if id(o[0]) in TORSO else o[0] for o in (over if isinstance(over,list) else [over])]); q=P[np.abs(P[:,2]-(z+h.P[i][2]-h.head[i][2]))<w*.8]; q=q[np.abs(q[:,0]-h.P[i][0])<.24]; c=np.r_[q[:,:2].mean(0),z+h.P[i][2]-h.head[i][2]]
    an=np.linspace(0,2*np.pi,48,endpoint=False); D=np.stack([np.cos(an),np.sin(an)],1); s=((q[:,:2]-c[:2])@D.T).max(0); r2=np.array([np.min(np.where(D@d>.2,s/np.maximum(D@d,1e-3),9)) for d in D])-.004
    V=[];F=[];n=len(an)
    for zz,rr in((-w,-.035),(-w*.9,k),(w*.9,k),(w,-.035)): V.append(np.c_[c[:2]+D*(r2+rr)[:,None],np.full(n,c[2]+zz)])
    for a in range(4):
        b=(a+1)%4
        for j in range(n): j2=(j+1)%n; F+=[(a*n+j,a*n+j2,b*n+j2),(a*n+j,b*n+j2,b*n+j)]
    ps=[(np.concatenate(V),np.array(F))]
    if buckle: y=c[1]-r2[np.argmin(np.abs((an-1.5*np.pi)))]-k; ps.append(box(A(c[0],y,c[2]),A(.055,.02,w*2.3)))
    return cat(*ps)
def bracer(h,sd,r=.043,a=.15,b=.95):
    p=[h.bone_pt('lowerarm01'+sd,0)*(1-t)+h.bone_pt('wrist'+sd,0)*t for t in(a,.5,b)]; return tube(p,[r*1.12,r*1.02,r*.88],14)
def scarf(h,r=.082,th=.019,knot=True,tails=.13,dz=0.):
    c=h.bone_pt('neck01',.25)+A(0,.0,dz-.012); a=np.linspace(0,2*np.pi,30); G=h.G[h.b('spine01')]
    ps=[tube([c+G@A(r*1.0*np.cos(t),r*1.05*np.sin(t)-.005,.022*np.sin(t)-.0) for t in a],th,10,flat=.8,cap=False),tube([c+G@A(r*1.18*np.cos(t),r*1.22*np.sin(t)-.01,.03*np.sin(t)-.026) for t in a],th*.9,10,flat=.7,cap=False)]
    if knot:
        k=c+G@A(0,-r*1.32,-.045); ps.append(ellipsoid(k,A(.024,.018,.02)))
        for s in(-1,1): ps.append(tube([k,k+G@A(s*.03,-.008,-tails*.45),k+G@A(s*.045,-.004,-tails)],[.012,.020,.014],8,flat=.45,up=G@A(0,-1,0)))
    return cat(*ps)
def bandolier(h,over,side=1,r=.026):
    """ruột tượng gạo / quai đeo chéo ngực"""
    P=over[0][TORSO[id(over[0])]]; t=cKDTree(P); a=np.linspace(0,2*np.pi,44,endpoint=False); up=h.bone_pt('upperarm01.'+('L' if side>0 else 'R')); i=h.b('spine04'); dn=h.P[i]; pts=[]
    c=(up*.35+h.bone_pt('spine02',.3)*.25+dn*.4); ax1=nrm(A(up[0]*.55+dn[0]*.45,up[1],up[2]+.05)-A(dn[0]-side*.13,dn[1],dn[2]-.03)); ax2=A(0,-1,0)
    L=np.linalg.norm(A(up[0]*.55,0,up[2]+.05)-A(dn[0]-side*.13,0,dn[2]-.03))/2; c=(A(up[0]*.55+dn[0]*.45,up[1],up[2]+.05)+A(dn[0]-side*.13,dn[1],dn[2]-.03))/2
    for q in a:
        p=c+ax1*math.cos(q)*L+ax2*math.sin(q)*.30; _,j=t.query(p,k=6); s=P[j].mean(0); d=nrm(p-s); pts.append(s+d*r*.55)
    pts=np.array(pts); 
    for _ in range(6): pts=(np.roll(pts,1,0)+pts*2+np.roll(pts,-1,0))/4
    return tube(np.r_[pts,pts[:2]],r,10,cap=False)
def soldier(pose,hat='pith',age='young',roll=1,skirt=.10,cape=None,wind=None,extra=None,pouch=True,scale=1.,sleeve_cut=None,muscle='averagemuscle',collar=True):
    def garb(h,M):
        tr=g_trousers(h,hem=.10,ease1=.05,tuck=True); ja=g_jacket(h,down=skirt,ease=.026,sleeve=.013,flare=.05,sleeve_cut=sleeve_cut); ja.shrink=-.06
        # thắt eo: ghim vòng eo sát người
        cl=[tr,ja]
        if cape: cl.append(g_cape(h,cape))
        def post(h,M,X,cl,out):
            ps=[]; J=out[1]
            ps.append(belt(h,X,over=J,w=.02,k=.014)); ps.append(rest_patch(ja,J,rect(-.014,.014,.6,M['neck']-.03),.005))
            for s in(-1,1): a,b=sorted((s*.045,s*.125)); c=M['sh'][2]-.135; ps+=[rest_patch(ja,J,rect(a,b,c-.07,c+.03),.004),rest_patch(ja,J,rect(a,b,c+.005,c+.03),.008)]
            if collar: ps.append(scarf(h,r=.075,th=.014,knot=False))
            if pouch:
                i=h.b('spine04'); G=h.G[i]; o=h.P[i]
                for x in(-.10,.10): ps.append(box(o+G@A(x,-.135,-.015),A(.065,.04,.085),G))
                ps.append(ellipsoid(o+G@A(.17,.05,-.06),A(.05,.045,.075)))
            if roll: ps.append(bandolier(h,J,roll))
            if hat=='pith': ps.append(pith(h)); ps.append(hair(h,X,th=.006))
            elif hat=='taibeo': ps.append(soft_hat(h)); ps.append(hair(h,X,th=.006))
            elif hat=='bun': ps.append(hair(h,X,th=.012,bun=True))
            if extra: ps+=extra(h,M,X,out)
            return ps
        return cl,post
    return person(pose,age=age,garb=garb,layered=True,sim=dict(shrink=-.05,wind=wind),shoe='shoe',scale=scale,muscle=muscle)
def soft_hat(h):
    """mũ tai bèo: chỏm tròn thấp, vành mềm rủ lượn, hất nhẹ phía trước"""
    rx,ry,cy,z,zt,H=skull(h,.73); top=zt-z+.018; V=[];F=[];n=56
    prof=[(1.66,-.034),(1.40,-.012),(1.16,.006),(1.07,.014)]+[(1.07*math.cos(a)**.7,.014+(top-.014)*math.sin(a)) for a in np.linspace(.15,1.5,9)]
    for r,zz in prof:
        for k in range(n):
            a=2*math.pi*k/n; e=max(0,r-1.08)/.58; V.append(((rx+.004)*r*math.cos(a),cy+(ry+.004)*r*math.sin(a),z+zz+e*(.016*math.sin(3*a+.6)+.010*math.sin(5*a))+e*.030*max(0,-math.sin(a))**2))
    for j in range(len(prof)-1):
        for k in range(n): a=j*n+k;b=j*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    return on_head(h,shell(np.array(V),np.array(F),.012))

# ---------- Bạch Đằng: áo bào võ tướng ----------
def general(pose,sword_d=None,scroll=False,cape_wind=((.25,1,.1),260),skirt_z=.40,rock=None,mx=None,beardL=.085,ph=0.,split=None):
    def garb(h,M):
        tr=g_trousers(h,hem=.30,ease1=.055,tuck=True); ja=g_jacket(h,down=.0,ease=.024,sleeve=.016,sleeve_cut=.55,bottom=M['waist']-.06); sk=g_skirt(h,skirt_z,top=M['waist']+.0,flare=.10,pleats=11,depth=.013,ease=.034,legw=1.0,split=((split,),M['waist']-.12) if split else None,ph=ph); sk.shrink=-.02
        cp=g_cape(h,.36,half=120,flare=.12,gather=4)
        def post(h,M,X,cl,out):
            J=out[1]; ps=[belt(h,X,z=M['waist']+.005,over=[J,out[2]],w=.030,k=.020,buckle=False)]
            i=h.b('spine04'); G=h.G[i]; o=h.P[i]; ps.append(ellipsoid(o+G@A(0,-.155,.005),A(.036,.022,.036)))
            # bố tử vuông trước ngực có gờ nổi
            c=M['sh'][2]-.085; ps+=[rest_patch(ja,J,rect(-.085,.085,c-.085,c+.075),.005),rest_patch(ja,J,rect(-.066,.066,c-.066,c+.056),.010)]
            S=out[1]; k=cKDTree(J[0]); mid=J[0][np.argmin(np.linalg.norm(ja.V-A(0,-.14,c-.005),axis=1))]
            for a in range(5): t=a*2*np.pi/5; ps.append(ellipsoid(mid+A(.034*math.sin(t),-.006,.034*math.cos(t)),A(.014,.010,.014)))
            ps.append(ellipsoid(mid+A(0,-.008,0),A(.018,.014,.018)))
            ps+=[bracer(h,'.L',.040),bracer(h,'.R',.040),scarf(h,r=.09,th=.021,tails=.12),turban(h),beard(h,beardL,w=.013,full=False),hair(h,X,th=.006)]
            # dải lưng buông
            ps.append(tube([o+G@A(.03,-.16,-.02),o+G@A(.05,-.19,-.16),o+G@A(.06,-.185,-.32)],[.018,.024,.020],8,flat=.35,up=A(0,-1,0)))
            if sword_d is not None: p,f,n=grip_center(h,'.L'); ps.append(sword(p,sword_d,L=.80))
            if scroll: p,f,n=grip_center(h,'.R'); d=nrm(A(.10,-.05,1)); ps.append(tube([p-d*.15,p+d*.17],.030,16)); ps+=[tube([p+d*a,p+d*(a+.02)],.037,16) for a in(-.16,.155)]
            return ps
        return [tr,ja,sk,cp],post
    return person(pose,garb=garb,boot=.36,mix=mx or {'young':.6,'old':.4},muscle='maxmuscle',ideal=1.,sim=dict(shrink=-.05,wind=cape_wind))
def bd_tran():
    return general({'uarm.R':(-.62,.10,-1),'larm.R':(.70,-.85,.42),'hand.R':((1,-.35,.10),(-.1,1,.0)),'grip.R':.75,
      'uarm.L':(.50,.02,-1),'larm.L':(.18,-.32,-1),'hand.L':((.0,-.75,-1),(-.3,.8,-.6)),'grip.L':.85,**STAND,'uleg.R':(-.12,-.03,-1),'uleg.L':(.12,-.02,-1)},sword_d=(.10,.18,-1),scroll=True)
def bd_ngo():
    return general({'uarm.R':(-1,-.42,.12),'larm.R':(-1,-.50,.10),'hand.R':((-1,-.45,.04),(0,-.1,-1)),'grip.R':[.5,.0,.75,.9,.95],
      'uarm.L':(.62,.22,-1),'larm.L':(-.42,-.70,-.40),'hand.L':((-.3,-1,-.35),(-.9,.1,-.4)),'grip.L':.85,'head':(-2,0,-38),'spine':(0,3,-8),
      'uleg.R':(-.40,-.72,-.62),'lleg.R':(-.10,.12,-1),'uleg.L':(.20,.12,-1),'lleg.L':(.08,.14,-1),'toe.R':-24,'toe.L':16},sword_d=(.45,.55,-.75),skirt_z=.46,ph=1.,split=20)
def bd_le():
    return general({'uarm.R':(-.85,.25,-1),'larm.R':(.75,-.25,-.75),'hand.R':((.6,-.5,-.6),(.5,.8,0)),'grip.R':.95,
      'uarm.L':(.55,-.05,-1),'larm.L':(.02,-.80,-.42),'hand.L':((-.1,-1,-.25),(-.8,0,-.6)),'grip.L':.85,'head':(0,0,-24),**STAND,'uleg.R':(-.12,-.02,-1),'uleg.L':(.16,-.10,-1)},sword_d=(.38,-.30,-1),ph=2.)

# ---------- Điện Biên ----------
def db_child():
    def garb(h,M):
        tr=g_trousers(h,hem=.12,ease1=.035); ja=g_jacket(h,down=.05,ease=.02,sleeve=.01)
        return [tr,ja],lambda h,M,X,cl,out:[hair(h,X),turban(h,z=.72,tail=False),flowers(h)]
    P={'uarm.R':(-.45,-.1,1),'larm.R':(-.15,-.1,1),'hand.R':((-.1,-.1,1),(0,-1,0)),'grip.R':.85,'uarm.L':(.75,-.1,1),'larm.L':(.35,-.1,1),'hand.L':((.3,-.1,1),(0,-1,0)),'uleg.R':(-.2,-.9,-.35),'lleg.R':(0,.1,-1),'uleg.L':(.25,-.9,-.35),'lleg.L':(0,.1,-1),'head':(-6,0,0)}
    return person(P,age='child',garb=garb,shoe=None,ideal=0)
def flowers(h,sd='.R',n=14,r=.105,seed=2,stem=.10):
    p,f,_=grip_center(h,sd); d=nrm(f*.2+A(0,0,1)); g=np.random.default_rng(seed); ps=[tube([p-d*.08,p+d*stem],[.012,.02],8)]
    for i in range(n):
        q=p+d*(stem+.03)+g.normal(size=3)*r*.42; t=nrm(g.normal(size=3)+d*1.5)
        for k in range(5): a=k*2*np.pi/5; R=frame(t); ps.append(ellipsoid(q+R@A(math.cos(a)*.034,math.sin(a)*.034,0),A(.027,.018,.010),R@rot([0,0,1],np.degrees(a)),10,6))
    return cat(*ps)
def db_a(): # người bế em bé
    return soldier({'uarm.R':(-.95,-.30,.10),'larm.R':(-.15,-.45,1),'hand.R':((-.1,-.3,1),(.7,-.5,.2)),'grip.R':.25,'uarm.L':(-.05,-1,.05),'larm.L':(-1,-.25,.25),'hand.L':((-1,-.1,.35),(-.2,.6,.6)),'grip.L':.3,
      'head':(-14,0,-38),'spine':(-3,-4,-6),'uleg.R':(-.38,-.10,-1),'lleg.R':(-.28,.10,-1),'uleg.L':(.30,.05,-1),'lleg.L':(.12,.22,-1),'toe.R':-22,'toe.L':18},hat='pith',roll=1)
def db_b(): # người giương cờ
    return soldier({'uarm.R':(-.18,-.80,-.55),'larm.R':(.90,-.42,.10),'hand.R':((.8,-.5,.25),(.35,.2,-.9)),'grip.R':.95,'uarm.L':(.62,-.42,.72),'larm.L':(-.05,-.42,1),'hand.L':((-.45,-.35,.85),(-.8,.3,-.35)),'grip.L':.95,
      'head':(-10,4,16),'spine':(4,-10,-10),'uleg.R':(-.30,-.40,-1),'lleg.R':(-.10,.14,-1),'uleg.L':(.52,.14,-1),'lleg.L':(.46,.20,-1),'toe.R':-14,'toe.L':28},hat='pith',roll=-1)
def db_c(): # người cầm súng (quay lưng lại cụm)
    def ex(h,M,X,out): p,f,n=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); return [rifle(p+A(0,0,-.0),q-p+A(0,0,.02))]
    return soldier({'uarm.R':(-.50,.20,-1),'larm.R':(.12,-1,-.02),'hand.R':((.1,-1,.05),(.9,0,-.3)),'grip.R':.8,'uarm.L':(.32,-.45,-.80),'larm.L':(-.42,-1,.12),'hand.L':((-.5,-1,.25),(-.5,.2,.8)),'grip.L':.7,
      'head':(0,0,10),'uleg.R':(-.32,.10,-1),'lleg.R':(-.22,.22,-1),'uleg.L':(.22,-.40,-1),'lleg.L':(.06,.02,-1),'toe.R':-20,'toe.L':8},hat='pith',roll=1,extra=ex)

# ---------- Đồng Xoài ----------
def dx_mid():
    def ex(h,M,X,out): p,f,n=grip_center(h,'.R'); return [rifle(p,A(-.35,-.25,-.9),up=A(-.8,-.2,.3))]
    return soldier({'uarm.R':(-.75,.05,-.85),'larm.R':(-.20,-.40,-1),'hand.R':((-.1,-.4,-1),(.8,.3,0)),'grip.R':.9,'uarm.L':(.70,.10,-.80),'larm.L':(.10,-.75,-.55),'hand.L':((0,-1,-.5),(-.6,0,-.8)),'grip.L':.7,'head':(-6,0,8),
      'uleg.R':(-.28,-.10,-1),'lleg.R':(-.12,.10,-1),'uleg.L':(.28,-.92,-.42),'lleg.L':(.05,.05,-1),'toe.R':-16,'toe.L':14},hat='taibeo',roll=0,cape=.55,wind=((-.7,.6,.35),420),extra=ex)
def dx_left():
    def ex(h,M,X,out): p,f,n=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); return [rifle(p,q-p)]
    return soldier({'uarm.R':(-.60,.30,-.70),'larm.R':(.45,-.85,.10),'hand.R':((.5,-.9,.1),(.5,.4,-.6)),'grip.R':.8,'uarm.L':(.55,-.70,-.25),'larm.L':(.25,-.80,.40),'hand.L':((.2,-.9,.5),(-.5,.3,.8)),'grip.L':.7,'head':(-10,0,20),'spine':(16,8,12),
      'uleg.R':(-.72,.40,-.75),'lleg.R':(-.75,.45,-.62),'uleg.L':(.30,-.95,-.40),'lleg.L':(-.10,.15,-1),'toe.R':-20,'toe.L':5},hat='taibeo',roll=1,cape=.60,wind=((-.9,.4,.25),380),extra=ex)
def dx_right():
    def ex(h,M,X,out): p,f,n=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); return [rifle(p,q-p)]
    return soldier({'uarm.R':(-.55,-.40,-.55),'larm.R':(-.10,-.55,.80),'hand.R':((0,-.7,.7),(.8,0,.2)),'grip.R':.85,'uarm.L':(.40,-.85,.05),'larm.L':(-.55,-.60,.70),'hand.L':((-.5,-.6,.7),(-.4,.4,.7)),'grip.L':.75,'head':(-8,0,-14),'spine':(6,-3,-8),
      'uleg.R':(-.28,-.96,-.25),'lleg.R':(-.02,.12,-1),'uleg.L':(.22,.12,-1),'lleg.L':(.12,.95,-.30),'foot.L':(75,0,0),'toe.R':-8},hat='taibeo',roll=-1,extra=ex)

# ---------- Hải đội Hoàng Sa ----------
def hs_mid():
    def garb(h,M):
        tr=g_trousers(h,hem=.12,ease1=.045); ja=g_jacket(h,down=.0,ease=.022,sleeve=.014,bottom=M['waist']-.05); sk=g_skirt(h,.46,top=M['waist'],flare=.07,pleats=8,depth=.010,legw=1.)
        def post(h,M,X,cl,out):
            J=out[1]; c=M['sh'][2]-.09
            return [belt(h,X,over=[J,out[2]],w=.030,k=.018,buckle=False),rest_patch(ja,J,rect(-.07,.07,c-.09,c+.06),.007),rest_patch(ja,J,rect(-.048,.048,c-.066,c+.036),.013),scarf(h,r=.085,th=.018,tails=.0+.08),turban(h),hair(h,X,th=.006),
              tube([h.P[h.b('spine04')]+A(-.05,-.165,-.0),h.P[h.b('spine04')]+A(-.07,-.19,-.14),h.P[h.b('spine04')]+A(-.075,-.18,-.27)],[.02,.024,.018],8,flat=.4,up=A(0,-1,0))]
        return [tr,ja,sk],post
    return person({'uarm.R':(-.35,-1,.25),'larm.R':(.05,-.75,1),'hand.R':((.05,-1,.55),(0,-.5,-1)),'grip.R':[.4,.0,.7,.9,.9],'uarm.L':(.48,-.20,-1),'larm.L':(.10,-.75,-.60),'hand.L':((.1,-1,-.25),(0,.2,-1)),'grip.L':.30,'head':(-3,0,0),**STAND,'uleg.R':(-.12,-.22,-1),'uleg.L':(.10,.04,-1)},garb=garb,muscle='maxmuscle',ideal=1.)
def hs_left():
    def garb(h,M):
        tr=g_trousers(h,hem=.16,ease1=.045); ja=g_jacket(h,down=.10,ease=.026,sleeve=.014,flare=.04)
        def post(h,M,X,cl,out):
            J=out[1]; ps=[belt(h,X,over=J,w=.016,k=.010,buckle=False),hair(h,X,th=.009,back=.05,front=.70,side=.62,bun=True),rest_patch(ja,J,rect(-.012,.012,.6,M['neck']-.03),.005)]
            for z in np.linspace(.80,M['neck']-.09,5):
                j=np.argmin(np.linalg.norm(ja.V-A(0,-.14,z),axis=1)); q=J[0][j]; ps.append(tube([q+A(-.032,-.004,0),q+A(0,-.012,0),q+A(.032,-.004,0)],.0055,6))
            p,f,n=grip_center(h,'.R'); ps.append(tube([A(p[0],p[1],0.0),A(p[0],p[1],1.95)],.015,10)); ps.append(tube([A(p[0],p[1],1.92),A(p[0],p[1],1.97),A(p[0],p[1],2.18)],[.016,.030,.002],8,flat=.35))
            return ps
        return [tr,ja],post
    return person({'uarm.R':(-.50,-.15,-1),'larm.R':(-.10,-.85,.10),'hand.R':((.15,-1,.1),(1,.1,0)),'grip.R':.95,'uarm.L':(.28,.15,-1),'larm.L':(.0,-.15,-1),'hand.L':((0,-.1,-1),(-1,0,0)),'grip.L':.45,'head':(0,0,-4),**STAND},garb=garb,shoe=None,muscle='averagemuscle',ideal=1.)
def hs_right():
    def garb(h,M):
        tr=g_trousers(h,hem=.30,ease1=.05)
        def post(h,M,X,cl,out):
            ps=[belt(h,X,z=M['waist']-.02,over=out[0],w=.022,k=.014,buckle=False),hair(h,X,th=.009,front=.70,side=.62,bun=True)]; p,f,n=grip_center(h,'.L'); r=np.random.default_rng(4)
            # tấm lưới vắt qua cẳng tay trái: hai vạt rủ có nếp, viền chì, mắt lưới nổi
            e=h.bone_pt('lowerarm01.L',.35); u=np.linspace(0,1,40); vv=np.linspace(0,1,64); G=[]
            for v in vv:
                for t in u:
                    q=p*(1-t)+e*t; an=(v-.5)*np.pi*2.2; fold=.013*np.sin(t*22+3*v)*min(1,abs(v-.5)*4); ln=nrm(np.cross(e-p,[0,0,1])); L=.56 if v>.5 else .42
                    d=max(0,abs(v-.5)-.12)/.38; off=(.052*min(1,abs(v-.5)/.12))*np.sign(v-.5); G.append(q+ln*(off+fold)+A(0,0,.052*math.cos(min(1,abs(v-.5)/.12)*math.pi/2)-d*(L+.05*math.sin(t*9)))+(e-p)*(.10*d*math.sin(t*6)))
            G=np.array(G); n=len(u); FF=np.array([(a*n+b,a*n+b+1,(a+1)*n+b+1,(a+1)*n+b) for a in range(63) for b in range(39)]); ps.append(shell(G,tri(FF),.012))
            for a in range(1,63,5): ps.append(tube(G[a*n:(a+1)*n],.012,5))
            for b in range(0,40,4): ps.append(tube(G[b::n],.012,5))
            for a in(0,63): ps.append(tube(G[a*n:(a+1)*n],.014,7))
            return ps
        return [tr],post
    return person({'uarm.R':(-.30,.10,-1),'larm.R':(.35,-.70,-.50),'hand.R':((.7,-.7,-.2),(.4,.3,-.8)),'grip.R':.6,'uarm.L':(.42,.10,-1),'larm.L':(-.10,-1,-.12),'hand.L':((-.5,-1,0),(-.6,.1,-.8)),'grip.L':.8,'head':(0,0,6),**STAND},garb=garb,shoe=None,muscle='maxmuscle',ideal=1.)

# ---------- Lai Châu ----------
def lc_girl(): # em gái Thái/Hà Nhì đứng sát Bác: váy dài, khăn đầu, dải áo
    def garb(h,M):
        sk=g_skirt(h,.035,top=M['waist']+.02,flare=.06,pleats=12,depth=.007,ease=.02,legw=.5); ja=g_jacket(h,down=.02,ease=.018,sleeve=.010)
        def post(h,M,X,cl,out):
            J=out[1]; ps=[turban(h,tail=False,band=.044),hair(h,X,th=.012,back=-.05),belt(h,X,over=[J,out[0]],w=.02,k=.010,buckle=False),scarf(h,r=.075,th=.012,knot=False),rest_patch(ja,J,rect(-.10,.10,M['sh'][2]-.10,M['sh'][2]-.07),.005),rest_patch(ja,J,rect(-.10,.10,M['sh'][2]-.15,M['sh'][2]-.13),.005)]
            ps.append(rest_patch(ja,J,rect(.03,.065,M['waist']+.02,M['neck']-.03),.006))
            return ps
        return [sk,ja],post
    return person({'uarm.R':(-.28,.05,-1),'larm.R':(.05,-.35,-1),'hand.R':((.1,-.3,-1),(1,0,0)),'grip.R':.7,'uarm.L':(.25,.1,-1),'larm.L':(.0,-.2,-1),'hand.L':((0,-.1,-1),(-1,0,0)),'grip.L':.4,'head':(-9,0,32),**STAND},gender='female',mix={'child':.35,'young':.65},garb=garb,shoe='shoe')
def lc_mong(): # cô gái Dao/Mông: mũ nhọn, áo tứ thân thắt lưng, quần
    def garb(h,M):
        tr=g_trousers(h,hem=.08,ease1=.045); sk=g_skirt(h,.52,top=M['waist'],flare=.07,pleats=9,depth=.008,ease=.026,split=((0,),M['waist']-.02)); ja=g_jacket(h,down=0,ease=.020,sleeve=.012,bottom=M['waist']-.05)
        def post(h,M,X,cl,out):
            lo,hi=headbox(h); c=(lo+hi)/2; hh=hi[2]-lo[2]; hatp=on_head(h,cat(tube([A(0,c[1],lo[2]+hh*.70),A(0,c[1],hi[2]+.02)],[.088,.092],24),tube([A(0,c[1],hi[2]+.015),A(0,c[1]+.01,hi[2]+.06)],[.075,.045],4,square=True)))
            J=out[2]; q=h.bone_pt('spine02',.5); ps=[hatp,hair(h,X,th=.012,back=-.03),belt(h,X,over=[J,out[1]],w=.028,k=.012,buckle=False)]
            ps+=[rest_patch(ja,J,rect(*sorted((s*.02,s*.055)),M['waist']+.02,M['neck']-.03),.006) for s in(-1,1)]+[rest_patch(ja,J,rect(-.10,.10,M['sh'][2]-.13,M['sh'][2]-.10),.008)]
            return ps
        return [tr,sk,ja],post
    return person({'uarm.R':(-.32,.05,-1),'larm.R':(.0,-.25,-1),'hand.R':((.1,-.2,-1),(1,0,0)),'grip.R':.85,'uarm.L':(.28,.1,-1),'larm.L':(.05,-.1,-1),'hand.L':((0,-.1,-1),(-1,0,0)),'grip.L':.4,'head':(-7,0,24),**STAND},gender='female',garb=garb)
def lc_woman(): # chị phụ nữ Thái búi tóc ôm bó lúa/hoa, váy dài
    def garb(h,M):
        sk=g_skirt(h,.03,top=M['waist']+.02,flare=.05,pleats=7,depth=.007,ease=.018,legw=.5); ja=g_jacket(h,down=.0,ease=.014,sleeve=.008,bottom=M['waist']-.04)
        def post(h,M,X,cl,out):
            ps=[hair(h,X,th=.016,bun=True),belt(h,X,over=[out[0],out[1]],w=.022,k=.010,buckle=False),rest_patch(ja,out[1],rect(-.010,.010,.7,M['neck']-.03),.005)]; a,_,_=grip_center(h,'.R'); b,_,_=grip_center(h,'.L'); d=nrm(b-a); r=np.random.default_rng(1)
            m=(a+b)/2+A(0,-.02,.02)
            for k in range(16): s=r.normal(size=3)*.03; ps.append(tube([m-d*.34+s*1.2,m+s*.5,m+d*.26+s*2.2],[.010,.013,.011],6))
            for k in range(22): q=m+d*(.26+r.uniform(-.04,.12))+r.normal(size=3)*.045; ps.append(ellipsoid(q,A(.030,.022,.022)*r.uniform(.7,1.2),frame(r.normal(size=3)),10,6))
            return ps
        return [sk,ja],post
    return person({'uarm.R':(-.30,.10,-1),'larm.R':(.25,-.45,-.80),'hand.R':((.6,-.4,-.6),(.3,.5,.6)),'grip.R':.55,'uarm.L':(.36,-.05,-1),'larm.L':(-.30,-.85,.25),'hand.L':((-.7,-.6,.2),(-.2,.7,.6)),'grip.L':.55,'head':(-9,0,40),'spine':(0,0,10),**STAND},gender='female',garb=garb)
def lc_officer(): # cán bộ ghi sổ
    def ex(h,M,X,out): p,f,n=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); m=(p+q)/2; return [box(m+A(0,-.03,-.015),A(.24,.18,.022),frame(A(0,-.35,1)))]
    return soldier({'uarm.R':(-.52,.05,-1),'larm.R':(.62,-.75,.12),'hand.R':((.8,-.6,0),(.1,0,-1)),'grip.R':.6,'uarm.L':(.45,.0,-1),'larm.L':(-.42,-.90,.05),'hand.L':((-.6,-.8,0),(0,0,1)),'grip.L':.3,'head':(4,0,30),'spine':(2,0,8),**STAND},hat='bun',roll=0,pouch=False,extra=ex)
def lc_man(): # anh dân quân đội mũ nồi, áo gile đan ô, ống quyển/súng bên trái
    def garb(h,M):
        tr=g_trousers(h,hem=.045,ease1=.048); ja=g_jacket(h,down=.05,ease=.020,sleeve=.014)
        def post(h,M,X,cl,out):
            J=out[1]; T=J[1]; c=ja.V[T].mean(1); a=arms(h,ja.W[T].mean(1)); ps=[]
            f=lambda s:(lambda q,n:(np.abs(((q[:,2]*1.0+s*q[:,0]*1.0)/.055)%1-.5)<.09)&(q[:,2]>.80)&(q[:,2]<M['sh'][2]-.03)&(np.abs(q[:,0])<.145))
            ps+=[rest_patch(ja,J,f(1),.002,.008),rest_patch(ja,J,f(-1),.002,.008)]
            lo,hi=headbox(h); ct=(lo+hi)/2; hh=hi[2]-lo[2]; ps.append(on_head(h,cat(tube([A(0,ct[1]-.004,lo[2]+hh*.72),A(0,ct[1],lo[2]+hh*.80)],[.088,.092],24,flat=1.16,up=A(0,1,0)),ellipsoid(A(0,ct[1]+.01,lo[2]+hh*.88),A(.098,.112,.045)))))
            p,_,_=grip_center(h,'.L'); d=nrm(A(.10,.02,-1)); ps+=[tube([p-d*.38,p+d*.42],[.022,.034],12),hair(h,X,th=.008),scarf(h,r=.075,th=.013,knot=False)]
            return ps
        return [tr,ja],post
    return person({'uarm.R':(-.28,.10,-1),'larm.R':(-.05,-.12,-1),'hand.R':((0,-.1,-1),(1,0,0)),'grip.R':.7,'uarm.L':(.52,.0,-1),'larm.L':(-.25,-.72,-.15),'hand.L':((-.6,-.7,-.1),(-.6,.6,-.2)),'grip.L':.9,'head':(-8,0,-14),**STAND},garb=garb)
# ---------- Ngã ba Đồng Lộc: cụm tượng trên cột đài ----------
def dl_garb(tuck,cut,hat,extra=None,flar=.05):
    def garb(h,M):
        tr=g_trousers(h,hem=.36 if cut else .08,ease1=.050); ja=g_jacket(h,down=.0 if tuck else .06,ease=.022,sleeve=.013,flare=flar,sleeve_cut=.45 if cut else None,**(dict(bottom=M['waist']-.03) if tuck else {}))
        def post(h,M,X,cl,out):
            J=out[1]; ps=[rest_patch(ja,J,rect(-.012,.012,.7,M['neck']-.03),.005)]
            for s in(-1,1): a,b=sorted((s*.045,s*.120)); c=M['sh'][2]-.135; ps+=[rest_patch(ja,J,rect(a,b,c-.06,c+.03),.004),rest_patch(ja,J,rect(a,b,c+.008,c+.032),.008)]
            ps.append(belt(h,X,over=[J,out[0]],w=.018,k=.012)); ps.append(scarf(h,r=.080,th=.016,knot=False,dz=-.006))
            if hat=='taibeo': ps+=[soft_hat(h),hair(h,X,th=.008)]
            elif hat=='pith': ps+=[pith(h),hair(h,X,th=.006)]
            else: ps.append(hair(h,X,th=.016,back=-.04))
            return ps+(extra(h,M,X,out) if extra else [])
        return [tr,ja],post
    return garb
def dl_front(): # chị thanh niên xung phong cầm cuốc chim, mũ tai bèo, quần xắn, chân trần
    def ex(h,M,X,out):
        p,_,_=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); d=nrm(q-p); e=q+d*.13; u=nrm(np.cross(d,A(0,-1,.0))); 
        return [tube([p-d*.07,q,e+d*.03],[.021,.020,.022],12),tube([e+u*.20-d*.035,e+u*.09,e,e-u*.09,e-u*.20-d*.035],[.008,.021,.028,.021,.008],10,flat=.75)]
    return person({'uarm.R':(-.30,.10,-1),'larm.R':(.12,-.42,-.90),'hand.R':((.3,-.5,-.75),(.6,.4,-.1)),'grip.R':.9,'uarm.L':(.46,.04,-.90),'larm.L':(.18,-.72,-.52),'hand.L':((.1,-.8,-.4),(-.5,.2,-.8)),'grip.L':.9,'head':(-6,0,-6),'spine':(-2,0,0),
      'uleg.R':(-.10,-.10,-1),'lleg.R':(-.04,.06,-1),'uleg.L':(.26,.02,-1),'lleg.L':(.16,.10,-1),'toe.R':-8,'toe.L':24},gender='female',garb=dl_garb(True,True,'taibeo',ex),shoe=None,muscle='averagemuscle')
def dl_left(): # chiến sĩ đội mũ cối, hai tay giữ súng trước ngực, nhìn về bên phải mình
    def ex(h,M,X,out): p,_,_=grip_center(h,'.R'); q,_,_=grip_center(h,'.L'); return [rifle(q,q-p+A(0,0,.02))]
    return soldier({'uarm.R':(-.42,-.30,-.85),'larm.R':(.20,-.85,.50),'hand.R':((.3,-.8,.5),(.6,.4,.2)),'grip.R':.85,'uarm.L':(.30,-.62,-.55),'larm.L':(-.50,-.70,.42),'hand.L':((-.6,-.6,.4),(-.2,.4,.8)),'grip.L':.8,'head':(-4,0,-20),'spine':(-2,0,-6),
      'uleg.R':(-.16,-.12,-1),'lleg.R':(-.08,.08,-1),'uleg.L':(.20,.05,-1),'lleg.L':(.10,.14,-1),'toe.R':-10,'toe.L':14},hat='pith',roll=0,extra=ex)
def dl_top(): # chị thanh niên xung phong đứng cao nhất: tay phải giơ cờ hiệu, tay trái dang ngang mở đường, tóc bay
    def ex(h,M,X,out):
        p,_,_=grip_center(h,'.R'); d=nrm(A(.02,.02,1)); ps=[tube([p-d*.10,p+d*.52],[.013,.010],8)]; a,b,c=p+d*.50,p+d*.22,p+d*.27+A(.27,.03,0); n=14; P=[]; F=[]
        for j in range(n+1):
            for i in range(n+1): u,v=i/n,j/n; e=(a*(1-v)+b*v)*(1-u)+(c+A(0,0,.012*(1-2*v)))*u; P.append(e+A(0,.030*math.sin(u*7),0))
        F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; ps.append(shell(np.array(P),tri(np.array(F)),.020))
        lo,hi=headbox(h); b0=sk_pt(h,'head',A(0,(lo[1]+hi[1])/2+.05,lo[2]+(hi[2]-lo[2])*.62))
        for k in range(4): z=.035-.045*k; ps.append(tube([b0+A(0,0,z*.8),b0+A(.12,.05,z+.02),b0+A(.23,.05,z*.9-.005*k),b0+A(.34-.03*k,.03,z*.9+.018)],[.042,.036,.026,.007],12,flat=.62,up=A(0,1,0)))
        q=h.bone_pt('spine03',.4)
        for k in range(3): z=-.02-.07*k; ps.append(tube([q+A(.07,.08,z),q+A(.20,.12,z+.02),q+A(.34,.10,z-.03),q+A(.45-.05*k,.06,z-.015)],[.050,.058,.042,.008],12,flat=.45,up=A(0,1,0)))
        return ps
    return person({'uarm.R':(-.72,-.10,.62),'larm.R':(-.10,-.12,1),'hand.R':((0,-.1,1),(.2,-1,0)),'grip.R':.95,'uarm.L':(1,-.12,.04),'larm.L':(1,-.22,.12),'hand.L':((1,-.2,.10),(0,-.35,-1)),'grip.L':.10,'head':(-7,0,-14),'spine':(-3,0,-4),
      'uleg.R':(-.12,.0,-1),'lleg.R':(-.05,.1,-1),'uleg.L':(.14,.0,-1),'lleg.L':(.08,.1,-1)},gender='female',garb=dl_garb(False,False,'none',ex),sim=dict(wind=((1,.1,.1),160)))
FIG={k:globals()[k] for k in 'nghe_an hoa_binh lc_uncle bd_tran bd_ngo bd_le db_child db_a db_b db_c dx_mid dx_left dx_right hs_mid hs_left hs_right lc_girl lc_mong lc_woman lc_officer lc_man dl_front dl_left dl_top'.split()}
