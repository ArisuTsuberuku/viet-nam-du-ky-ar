"""Địa hình tạc cho các khối núi đá, rừng, hang, ghềnh đá: bản đồ độ cao -> khối kín -> vân đá vôi, tán rừng, màu theo đỉnh -> nướng xuống lưới nhẹ.
Đơn vị là đơn vị sa bàn (đế 1,56 x 1,24; mặt trước y âm). Chạy qua run.py như các khối khác."""
from groups import *
X0,X1,Y0,Y1=-.775,.775,-.615,.615
GREEN=(A(.020,.048,.010),A(.055,.112,.018),A(.125,.185,.034))
def grid(sp=.0056,y0=Y0,y1=Y1,x0=X0,x1=X1):
    xs=np.arange(x0,x1+sp/2,sp); ys=np.arange(y0,y1+sp/2,sp); return np.meshgrid(xs,ys,indexing='ij')
def n2(nz,X,Y,f,o=3,k=0.): return nz.fbm(np.c_[X.ravel(),Y.ravel(),np.full(X.size,k)],f,o).reshape(X.shape)
def dome(x,y,cx,cy,rx,ry,h,p=3.,q=.6): return h*np.clip(1-np.hypot((x-cx)/rx,(y-cy)/ry)**p,0,1)**q
def slab(X,Y,H,zb=-.02):
    """khối kín từ bản đồ độ cao"""
    nx,ny=X.shape; m=nx*ny; q=np.arange(m).reshape(nx,ny); F=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); rim=np.concatenate([q[:-1,0],q[-1,:-1],q[:0:-1,-1],q[0,:0:-1]]); rn=np.roll(rim,-1)
    return np.concatenate([np.c_[X.ravel(),Y.ravel(),H.ravel()],np.c_[X.ravel(),Y.ravel(),np.full(m,zb)]]),np.concatenate([tri(F),tri(F[:,::-1]+m),tri(np.c_[rim+m,rn+m,rn,rim])])
def carve(P,cut):
    """khoét khối P bằng khối cut (hang, giếng trời)"""
    a,b=bigmesh('a',*P),bigmesh('b',*cut); act(a); md=a.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.object=b; md.solver='MANIFOLD'; bpy.ops.object.modifier_apply(modifier=md.name); r=from_obj(a,False); kill(a); kill(b); return r
def solid(parts,vox=.0062,zc=.012,close=.002):
    V,T=fuse(parts,vox=vox,close=close); return compact(V,T[(V[:,2]>zc)[T].any(1)])[:2]
def wallmask(V,y0=Y0,y1=Y1,x0=X0,x1=X1,e=.010): return np.minimum(np.minimum(V[:,0]-x0,x1-V[:,0]),np.minimum(V[:,1]-y0,y1-V[:,1]))<e
def dress(V,T,nz,fo,rk,wall=None,amp=1.,flute=13.,cell=.10,r=(.018,.040),leaf=GREEN,rock=(.34,.335,.31),up=.7,wet=None,lift=1.,paint=(),seed=5,streak=.6):
    """fo = mặt nạ rừng 0..1, rk = mặt nạ vách đá 0..1; paint = [(mặt nạ, màu)] tô đè (đường, cát, sân). Trả về đỉnh và màu"""
    w=np.zeros(len(V)) if wall is None else wall*1.; fo=np.clip(fo,0,1)*(1-w); rk=np.clip(rk,0,1)*(1-w)*(1-SM(fo,.4,.8))
    N=vnormals(smoothv(V,T,4),T); Vk,f,pit=karst(V,T,nz,amp*rk,flute,cell,seed); V1,sh,cid=forest(V,T,SM(fo,.4,.8),r[0],r[1],seed,up=up); lf=nz.fbm(V,58,2)
    V2=Vk+(V1-V)*lift+N*(fo*.0055*lf)[:,None]; st=nz.fbm(V*A(1,1,.10),24,3); st2=nz.fbm(V*A(1,1,.14)+4,9,2)
    c1,c2,c3=leaf; u=cid[:,None]; gr=np.where(u<.62,c1+(c2-c1)*u/.62,c2+(c3-c2)*(u-.62)/.38)*(.30+.82*sh)[:,None]*(1+.45*lf)[:,None]
    R=np.outer(1+.30*f,A(*rock))*(1-.72*pit)[:,None]; k=streak*SM(st+.5*st2,.10,.55)[:,None]; R=R*(1-k)+A(.075,.070,.055)*k; k=.35*SM(-st2,.15,.5)[:,None]; R=R*(1-k)+A(.40,.27,.15)*k
    if wet is not None: k=(1-SM(V[:,2]+.008*nz(V,20),wet,wet+.022))[:,None]; R=R*(1-k)+A(.085,.070,.045)*k
    grass=np.outer(1+.35*nz.fbm(V,26,3),A(.115,.165,.038)); C=grass*(1-SM(rk,.25,.6)[:,None])+R*SM(rk,.25,.6)[:,None]; m=SM(fo,.4,.8)[:,None]; C=C*(1-m)+gr*m
    for a,c in paint: a=np.clip(a,0,1)[:,None]; C=C*(1-a)+(c if np.ndim(c)==2 else np.outer(1+.10*lf,A(*c)))*a
    w=w[:,None]; C=C*(1-w)+strata(V,nz)*w; return V2,np.clip(C,.008,.9).astype(np.float32)
def strata(V,nz):
    """màu mặt cắt sa bàn: lớp đất mỏng xen vỉa đá, chạy ngang như lát cắt địa chất"""
    z=V[:,2]+.016*nz.fbm(V*A(1,1,.3),4,2); k=SM(np.sin(z*62)+.6*np.sin(z*151+1),-.2,.7)[:,None]; return (A(.150,.095,.052)*(1-k)+A(.235,.175,.112)*k)*(1+.35*nz.fbm(V*A(1,1,3.),16,3))[:,None]
def show(n): return int(os.environ.get('SZ',n))
def ninh_binh_l3():
    """Tràng An trước hành cung Vũ Lâm: lòng chảo nước, núi vòm bên trái, chóp nhọn ở giữa, vách dài bên phải (ảnh nb_109, nb_127)"""
    g=G(); nz=Noise3(41); X,Y=grid(); x=X+.030*n2(nz,X,Y,3.2)+.010*n2(nz,X,Y,11,2,2.); y=Y+.030*n2(nz,X,Y,3.2,3,5.)+.010*n2(nz,X,Y,11,2,7.); a=n2(nz,X,Y,6,3,1.)
    H=np.full(X.shape,.0); M=lambda *k,**q: np.maximum(H,dome(x,y,*k,**q)*(1+.10*a))
    for k in ((-.36,.47,.27,.20,.56),(-.22,.50,.15,.14,.42),(.095,.46,.115,.14,.62),(.095,.44,.18,.15,.34),(.38,.52,.15,.15,.56),(.60,.40,.26,.27,.72),(.70,.10,.17,.27,.66),(.72,-.16,.13,.17,.50),(-.74,.34,.16,.22,.66),(-.77,.06,.11,.20,.58),(-.78,-.16,.075,.13,.40)): H=M(*k)
    sh=.10-.06*np.cos(x*5.2)+.03*np.sin(x*17); ap=np.maximum(np.maximum(SM(y,sh+.05,sh+.30),SM(np.abs(x+.03)-.52+.06*np.sin(y*14),-.03,.14)*SM(y,-.42,-.25)),0); H=np.maximum(H,.125*ap*(1+.35*a)); H=np.where(ap+H<.03,-.01,H)
    V,T=solid([slab(X,Y,np.maximum(H,-.01))],zc=.030); N=vnormals(smoothv(V,T,5),T); w=wallmask(V); n1=nz.fbm(V*A(1,1,.45),4.2,3); cl=SM(-N[:,2],-.62,-.28)*SM(n1+.42*SM(V[:,2],.12,.24)*(1-SM(V[:,2],.36,.52)),.30,.46)*SM(V[:,2],.08,.13)
    V,C=dress(V,T,nz,1-cl,cl,w,amp=1.1,r=(.012,.028),rock=(.46,.45,.42),wet=.052); g.add(V,T,7000)
    g.done('ninh_binh_l3',(1,1,1),0,.92,C=C,ao=.8,ext=.03,size=show(1024))
def thai_nguyen_l3():
    """hồ Ba Bể: hai triền núi rừng khép chữ V, đỉnh đá xa, vách đá lộ bên phải (tn_02, ref_01); đảo Bà Góa um tùm trên chân đá (tn_25)"""
    g=G(); nz=Noise3(52); X,Y=grid(y0=-.02); x=X+.03*n2(nz,X,Y,3); y=Y+.03*n2(nz,X,Y,3,3,5.); a=n2(nz,X,Y,5,4,1.)
    L=(.66*SM(-x,-.05,.95)**.8)*SM(y,.02+.10*SM(x,-.7,-.1),.50); R=(.36*SM(x,.10,.42)+.05*SM(x,.45,.7))*SM(y,.10,.42); H=np.maximum(L,R); H=np.maximum(H,dome(x,y,.03,.60,.17,.13,.32,2.2,.9)); H=np.maximum(H,dome(x,y,.37,.44,.17,.17,.52,3.4,.45)); H=np.maximum(H,dome(x,y,.66,.42,.18,.22,.50,2.4,.8)); H=np.maximum(H,dome(x,y,-.62,.62,.40,.36,.60,1.8,1.)); H=np.maximum(H,.12*SM(y,.33,.45)); H=H*(1+.16*a)+.05*a*SM(H,.05,.2); H=np.where(H<.035,-.01,H)
    V,T=solid([slab(X,Y,H)],zc=.030); N=vnormals(smoothv(V,T,5),T); w=wallmask(V,y0=-.3); n1=nz.fbm(V*A(1,1,.5),5,3); near=np.exp(-((V[:,0]-.30)/.13)**2)*SM(V[:,2],.20,.30); cl=np.clip(SM(-N[:,2],-.60,-.30)*SM(n1+1.1*near,.38,.60),0,1)
    V,C=dress(V,T,nz,1-cl,cl,w,amp=1.,r=(.014,.030),leaf=(A(.018,.045,.012),A(.040,.092,.018),A(.095,.150,.030)),wet=.050); g.add(V,T,5200); Cs=[C]
    # đảo Bà Góa
    rg=np.random.default_rng(8); c=A(.02,-.17,.03); P=[loft([(-.03,-.165,.170),(.02,-.170,.175),(.045,-.150,.150),(.075,-.10,.12)],[(-.03,.115),(.02,.115),(.045,.10),(.075,.07)],n=80,m=30)]
    for k in range(9): t=k*.7; P.append(rockV((.155*math.cos(t),.105*math.sin(t),.012),(.040,.035,.040+.012*math.sin(k*2)),k,amp=.12,nu=30,nv=18))
    V,T=fuse(P,vox=.0042,close=.004); V,f,pit=karst(V,T,nz,.55,20.,.05,3); g.add(V+c,T,520); wt=(1-SM(V[:,2],.008,.022))[:,None]; Cs.append(np.clip(np.outer(.20*(1+.4*f)*(1-.7*pit),A(1.05,.92,.72))*(1-wt)+A(.07,.055,.035)*wt,.01,.8))
    B=[]; pts=[(-.02,.0,.250,.085),(-.09,.01,.205,.070),(.07,.0,.215,.078),(-.15,.0,.150,.060),(.14,.01,.150,.065),(.20,-.01,.095,.050),(-.205,.0,.150,.040),(.0,-.07,.150,.070),(-.08,-.07,.125,.058),(.09,-.065,.130,.064),(.17,-.05,.080,.045),(-.15,-.06,.085,.045),(.0,.075,.165,.070),(.10,.07,.140,.062),(-.10,.07,.140,.060),(.02,-.105,.075,.040),(-.05,.02,.305,.045),(.025,.0,.300,.050)]
    for (px,py,pz,r) in pts: B.append(ellipsoid(A(px,py,pz),A(r*1.12,r,r*.72),nu=40,nv=26)); B.append(tube([A(px*.55,py*.5,.03),A(px*.8,py*.8,pz*.6),A(px,py,pz)],[.011,.009,.007],8))
    V,T=fuse(B,vox=.0044,close=.003); V1,sh,cid=forest(V,T,np.ones(len(V)),.014,.026,9,up=.9); N=vnormals(smoothv(V,T,4),T); lf=nz.fbm(V,60,2); lo=SM(-N[:,2],.2,.8); V=V1+N*(.007*lf)[:,None]; u=cid[:,None]; a,b,d=A(.040,.075,.010),A(.110,.165,.018),A(.230,.270,.035); gr=np.where(u<.6,a+(b-a)*u/.6,b+(d-b)*(u-.6)/.4)*(.28+.85*sh)[:,None]*(1+.4*lf)[:,None]*(1-.65*lo)[:,None]
    g.add(V+c,T,1900); Cs.append(np.clip(gr,.008,.8)); g.done('thai_nguyen_l3',(1,1,1),0,.92,C=np.concatenate(Cs).astype(np.float32),ao=.8,ext=.03,size=show(1024))
def cao_bang_l3():
    """Pác Bó: sườn núi rừng dựng sát suối, vách đá lộ quanh cửa hang Cốc Bó, bờ đá bên suối Lê-nin (cb_05, cb_06, ref_01)"""
    g=G(); nz=Noise3(63); X,Y=grid(y0=-.12); x=X+.022*n2(nz,X,Y,4); y=Y+.022*n2(nz,X,Y,4,3,5.); a=n2(nz,X,Y,5,4,1.); sh=.02+.05*np.sin(x*4.6+.6)-.07*SM(x,.35,.7)-.03*SM(-x,.45,.75)
    H=.085*SM(y,sh-.012,sh+.03)+.30*SM(y,sh+.06,sh+.30)+.20*SM(y,sh+.25,.60)+.0*x; H=np.maximum(H,dome(x,y,-.24,.44,.50,.30,.70,2.0,.75)); H=np.maximum(H,dome(x,y,.47,.52,.34,.30,.60,2.4,.7)); H=np.maximum(H,(y>sh-.02)*dome(x,y,-.19,.255,.215,.185,.42,5.,.4)); H=H*(1+.10*a)+.025*a*SM(H,.05,.2); ter=(np.hypot((X+.19)/.17,(Y-.055)/.050)<1)*1.; H=np.where(ter>0,np.minimum(np.maximum(H,.090),.100),H); H=np.where(H<.035,-.01,H)
    cut=fuse([ellipsoid(A(-.19,.13,.165),A(.062,.10,.085)),ellipsoid(A(-.165,.21,.155),A(.075,.075,.062)),ellipsoid(A(-.235,.12,.145),A(.040,.08,.055))],vox=.006,close=.003); V,T=solid([carve(slab(X,Y,H),cut)],vox=.0058,zc=.030)
    N=vnormals(smoothv(V,T,5),T); w=wallmask(V,y0=-.5); n1=nz.fbm(V*A(1,1,.5),5,3); d=np.hypot((V[:,0]+.19)/.21,(V[:,2]-.21)/.19)*(1+.35*n1); near=(1-SM(d,.55,1.05))*(V[:,1]<.36)*(V[:,2]>.10); cl=np.clip(SM(-N[:,2],-.75,-.4)*np.maximum(SM(n1,.30,.46)*.95,near),0,1); inn=np.zeros(len(V))
    for c,r in ((A(-.19,.13,.165),A(.066,.104,.089)),(A(-.165,.21,.155),A(.079,.079,.066)),(A(-.235,.12,.145),A(.044,.084,.059))): inn=np.maximum(inn,(np.linalg.norm((V-c)/r,axis=1)<1.03)*1.)
    cl=np.maximum(cl,inn); pad=(np.hypot((V[:,0]+.19)/.165,(V[:,1]-.055)/.050)<1)*(N[:,2]>.6)*(V[:,2]<.12)*1.; bank=(V[:,2]<.075)*SM(N[:,2],-1,1)*.0
    dk=np.clip(inn*SM(V[:,1],.10,.22),0,1); stal=np.outer(1+.5*nz.fbm(V*A(1,1,.12),30,3),A(.34,.27,.14))
    V,C=dress(V,T,nz,(1-cl)*(1-pad),np.maximum(cl,0),w,amp=.9,r=(.016,.036),leaf=(A(.014,.040,.012),A(.032,.085,.020),A(.085,.150,.030)),rock=(.36,.355,.34),wet=.052,paint=[(pad,(.30,.27,.21)),(inn*.8,stal*(1-.80*dk)[:,None])]); g.add(V,T,6300)
    g.done('cao_bang_l3',(1,1,1),0,.92,C=C,ao=.85,ext=.03,size=show(1024))
def road(X,Y,H,path,w,k=2.6):
    """san phẳng mặt đường theo path=[(x,y,z)]; trả về độ cao mới và khoảng cách tới tim đường"""
    P=np.array(path,float); d=np.full(X.shape,9.); z=np.zeros(X.shape); Q=np.stack([X,Y],-1)
    for a,b in zip(P,P[1:]):
        e=b[:2]-a[:2]; t=np.clip(((Q-a[:2])@e)/(e@e),0,1); dd=np.linalg.norm(Q-a[:2]-t[...,None]*e,axis=-1); m=dd<d; d=np.where(m,dd,d); z=np.where(m,a[2]+(b[2]-a[2])*t,z)
    b=1-SM(d,w,w*k); return H*(1-b)+z*b,d
def curve(P,n=60):
    from scipy.interpolate import splprep,splev
    t,_=splprep(np.array(P,float).T,s=0,k=min(3,len(P)-1)); return np.array(splev(np.linspace(0,1,n),t)).T
def pdist(V,path):
    d=np.full(len(V),9.); P=np.array(path,float)[:,:2]
    for a,b in zip(P,P[1:]): e=b-a; t=np.clip(((V[:,:2]-a)@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(V[:,:2]-a-t[:,None]*e,axis=1))
    return d
def boulder(c,r,seed=1,p=3.,yaw=None,tilt=12,nz=None,amp=.10,nu=46,nv=30):
    """tảng đá hoa cương tròn cạnh"""
    g=np.random.default_rng(seed); v,f=ellipsoid(A(0,0,0),A(1,1,1),nu=nu,nv=nv); v=v/(np.abs(v)**p).sum(1)[:,None]**(1/p); D=g.normal(size=(5,3)); D/=np.linalg.norm(D,axis=1,keepdims=True)
    for d in D: k=np.maximum(v@d-g.uniform(.72,.95),0); v=v-np.outer(k*.85,d)
    if nz is not None: v=v*(1+amp*nz.fbm(v+seed*1.7,1.3,3))[:,None]
    R=rot([0,0,1],g.uniform(0,360) if yaw is None else yaw)@rot([1,0,0],g.uniform(-tilt,tilt))@rot([0,1,0],g.uniform(-tilt,tilt)); return (v*A(*r))@R.T+A(*c),f
LC_ROAD=curve([(-.80,-.30,.10),(-.52,-.36,.105),(-.24,-.27,.115),(-.02,-.36,.125),(.22,-.50,.135),(.50,-.47,.155),(.80,-.55,.17)])
def lai_chau_l2():
    """đèo Ô Quy Hồ: triền núi lớn bên phải, dãy núi xa phía sau, thung lũng bên trái, đường đèo dưới chân tháp (lc_03, lc_04, lc_28)"""
    g=G(); nz=Noise3(71); X,Y=grid(); x=X+.04*n2(nz,X,Y,2.6); y=Y+.04*n2(nz,X,Y,2.6,3,5.); a=n2(nz,X,Y,4.5,4,1.); rg_=nz.fbm(np.c_[X.ravel()*1.,Y.ravel()*.55,np.zeros(X.size)]+3,4.2,4,ridge=True).reshape(X.shape)
    H=.055+.50*SM(x,.10,.60)*SM(y,-.62,-.05)+.10*SM(x,.5,.8); H=np.maximum(H,(.30+.38*SM(x,-.75,.55))*SM(y,.22,.60)*(1+.0*x)); H=np.maximum(H,dome(x,y,.52,.56,.36,.30,.80,1.8,1.)); H=np.maximum(H,dome(x,y,-.62,.56,.34,.30,.46,1.7,1.)); H=np.maximum(H,.16*SM(-x,.35,.75)*SM(y,-.3,.1)); H=H*(1+.10*a)+.10*(rg_-.45)*SM(H,.08,.30)
    pl=1-SM(np.hypot((X-.62)/.20,(Y+.02)/.11),.75,1.25); H=H*(1-pl)+.555*pl; pd=1-SM(np.hypot((X+.16)/.115,(Y+.02)/.115),.75,1.3); H=H*(1-pd)+.105*pd; H,_=road(X,Y,H,LC_ROAD,.026); H=np.maximum(H,.045)
    V,T=solid([slab(X,Y,H)],zc=.0,vox=.0064); N=vnormals(smoothv(V,T,5),T); w=wallmask(V); n1=nz.fbm(V*A(1,1,.5),5,3); rd=1-SM(pdist(V,LC_ROAD),.021,.026); pad=(np.maximum(np.abs(V[:,0]+.16),np.abs(V[:,1]+.02))<.085)*1.; pt=(np.hypot((V[:,0]-.62)/.165,(V[:,1]+.02)/.085)<1)*1.; line=(1-SM(pdist(V,LC_ROAD),.0015,.0035)); cl=np.clip(SM(-N[:,2],-.74,-.45)*SM(n1,.26,.46),0,1); flat=np.maximum(np.maximum(rd,pad),pt); near=1-SM(pdist(V,LC_ROAD),.030,.045)
    gr=SM(nz.fbm(V+3,3.4,3),.10,.30)*SM(V[:,2],.12,.3)
    V,C=dress(V,T,nz,(1-cl)*(1-np.maximum(flat,near))*(1-.0*gr),cl*(1-flat),w,amp=.9,r=(.011,.026),leaf=(A(.017,.040,.012),A(.042,.088,.022),A(.120,.150,.036)),rock=(.27,.255,.225),paint=[(flat,(.20,.20,.195)),(line*(1-w),(.60,.58,.50))]); g.add(V,T,6200)
    g.done('lai_chau_l2',(1,1,1),0,.92,C=C,ao=.8,ext=.03,size=show(1024))
YT_PATH=curve([(.42,-.66,.060),(.36,-.50,.115),(.22,-.42,.205),(.26,-.31,.295),(.20,-.22,.375),(.06,-.17,.425)])
def quang_ninh_l2():
    """đỉnh Yên Tử: chùa Đồng trên gờ đá xám, tảng đá tròn lớn quanh bệ, vai núi phủ rêu cỏ, sườn rừng (qn_01, qn_03, qn_10, qn_23)"""
    g=G(); nz=Noise3(83); X,Y=grid(); x=X+.03*n2(nz,X,Y,3.4); y=Y+.03*n2(nz,X,Y,3.4,3,5.); a=n2(nz,X,Y,5,4,1.)
    r=np.hypot((x-.02)/.78,(y-.12)/.64); H=.05+.40*(1-SM(r,.30,1.02))**1.15+.03*a; H=np.maximum(H,dome(x,y,-.50,.20,.30,.32,.45,2.2,.8)); H=np.maximum(H,dome(x,y,.50,.36,.30,.28,.36,2.,.9)); pl=1-SM(np.maximum(np.abs(X-.02)/.36,np.abs(Y-.14)/.27),.85,1.12); H=H*(1-pl)+.415*pl; H,_=road(X,Y,H,YT_PATH,.045,2.); H=np.maximum(H,.045)
    lift=lambda c:(c[0],c[1],c[2]*1.42-.012); B=[boulder(lift(c),r,s,nz=nz,p=3.6,amp=.22,tilt=20) for s,(c,r) in enumerate((((-.42,-.20,.20),(.17,.14,.14)),((-.27,-.33,.13),(.13,.11,.11)),((-.60,-.35,.09),(.13,.11,.10)),((-.13,-.40,.09),(.09,.08,.07)),((.44,-.12,.23),(.15,.13,.14)),((.55,-.30,.14),(.14,.13,.13)),((.02,-.36,.12),(.10,.08,.10)),((.47,.10,.27),(.14,.17,.10)),((.60,-.06,.19),(.12,.12,.12)),((-.42,.02,.27),(.10,.12,.09)),((.06,-.52,.06),(.10,.08,.06)),((-.40,-.50,.06),(.11,.08,.07)),((.66,-.50,.06),(.10,.10,.08)),((.38,.42,.26),(.14,.11,.09)),((-.68,-.10,.14),(.09,.11,.12)),((.33,-.17,.27),(.07,.05,.07)),((-.12,-.22,.255),(.10,.055,.060)),((.42,.27,.30),(.11,.09,.08))),3)]
    V,T=solid([slab(X,Y,H)]+B,zc=.0,vox=.0062,close=.003); m=wallmask(V); V[:,0]=np.clip(V[:,0],X0,X1); V[:,1]=np.clip(V[:,1],Y0,Y1); N=vnormals(smoothv(V,T,5),T); w=wallmask(V); x,y,z=V.T; n1=nz.fbm(V,4.5,3)
    core=1-SM(np.hypot((x-.03)/.70,(y-.0)/.60)+.35*n1,.62,.92); pd=pdist(V,YT_PATH); st=(1-SM(pd,.036,.044))*(N[:,2]>.35); plat=(np.maximum(np.abs(x-.02)/.33,np.abs(y-.14)/.25)<1)*(N[:,2]>.7)*1.
    moss=np.clip(SM(-x,.24,.36)*SM(y,-.05,.06)*SM(N[:,2],.35,.7)*(z>.20),0,1); from_h=ndimage.map_coordinates(H,[(x-X0)/.0056,(y-Y0)/.0056],order=1,mode='nearest'); isB=SM(z-from_h,.012,.030); 
    fo=np.clip((1-core)*SM(n1,-.35,-.10),0,1)*(1-moss)*(1-st)*(1-isB*SM(z,.08,.14)); bmp=nz.fbm(V,16,4); f2=nz.fbm(V,55,3); ck=np.exp(-(nz.fbm(V*A(1,1,.6),6.,3)/.022)**2); rk=np.clip(1-fo-moss,0,1)*(1-w)
    V1,sh,cid=forest(V,T,SM(fo,.4,.8),.014,.030,6,up=1.); lf=nz.fbm(V,58,2); V2=V+(V1-V)*(1-w)[:,None]+N*(rk*(1-st)*(1-plat)*(.008*bmp+.0022*f2-.007*ck)+moss*.004*f2+fo*.0055*lf)[:,None]*(1-w)[:,None]
    R=np.outer(1+.55*bmp+.35*f2,A(.265,.255,.232))*(1-.6*ck*(1-plat))[:,None]; k=.5*SM(nz.fbm(V+4,8,3),.08,.35)[:,None]; R=R*(1-k)+A(.105,.100,.085)*k; k=.45*SM(N[:,2],.5,.9)[:,None]*SM(nz.fbm(V+7,6,3),.12,.3)[:,None]; R=R*(1-k)+A(.20,.21,.07)*k
    tl=np.minimum(np.abs(((x+.5)/.062)%1-.5),np.abs(((y+.5+.03*((x+.5)//.062%2))/.052)%1-.5)); Pv=np.outer((1+.14*nz.fbm(V,30,2))*(1-.45*np.exp(-((.5-tl)/.05)**2)),A(.29,.28,.255)); pp=np.maximum(plat,st)[:,None]; R=R*(1-pp)+Pv*pp
    c1,c2,c3=A(.018,.042,.012),A(.045,.085,.018),A(.130,.140,.035); u=cid[:,None]; gr=np.where(u<.62,c1+(c2-c1)*u/.62,c2+(c3-c2)*(u-.62)/.38)*(.30+.82*sh)[:,None]*(1+.45*lf)[:,None]; ms=np.outer(1+.6*f2+.3*n1,A(.170,.165,.030))
    C=R*(1-moss[:,None])+ms*moss[:,None]; m=SM(fo,.4,.8)[:,None]; C=C*(1-m)+gr*m; w_=w[:,None]*1.; C=C*(1-w_)+strata(V,nz)*w_
    g.add(V2,T,6000); g.done('quang_ninh_l2',(1,1,1),0,.92,C=np.clip(C,.008,.9).astype(np.float32),ao=.85,ext=.03,size=show(1024))
def thanh_hoa_l1():
    """hai bờ sông Mã: núi Ngọc bên trái (đỉnh cắm cờ), dải núi Rồng bên phải, bờ kè, đường dẫn lên cầu (th_03, th_04)"""
    g=G(); nz=Noise3(91); X,Y=grid(); x=X+.025*n2(nz,X,Y,3.6); y=Y+.025*n2(nz,X,Y,3.6,3,5.); a=n2(nz,X,Y,6,4,1.)
    bl=SM(-(x+.02*np.sin(y*7)),.40,.50); br=SM(x-.03*np.sin(y*6+1),.41,.51); H=.072*np.maximum(bl,br)*(1+.12*a); H=np.maximum(H,bl*dome(x,y,-.60,.31,.29,.34,.50,1.9,.95)); H=np.maximum(H,bl*dome(x,y,-.54,.36,.13,.15,.52,2.,.8)); H=np.maximum(H,br*dome(x,y,.66,.36,.25,.36,.36,2.,.9)); H=np.maximum(H,br*dome(x,y,.72,.12,.16,.25,.25,2.2,.8)); H=np.maximum(H,br*dome(x,y,.70,-.46,.16,.16,.16,2.,.9)); H=H+.035*a*SM(H,.09,.2)
    for s in(-1,1): H,_=road(X,Y,np.where(s*X>.35,H,H),[(s*.80,-.06,.205),(s*.535,-.06,.205)],.085,2.1)
    H=np.where(np.maximum(bl,br)<.12,-.01,H); V,T=solid([slab(X,Y,H)],zc=.028,vox=.0062); N=vnormals(smoothv(V,T,5),T); w=wallmask(V); x,y,z=V.T; n1=nz.fbm(V*A(1,1,.6),5,3); emb=(np.abs(y+.06)<.17)*(z<.215)*(np.abs(x)<.70)*1.; rd=(np.abs(y+.06)<.070)*(N[:,2]>.8)*(z>.18)*1.; keb=emb*(N[:,2]<.93)*(1-rd); hill=SM(z,.095,.14)*(1-emb)*(1-rd)
    cl=np.clip(SM(-N[:,2],-.82,-.55)*SM(n1+.35*(z<.24),.22,.42)*hill,0,1); fo=np.clip(np.maximum(hill,SM(nz.fbm(V+2,6,2),.18,.3)*(np.abs(y+.06)>.22)*(np.abs(x)>.52)),0,1)*(1-cl); tl=nz.fbm(V,45,2)
    V,C=dress(V,T,nz,fo,cl,w,amp=.7,flute=10.,r=(.014,.032),leaf=(A(.022,.050,.011),A(.060,.115,.020),A(.145,.185,.036)),rock=(.31,.28,.235),wet=.0,paint=[(keb,np.outer(1+.5*tl,A(.30,.29,.26))),(rd,(.26,.255,.245)),((1-SM(z,.046,.054))*1.,(.20,.15,.09))]); g.add(V,T,5600)
    g.done('thanh_hoa_l1',(1,1,1),0,.92,C=C,ao=.8,ext=.03,size=show(1024))
def quang_tri_l3():
    """Sơn Đoòng: vòm hang lớn mở ra phía trước, hố sụt trên trần, đồi rêu bậc thang dưới luồng sáng, hồ nước cửa hang (qt_01, qt_11, qt_22)"""
    g=G(); nz=Noise3(101); X,Y=grid(y0=-.36); x=X+.03*n2(nz,X,Y,3); y=Y+.03*n2(nz,X,Y,3,3,5.); a=n2(nz,X,Y,5,4,1.)
    H=.62+.26*(1-SM(np.hypot((x+.02)/.80,(y-.22)/.62),.25,1.05))+.05*a; H=H*(.10+.90*SM(y,-.36,-.25))*(1-.40*SM(np.abs(x),.60,.80)); H=np.maximum(H,.03)
    E=lambda c,r,R=None: ellipsoid(A(*c),A(*r),R,nu=60,nv=40); cav=[(( .02,-.20,.18),(.56,.42,.40),rot([0,1,0],-14)),((-.12,.20,.26),(.47,.30,.36),None),((-.14,.22,.52),(.26,.20,.20),None),((-.44,-.16,.14),(.20,.30,.24),None)]; cut=[E(*c) for c in cav]+[tube([A(-.15,.17,.52),A(-.16,.17,.72),A(-.17,.17,1.05)],[.185,.195,.27],30)]
    cv,ct=fuse(cut,vox=.010,close=.004); n_=vnormals(cv,ct); cv=cv+n_*(.045*nz.fbm(cv*A(1,1,.55),5,3)+.018*nz.fbm(cv*A(1,1,.3),13,2))[:,None]; shell=carve(slab(X,Y,H),(cv,ct))
    # sàn hang, đồi rêu bậc thang dưới giếng trời, bãi đá
    P,Q=grid(.0056,-.42,.56,-.62,.62); n1=n2(nz,P,Q,5,3,3.); hm=.36*np.clip(1-np.hypot((P+.17)/.40,(Q-.27)/.34)**1.6,0,1)+.12*np.clip(1-np.hypot((P-.03)/.13,(Q-.10)/.13)**2,0,1); hm=hm*(1+.28*n1); st=.058; k=hm/st+1.5*n2(nz,P,Q,5,3,6.); hm=np.where(hm>.02,.55*st*(np.floor(k)+SM(k-np.floor(k),.45,1.))+.45*hm*(1+.5*n2(nz,P,Q,9,3,8.)),0)
    fl=.052*SM(np.hypot((P+.02)/.60,(Q-.35)/.55),1.35,.95) if False else .056*(1-SM(np.hypot((P-.02)/.62,(Q-.40)/.60),.80,1.0)); fl=np.maximum(fl,.075*np.clip(1-np.hypot((P-.36)/.17,(Q+.16)/.09)**2.4,0,1)); fl=np.maximum(fl,.094*np.clip(1-np.hypot((P+.03+.03*n1)/.36,(Q+.235)/(.085+.02*n1))**3,0,1)); Hf=np.maximum(fl+hm,.0)+.006*n1; Hf=np.where(fl+hm<.012,-.01,Hf)
    R=[boulder(c,r,i+4,nz=nz,p=2.8,amp=.2) for i,(c,r) in enumerate((((.18,.05,.06),(.06,.05,.045)),((.28,.12,.07),(.075,.06,.055)),((-.02,-.05,.05),(.05,.04,.04)),((-.42,-.06,.05),(.07,.05,.05)),((.42,.0,.06),(.06,.06,.05)),((.10,-.02,.045),(.035,.03,.03)),((-.30,-.10,.04),(.04,.035,.03)),((-.62,-.35,.03),(.10,.07,.07)),((.60,-.36,.03),(.11,.07,.08)),((.24,-.04,.045),(.03,.03,.025)),((.05,.24,.30),(.055,.05,.12))))]
    D=[]
    rg=np.random.default_rng(3)
    for k in range(9): xx=-.40+.10*k+rg.uniform(-.03,.03); yy=rg.uniform(-.22,-.12); L=rg.uniform(.07,.14); zt=.18+.40*math.sqrt(max(0,1-((xx-.02)/.60)**2)); D.append(tube([A(xx,yy,zt+.07),A(xx,yy,zt-.02),A(xx+.004,yy,zt-L)],[.040,.026,.008],9))
    V,T=solid([shell,slab(P,Q,Hf)]+R+D,zc=.030,vox=.0066,close=.0025); N=vnormals(smoothv(V,T,5),T); x,y,z=V.T; w=wallmask(V,y0=-.8)
    ins=np.zeros(len(V))
    for c,r,Rm in cav: q=V-A(*c); q=q if Rm is None else q@Rm; ins=np.maximum(ins,(np.linalg.norm(q/(A(*r)+.050),axis=1)<1)*1.)
    ins=np.maximum(ins,(np.hypot(x+.16,y-.17)<.235)*(z<.80)); mound=ins*(np.hypot((x+.15)/.44,(y-.24)/.37)<1)*(z<.46)*(z>.055)*(np.hypot((x+.17)/.40,(y-.27)/.34)**1.6<1.15)
    outer=1-ins; cl=np.clip(outer*SM(-N[:,2],-.62,-.25),0,1); top=outer*(1-cl); f=nz.fbm(V*A(1,1,.35),22,3); sun=np.exp(-(np.hypot(x+.15,y-.18)/.36)**2)*ins
    sand=(np.hypot((x+.03)/.40,(y+.235)/.115)<1)*SM(.118-z,0,.015)*SM(N[:,2],.2,.5)      # bãi cát: không chạm vân sâu kẻo chìm dưới nước
    V2,C=dress(V,T,nz,top*(1-sand),np.clip(cl+ins,0,1)*(1-sand),w,amp=.85*(1-mound*.75),flute=9.,cell=.13,r=(.018,.042),rock=(.30,.285,.25),wet=.0,streak=.5)
    warm=np.outer(1+.55*f,A(.36,.215,.115)); cool=np.outer(1+.55*f,A(.250,.255,.205)); k=SM(x,-.10,.35)[:,None]; wall=(cool*(1-k)+warm*k)*(1.35+1.7*sun)[:,None]; k=(ins*(1-mound))[:,None]*.80; C=C*(1-k)+wall*k
    mg=SM(N[:,2]+.45*nz.fbm(V,9,3),.22,.62)[:,None]; mo=np.outer(1+.6*nz.fbm(V,40,3),A(.130,.215,.030))*mg+np.outer(1+.5*f,A(.115,.115,.085))*(1-mg); k=mound[:,None]*1.; C=C*(1-k)+mo*(1.25+1.7*sun)[:,None]*k; low=ins*(z<.10)*(1-mound); C=C*(1-low[:,None]*.6)+np.outer(1+.5*f,A(.21,.185,.145))*low[:,None]*.6; sd=sand[:,None]; C=C*(1-sd)+np.outer(1+.35*f,A(.42,.36,.26))*sd; w_=w[:,None]*1.; C=C*(1-w_)+strata(V,nz)*w_
    g.add(V2,T,7600); g.done('quang_tri_l3',(1,1,1),0,.92,C=np.clip(C,.01,.9).astype(np.float32),ao=.62,ext=.03,size=show(1024))
FS_PATH=curve([(.20,-.20,.262),(.10,-.12,.300),(.13,-.02,.375),(.04,.05,.450),(.05,.13,.530),(-.02,.19,.588)])
def lao_cai_l3():
    """đỉnh Fansipan cao nhất ở giữa phía sau, sống núi hai bên thấp dần, sân tượng Phật thấp hơn ở phía trước (lk_01, lk_07, lk_25, lk_28)"""
    g=G(); nz=Noise3(113); X,Y=grid(); x=X+.035*n2(nz,X,Y,3); y=Y+.035*n2(nz,X,Y,3,3,5.); a=n2(nz,X,Y,5,4,1.); rd_=nz.fbm(np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]+2,4.5,4,ridge=True).reshape(X.shape)
    H=.05+.055*SM(y,-.60,-.1); H=np.maximum(H,dome(x,y,-.17,.25,.44,.42,.64,1.35,1.15)); H=np.maximum(H,dome(x,y,.34,-.02,.38,.42,.38,1.6,1.)); H=np.maximum(H,dome(x,y,.46,.50,.42,.24,.46,1.4,1.1)); H=np.maximum(H,dome(x,y,-.62,.42,.30,.30,.40,1.5,1.)); H=H*(1+.10*a)+.11*(rd_-.45)*SM(H,.08,.25)*(1-SM(H,.48,.60))
    B=[]; p1=1-SM(np.maximum(np.abs(X+.17)/.20,np.abs(Y-.26)/.155),.88,1.25); H=H*(1-p1)+.588*p1; p2=1-SM(np.maximum(np.abs(X-.36)/.205,np.abs(Y+.17)/.205),.92,1.18); H=H*(1-p2)+.262*p2; H,_=road(X,Y,H,FS_PATH,.026,2.2)
    for i,(c,r) in enumerate((((-.30,.13,.575),(.085,.055,.055)),((-.22,.10,.555),(.070,.050,.050)),((-.38,.20,.545),(.060,.070,.060)),((.34,.52,.45),(.05,.05,.07)),((.44,.50,.44),(.05,.04,.06)),((.56,.47,.40),(.04,.04,.055)),((-.60,.40,.38),(.06,.05,.06)),((-.10,.09,.535),(.050,.040,.045)),((-.45,-.02,.33),(.07,.05,.06)),((-.10,-.14,.29),(.06,.05,.05)),((.62,-.30,.125),(.07,.06,.06)))): B.append(boulder(c,r,i+20,nz=nz,p=3.,amp=.2,tilt=25))
    V,T=solid([slab(X,Y,np.maximum(H,.045))]+B,zc=.0,vox=.0062); N=vnormals(smoothv(V,T,5),T); w=wallmask(V); x,y,z=V.T; n1=nz.fbm(V*A(1,1,.6),5,3); fl=np.zeros(len(V))
    fl=np.maximum(fl,(np.maximum(np.abs(x+.17)/.19,np.abs(y-.26)/.145)<1)*(z<.606)*(z>.56)*(N[:,2]>.8)); fl=np.maximum(fl,(np.maximum(np.abs(x-.36),np.abs(y+.17))<.195)*(z<.285)*(N[:,2]>.75)); st=(1-SM(pdist(V,FS_PATH),.022,.027))*(y>-.22)*(N[:,2]>.2); rb=np.zeros(len(V))
    for c,r in (((-.30,.13,.575),(.085,.055,.055)),((-.22,.10,.555),(.070,.050,.050)),((-.38,.20,.545),(.060,.070,.060)),((.34,.52,.45),(.05,.05,.07)),((.44,.50,.44),(.05,.04,.06)),((.56,.47,.40),(.04,.04,.055)),((-.60,.40,.38),(.06,.05,.06)),((-.10,.09,.535),(.050,.040,.045)),((-.45,-.02,.33),(.07,.05,.06)),((-.10,-.14,.29),(.06,.05,.05)),((.62,-.30,.125),(.07,.06,.06))): rb=np.maximum(rb,(np.linalg.norm(V-A(*c),axis=1)<max(r)*1.22)*SM(np.abs(nz.fbm(V,30,2))+.9,.6,.9))
    cl=np.clip(np.maximum(SM(-N[:,2],-.68,-.40)*SM(n1,.20,.40),rb),0,1)*(1-fl)*(1-st); fo=(1-cl)*(1-fl)*(1-st)
    V,C=dress(V,T,nz,fo,cl,w,amp=.55,flute=8.,r=(.011,.026),leaf=(A(.022,.042,.013),A(.055,.090,.024),A(.140,.150,.040)),rock=(.33,.32,.295),paint=[(fl,(.36,.35,.33)),(st,(.42,.41,.39))]); g.add(V,T,4700)
    g.done('lao_cai_l3',(1,1,1),0,.95,C=C.astype(np.float32),ao=.7,ext=.03,size=show(1024))
def lao_cai_l3_phat():
    """tượng Phật ngồi trên đài sen cho sân Phật Fansipan (mẫu "seated Buddha statue" của FrandProductions, CC BY 4.0), màu đồng đen như tượng thật"""
    clear(); bpy.ops.import_scene.gltf(filepath=str(REPO/"art"/"imports"/"sketchfab"/"prop_buddha_seated"/"a98a99cf814842acbaa3c2497581ecb5.glb")); bpy.context.view_layer.update(); P=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        me=o.data; M=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); P.append((v,t.reshape(-1,3)))
    clear(); V,T=cat(*P); lo,hi=V.min(0),V.max(0); V=(V-A((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]))/(hi[2]-lo[2]); _,i,j=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True); V,T=V[i],j.ravel()[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    T=T[(V[:,2]>.085)[T].any(1)]; V,T=compact(V,T)[:2]; V[:,2]=np.maximum(V[:,2],.085)-.085; nz=Noise3(5); C=np.outer(1+.25*nz.fbm(V,7,3),A(.062,.050,.040)); g=G(); g.add(V,T,2300); g.done('lao_cai_l3_phat',(1,1,1),.55,.38,C=np.clip(C,.01,.9).astype(np.float32),ao=.75,ext=.02,size=show(512))
def cuc_dong():
    """Mũi Đôi: ghềnh hoa cương vàng nâu tròn cạnh xếp chồng, tảng lớn mang mốc, dải cây bụi phía sau (ref_01, ref_02, cd_13, cd_15)"""
    g=G(); nz=Noise3(127); rg=np.random.default_rng(12); X,Y=grid(y0=.02,x0=-.62,x1=.66); a=n2(nz,X,Y,5,4,1.); x=X+.03*a; y=Y+.03*n2(nz,X,Y,4,3,5.); H=.30*np.clip(1-np.hypot((x-.10)/.52,(y-.50)/.36)**2.2,0,1)**.8; H=H*(1+.15*a); H=np.where(H<.03,-.01,H)
    B=[boulder((0,-.02,.135),(.225,.185,.180),2,nz=nz,p=3.2,yaw=8,tilt=3,amp=.10,nu=80,nv=50)]; big=[((-.29,.02,.13),(.13,.12,.15)),((.27,.04,.12),(.12,.13,.13)),((-.06,.24,.22),(.16,.13,.17)),((.17,.27,.20),(.13,.11,.15)),((-.27,.24,.15),(.12,.11,.14)),((.42,.19,.10),(.12,.11,.12)),((-.47,.15,.06),(.12,.10,.09)),((.0,-.24,.05),(.13,.08,.07)),((-.19,-.19,.06),(.11,.09,.09)),((.20,-.17,.06),(.11,.09,.09)),((.52,.36,.08),(.11,.10,.10)),((-.60,.32,.05),(.08,.08,.08)),((-.42,.36,.10),(.10,.10,.10)),((.36,-.08,.05),(.09,.08,.07)),((-.38,-.10,.05),(.09,.08,.07)),((.06,.40,.27),(.11,.09,.09)),((-.16,.40,.22),(.10,.09,.10)),((.62,.10,.02),(.07,.06,.05)),((-.58,-.02,.02),(.07,.06,.05))]
    for i,(c,r) in enumerate(big): B.append(boulder(c,r,i+5,nz=nz,p=2.9,amp=.13,tilt=16,nu=60,nv=40))
    for i in range(46):
        t=rg.uniform(0,2*np.pi); q=rg.uniform(.75,1.12); r=rg.uniform(.028,.058); cx,cy=.02+.46*q*math.cos(t),.08+.32*q*math.sin(t); B.append(boulder((cx,cy,.020+.04*rg.random()),(r*1.2,r,r*.85),i+50,nz=nz,p=2.8,amp=.14,nu=28,nv=18))
    V,T=solid([slab(X,Y,H)]+B,zc=.012,vox=.0058,close=.003); N=vnormals(smoothv(V,T,4),T); x,y,z=V.T; n1=nz.fbm(V,6,3); ck=np.zeros(len(V))
    for d,o,wd in ((A(1,.15,.08),-.11,.006),(A(1,-.1,-.05),.085,.006),(A(.05,.2,1),.17,.005),(A(-.1,1,.3),.05,.006)): d=d/np.linalg.norm(d); s=(V-A(0,-.02,.135))@d-o+.010*nz.fbm(V,9,2); ck=np.maximum(ck,np.exp(-(s/wd)**2)*(np.linalg.norm((V-A(0,-.02,.135))/A(.25,.21,.20),axis=1)<1.05)*SM(.272-z,0,.02))
    fo=np.clip(SM(y,.20,.36)*SM(n1+.6*(y-.38),.0,.18)*SM(N[:,2],.35,.7)*(z>.09),0,1); bm=nz.fbm(V,14,4); f2=nz.fbm(V,60,3); V1,sh,cid=forest(V,T,SM(fo,.4,.8),.016,.034,7,up=1.1); V2=V1+N*((1-fo)*(.0070*bm+.0022*f2)-.011*ck)[:,None]
    R=np.outer(1+.42*bm+.38*f2,A(.58,.385,.225)); k=.50*SM(nz.fbm(V+5,5,3),.05,.32)[:,None]; R=R*(1-k)+A(.40,.355,.30)*k; k=.5*SM(nz.fbm(V*A(1,1,.2)+2,18,3),.18,.42)[:,None]*SM(-N[:,2],-.6,-.1)[:,None]; R=R*(1-k)+A(.20,.12,.07)*k; R=R*(1-.75*ck)[:,None]; wt=(1-SM(z+.012*nz(V,16),.045,.078))[:,None]; R=R*(1-wt)+A(.125,.085,.055)*wt
    c1,c2,c3=A(.030,.055,.014),A(.070,.115,.022),A(.150,.190,.045); u=cid[:,None]; gr=np.where(u<.62,c1+(c2-c1)*u/.62,c2+(c3-c2)*(u-.62)/.38)*(.30+.82*sh)[:,None]; m=SM(fo,.4,.8)[:,None]; C=R*(1-m)+gr*m
    g.add(V2,T,6000); g.done('cuc_dong',(1,1,1),0,.88,C=np.clip(C,.01,.9).astype(np.float32),ao=.85,ext=.03,size=show(1024))
if __name__=='__main__':
    for n in sys.argv[1:]: clear(); globals()[n]()
