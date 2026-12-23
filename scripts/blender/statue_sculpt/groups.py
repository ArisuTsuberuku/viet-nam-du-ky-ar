"""Ghép nhân vật thành cụm tượng, giảm lưới, nướng normal/AO, xuất tượng nhẹ (.glb) để dựng cảnh."""
from paths import HI, OUT, REPO, WORK
from vnkit import *
import json,os,sys
HI,OUT=str(HI)+'/',str(OUT)+'/'
def rockV(c,r,seed=1,amp=.22,nu=60,nv=36,R=None):
    """tảng đá góc cạnh"""
    v,f=ellipsoid(A(0,0,0),A(1,1,1),nu=nu,nv=nv); g=np.random.default_rng(seed); D=g.normal(size=(26,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); h=.72+.28*g.random(26); s=(h[None]/np.maximum(v@D.T,.12)).min(1); v=v*np.minimum(s,1.25)[:,None]; v+=v*amp*.18*np.sin(v@A(9,7,8)+seed)[:,None]
    v=v*A(*r); return (v if R is None else v@R.T)+A(*c),f
HEADS=json.load(open(os.path.join(HI,'heads.json'))) if os.path.exists(os.path.join(HI,'heads.json')) else {}
class G:
    def __init__(s): s.hi=[];s.low=[];s.heads=[]
    def add(s,V,T,n,lowmesh=None): s.hi.append((V,T)); s.low.append(lowmesh or (V,T,n))
    def fig(s,name,n,pos=(0,0,0),yaw=0,sc=1.):
        d=np.load(HI+name+'.npz'); R=rot([0,0,1],yaw); tf=lambda v:(np.asarray(v,float)*sc)@R.T+A(*pos); V=tf(d['V']); s.add(V,d['T'].astype(int),n); hc=HEADS.get(name); hc=tf(hc) if hc is not None else A(*(V[V[:,2]>V[:,2].max()-.22*sc].mean(0)[:2]),V[:,2].max()-{'tn_ba':.30,'dn_ba':.22}.get(name,.13)*sc); s.heads.append((hc,.155*sc)); return {k:tf(d[k]) for k in d.files if k not in 'VTC'},(d['C'] if 'C' in d.files else None)
    def part(s,p,n,vox=None):
        V,T=p if vox is None else fuse([p],vox=vox); s.add(V,T,n)
    def done(s,name,color,metal,rough,tint=None,C=None,ext=.03,size=512,ao=.75):
        V,T=cat(*s.hi); lows=[]
        for i,(v,t,n) in enumerate(s.low): o=decimate(v,t,n,f'l{i}',s.heads) if n<len(t) else bigmesh(f'l{i}',v,t); lows.append(o)
        P=[from_obj(o) for o in lows]; [kill(o) for o in lows]; low=bigmesh(name,*cat(*P)); 
        # bỏ mặt suy biến
        bm=bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(low.data); bm.free()
        m=bake_statue(low,V,T,'MAT_HD_STATUE_'+name.upper(),color,size=size,metal=metal,rough=rough,tint=tint,vcol=C,ext=ext,heads=s.heads,samples=20,ao_strength=ao)
        act(low); bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',export_format='GLB',use_selection=True,export_image_format='WEBP',export_image_quality=90,export_tangents=False,export_attributes=False,export_vertex_color='NONE')
        s.meta=dict(tris=len(low.data.polygons),min=V.min(0).round(3).tolist(),max=V.max(0).round(3).tolist()); LOG(name,s.meta,os.path.getsize(OUT+name+'.glb')//1024,'KB')
        c=(V.min(0)+V.max(0))/2; sz=max(np.ptp(V[:,2]),np.ptp(V[:,0]))*1.08; render(f'{WORK}/g_{name}.jpg',tuple(c),sz,views=((0,5),(-35,12),(40,12),(180,8)),res=int(os.environ.get('RES',900)),cols=2,samples=int(os.environ.get('SPP',16)))
        return s.meta
def footrocks(g,idx,seed=3,r=.26,up=.0):
    """mỏm đá đỡ dưới từng bàn chân thấp của các nhân vật để không bị hẫng"""
    P=[]
    for i in idx:
        V=g.hi[i][0]; z0=V[:,2].min(); L=V[V[:,2]<z0+.34]; c=L[:,:2].mean(0); ax=np.linalg.svd(L[:,:2]-c,full_matrices=False)[2][0]; t=(L[:,:2]-c)@ax
        for sgn in(-1,1):
            q=L[t*sgn>0]
            if len(q)<30: continue
            z=q[:,2].min(); f=q[q[:,2]<z+.025].mean(0)
            if z>z0+.24: continue
            seed+=1; P.append(rockV((f[0],f[1]-.02,z-.13+up),(r,r*.95,.145),seed,amp=.10))
    return P
def nghe_an_l2(): g=G(); g.fig('nghe_an',4600); g.done('nghe_an_l2',(.62,.60,.55),0,.82,tint=((.25,.24,.21),.45))
def hair(V,T,hc,turn,nod,nz,h=.0035):
    """chải tóc lên khối đầu: tóc vuốt ra sau, trán cao; trả về đỉnh mới và mặt nạ tóc (0..1)"""
    R=rot([0,0,1],turn)@rot([1,0,0],nod); m=np.linalg.norm(V-hc,axis=1)<.19; p=(V-hc)@R; q=p[m]; x0,x1=q[:,0].min(),q[:,0].max(); top=q[:,2].max(); y0,y1=np.percentile(q[q[:,2]>top-.09][:,1],(1,99)); u=(p[:,0]-(x0+x1)/2)/((x1-x0)/2); w=(p[:,1]-y0)/(y1-y0); z=top-p[:,2]
    S=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); wob=.03*nz(p,30)
    line=.20+.16*np.clip(np.abs(u)-.25,0,.5)/.5+wob                      # chân tóc: giữa trán thấp hơn hai thái dương
    k=S(w,line,line+.10)*S(-z,-(.075+.105*S(w,.45,.75)+wob*.3),-(.060+.095*S(w,.45,.75)))*m
    N=vnormals(V,T); st=np.sin(p[:,0]*620+6*nz(p,14)+p[:,2]*160)*.5+.5*np.sin(p[:,0]*1050+9*nz(p,9)); return V+N*(k*(h+.0011*st))[:,None],k*(.80+.20*st)
def scroll(c,r,yaw=0.,thick=.55,flip=1,turns=1.6,ph=0.,d=.17,oval=1.):
    """khối mây/sóng tạc: bướu tròn dẹt có rãnh xoắn ốc khắc trên mặt, quay mặt về hướng yaw (độ, 0 = phía trước)"""
    v,f=ellipsoid(A(0,0,0),A(1,1,1),nu=110,nv=70); x,z=v[:,0]*flip,v[:,2]; q=np.hypot(x,z); a=(np.arctan2(z,x)+ph)/(2*np.pi)
    k=q*turns-a; e=np.abs(k-np.round(k)); g=np.exp(-(e/.13)**2)*np.clip((q-.12)/.15,0,1)*np.clip((.97-q)/.12,0,1); v=v*(1-d*g)[:,None]
    return (v*A(r,r*thick,r*oval))@rot([0,0,1],yaw).T+A(*c),f
def phu_tho_l2():
    """tượng Bác trên đồi Ông Tượng theo ảnh thật: cuộn sóng tạc sau chân, bệ đá hộc đẽo lệch, nước chảy xoè ra phía trước"""
    g=G(); g.fig('hoa_binh',4000); nz=Noise3(8); V,T=g.hi[0]; V,hk=hair(V,T,g.heads[0][0],-8,15,nz); g.hi[0]=(V,T); rg=np.random.default_rng(5); SS=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    P=[ellipsoid(A(0,.20,.08),A(.27,.12,.20),nu=48,nv=30)]
    for x,y,z,r,yw,f,ph in ((-.245,.12,.115,.145,-68,1,0),(-.215,.17,.315,.125,-60,1,1.2),(-.10,.21,.50,.125,-30,1,2.),(.245,.13,.11,.14,66,-1,0),(.215,.16,.30,.125,58,-1,1.),(.07,.23,.38,.15,178,1,0),(-.10,.24,.20,.16,184,-1,1.),(.12,.25,.14,.14,176,1,2.)): P.append(scroll((x,y,z),r,yw,flip=f,ph=ph))
    V,T=fuse(P,vox=.0065,close=.004); V=V+vnormals(V,T)*(.003*nz.fbm(V,18,3))[:,None]; g.part((V,T),850)
    # bệ đá: khối vuông vức đẽo lệch bằng các mặt cắt phẳng
    BV,BT=loft([(-.66,-.33,.325),(-.40,-.32,.312),(-.12,-.312,.302),(-.04,-.325,.315),(.004,-.318,.31),(.024,-.29,.285)],[(-.66,.36),(-.40,.345),(-.12,.335),(-.04,.355),(.004,.345),(.024,.31)],cy=.0,n=190,m=100,p=7.)
    for n,d in (((-1,-1,.15),.435),((1,-1,.1),.45),((-1,1,.1),.44),((1,1,.2),.45),((-.5,-1,-.10),.415),((.55,-1,-.08),.425),((0,-1,.75),.345),((-1,.2,.7),.335),((1,-.2,.8),.325),((.2,1,.7),.365),((-1,.35,-.06),.385),((1,.4,-.05),.395)): n=nrm(A(*n)); d=d-.01; BV=BV-n*np.maximum(BV@n-d,0)[:,None]*.92
    # dải nước chạy chéo từ lưng xuống chân bệ ở hai mặt bên
    line=-.30-.30*np.clip((.36-BV[:,1])/.72,0,1); sd=SS(np.abs(BV[:,0]),.24,.30)*SS(line-BV[:,2],-.015,.02); rp=.5+.5*np.sin((line-BV[:,2])*78+2.2*nz(BV,5)); BV[:,0]+=np.sign(BV[:,0])*sd*(.034+.020*rp)
    # khối nước đổ ra trước: một khối liền, mặt có gờ chảy và ba lớp sóng gối nhau
    WV,WT=loft([(-.66,-.41,.41),(-.55,-.385,.385),(-.42,-.345,.35),(-.30,-.29,.30),(-.20,-.20,.23)],[(-.66,.34),(-.55,.29),(-.42,.20),(-.30,.11),(-.20,.04)],n=230,m=110,p=2.5)
    WV[:,1]+=np.interp(WV[:,2],[-.66,-.55,-.42,-.30,-.20],[-.30,-.305,-.305,-.30,-.295]); q=np.clip((-.20-WV[:,2])/.46,0,1); fr=np.clip((-WV[:,1]-.34)/.05,0,1); N=vnormals(WV,WT)
    wx=WV[:,0]/(.45+.55*q); mean=wx*26+2.4*nz(WV,3.5)+1.5*np.sin(q*7+wx*5); ridge=1-np.abs(np.sin(mean)); s_=q*2.6+.30*np.sin(wx*16)+.35*nz(WV+3,4); lip=(s_%1.)**1.7
    WV=WV+N*(fr*(.020*ridge+.026*lip-.022))[:,None]
    V,T=fuse([(BV,BT),(WV,WT)],vox=.0062,close=.004,smooth=1); N=vnormals(smoothv(V,T,4),T); st=np.where((V[:,1]<-.37)&(V[:,2]<-.2),.35,1.)
    V=V+N*(st*(.011*nz.fbm(V,5,4)+.0035*nz.fbm(V,24,3)))[:,None]; T=T[(V[:,2]>-.645)[T].any(1)]; g.part((V,T),1250)
    C=np.concatenate([np.outer(1-.42*np.clip(hk,0,1),A(.55,.53,.49))]+[np.tile(A(.55,.53,.49),(len(v),1)) for v,_ in g.hi[1:]]).astype(np.float32)
    g.done('phu_tho_l2',(1,1,1),0,.84,C=C,tint=((.22,.205,.175),.50),size=768)
def gia_lai_l2(): g=G(); g.fig('gl_qt',5200); g.done('gia_lai_l2',(.36,.22,.10),.6,.42,tint=((.06,.05,.035),.6))
def da_nang_l2(): g=G(); _,C=g.fig('dn_ba',5600); g.done('da_nang_l2',(1,1,1),0,.62,C=C)
def tay_ninh_l3(): g=G(); _,C=g.fig('tn_ba',5200); g.done('tay_ninh_l3',(1,1,1),.5,.42,C=C)
def lai_chau_l3():
    g=G(); g.fig('lc_officer',1150,(-1.42,.10,0),22); g.fig('lc_woman',1450,(-.98,-.22,0),14); g.fig('lc_mong',1100,(-.50,.02,0),14,.93); g.fig('lc_girl',1100,(-.16,-.16,0),6,.92); g.fig('lc_uncle',2000,(.32,.05,.04),0,1.10); g.fig('lc_man',1400,(.98,.04,.0),-4,1.03)
    g.done('lai_chau_l3',(.60,.65,.67),0,.85,tint=((.16,.18,.19),.55),size=768)
def hai_phong_l3():
    g=G(); g.fig('bd_le',2000,(-1.45,0,0),14,.95); m,_=g.fig('bd_ngo',2300,(0,0,0),4,.98)
    V=g.hi[-1][0]; q=V[(V[:,0]<-.12)]; z=q[:,2].min(); f=q[q[:,2]<z+.03].mean(0); g.part(rockV((f[0],f[1]+.05,z*.45),(.20,.27,max(.06,z*.58)),4),420)
    g.fig('bd_tran',2500,(1.55,-.05,0),-8,1.22); g.done('hai_phong_l3',(.56,.36,.09),.62,.40,tint=((.16,.09,.02),.6),size=768)
def quang_ngai_l3():
    g=G(); g.fig('hs_left',1900,(-.44,.12,.0),4); m,_=g.fig('hs_mid',2300,(.02,-.22,.14),-2,1.03); g.fig('hs_right',2000,(.62,.12,.0),0,1.03); h=m['gL']; print('tay trái giữa',h)
    g.part(rockV((.02,-.20,.02),(.42,.36,.15),7),380)
    g.part(cat(box(A(h[0]+.02,h[1]-.02,h[2]/2-.03),A(.34,.09,h[2]-.02)),box(A(h[0]+.02,h[1]-.02,.03),A(.42,.16,.10))),40)
    g.done('quang_ngai_l3',(.50,.43,.33),0,.86,tint=((.20,.17,.12),.55),size=768); json.dump(dict(hand=h.tolist()),open(OUT+'quang_ngai_l3.json','w'))
def dien_bien_l3():
    g=G(); a,_=g.fig('db_a',1700,(-.46,.0,.10),12); b,_=g.fig('db_b',1800,(.30,-.12,.10),-6); g.fig('db_c',1500,(-.02,.46,.10),190); c=np.load(HI+'db_child.npz'); ch=c['pel']*.92
    V=g.hi[0][0]; s=A(a['gR'][0]*.45+(-.46-.20)*.55,a['gR'][1]*.35,1.60); p=s-rot([0,0,1],14)@ch; g.fig('db_child',900,tuple(p),14,.92)
    lo,hi=b['gR'],b['gL']; d=nrm(hi-lo); print('cán cờ',lo,hi,d); P0=lo-d*.42; P1=hi+d*1.02; g.part(tube([P0,P1],[.030,.026],12),60)
    # cờ đồng lớn: bám nửa trên của cán, bay sang trái ảnh phía sau đầu, cuộn sóng rồi rủ xuống em bé
    O=hi+d*.12; n1=84;n2=34; F=[]
    for j in range(n2):
        v=j/(n2-1)
        for i in range(n1):
            u=i/(n1-1); L=1.55; w=.95*(1-.42*u); base=O+d*(v*w+.02*u); x=-L*u*(1-.06*v); y=.10*min(1,u*5)+.34*math.sin(min(1,u*1.3)*math.pi*.5)+.10*math.sin(u*9.5+2.2*v)*min(1,u*4)+.05*math.sin(u*19-3*v)*u; zz=-.62*u*u+.10*math.sin(u*7+1.0+1.5*v)*min(1,u*3)+(-.10*u)*(v)
            F.append(base+A(x-d[0]*0,y,zz))
    F=np.array(F); f=tri(np.array([(j*n1+i,j*n1+i+1,(j+1)*n1+i+1,(j+1)*n1+i) for j in range(n2-1) for i in range(n1-1)])); g.part(fuse([shell(F,f,.035)],vox=.010),900)
    g.part(fuse([rockV((-.05,.12,-.02),(1.05,.62,.17),3),rockV((-.7,.1,0),(.42,.40,.14),5),rockV((.62,.05,0),(.45,.42,.14),8)]+footrocks(g,(0,1,2)),vox=.016),520)
    g.done('dien_bien_l3',(.40,.25,.11),.6,.42,tint=((.08,.055,.03),.6),size=768)
def dong_nai_l2():
    g=G(); g.fig('dx_mid',2100,(.0,.05,.42),0,1.08); g.fig('dx_left',1700,(-.66,-.10,.05),-14); g.fig('dx_right',1600,(.74,-.12,.05),12)
    r=[rockV((0,.12,.18),(.62,.42,.34),2),rockV((-.7,.1,.0),(.55,.40,.16),4),rockV((.74,.1,.0),(.50,.42,.16),6)]+footrocks(g,(0,1,2),r=.24); g.part(fuse(r,vox=.016),620)
    # mảng lửa / lá cuộn sau lưng
    fl=[]; rg=np.random.default_rng(3)
    for k,(x,h,w,ph) in enumerate(((-.62,1.55,.20,0),(-.30,2.05,.24,1.),(.02,2.55,.26,2.),(.34,2.25,.22,3.2),(.66,1.6,.20,4.))):
        t=np.linspace(0,1,22); pts=[A(x*(1-.55*q)+.11*math.sin(q*6+ph)*q,.46+.05*math.sin(q*5+ph),.35+(h-.35)*q) for q in t]; fl.append(tube(pts,w*np.sin(np.clip(1-t,0,1)**.8*np.pi*.5)*(1+.16*np.sin(t*17+ph))+.004,20,flat=.42,up=A(1,0,0)))
        for s in(-1,1): b=pts[9]; fl.append(tube([b,b+A(s*.16,-.05,.14),b+A(s*.20,-.06,.34),b+A(s*.13,-.05,.52)],[.09,.085,.055,.008],14,flat=.45,up=A(0,1,0)))
    g.part(fuse(fl,vox=.010),900); g.done('dong_nai_l2',(.64,.59,.50),0,.84,tint=((.27,.24,.19),.5),size=768)
class Noise3:
    """nhiễu giá trị 3 chiều trơn, dùng tạo vân đá"""
    def __init__(s,seed,n=24): s.g=np.random.default_rng(seed).random((n,n,n)); s.n=n
    def __call__(s,P,f):
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.g,(np.asarray(P)*f+7.3).T,order=1 if len(P)>8e5 else 3,mode='grid-wrap')*2-1
    def fbm(s,P,f,o=4,ridge=False):
        r=0;a=1.;t=0
        for k in range(o): v=s(P+k*3.17,f*2**k); r=r+a*((1-2*np.abs(v)) if ridge else v); t+=a; a*=.5
        return r/t
def loft(sec,dep,cy=0.,n=96,m=80,p=2.4):
    """khối thân theo đường viền trái/phải đo trên ảnh: sec=[(z,x_trái,x_phải)], dep=[(z,nửa bề dày)]"""
    sec=np.array(sorted(sec)); dep=np.array(sorted(dep)); Z=np.linspace(sec[0,0],sec[-1,0],m); a=np.linspace(0,2*np.pi,n,endpoint=False); c,sn=np.cos(a),np.sin(a); e=2/p; V=[]
    for z in Z: l,r=np.interp(z,sec[:,0],sec[:,1]),np.interp(z,sec[:,0],sec[:,2]); d=np.interp(z,dep[:,0],dep[:,1]); V.append(np.c_[(l+r)/2+(r-l)/2*np.sign(c)*np.abs(c)**e,cy+d*np.sign(sn)*np.abs(sn)**e,np.full(n,z)])
    V=np.concatenate(V+[[V[0].mean(0)],[V[-1].mean(0)]]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]; T=[tuple(t) for t in tri(np.array(F))]; b=(m-1)*n
    T+=[(m*n,(j+1)%n,j) for j in range(n)]+[(m*n+1,b+j,b+(j+1)%n) for j in range(n)]; return V,np.array(T)
def stones(V,T,spacing,crack,flat,rng,nz,tilt=.22,aniso=1.9):
    """ghép mặt khối thành từng phiến đá: mỗi phiến gần phẳng, xoay lệch, có mạch lõm. spacing/crack/flat là mảng theo đỉnh."""
    N=vnormals(smoothv(V,T,14),T); order=rng.permutation(len(V))[:9000]; S=[]
    P=V[order]; R=spacing[order]; keep=np.zeros(len(P),bool); tr=cKDTree(P); dead=np.zeros(len(P),bool)
    for i in range(len(P)):
        if dead[i]: continue
        keep[i]=True; dead[tr.query_ball_point(P[i],R[i])]=True
    sd=order[keep]; C=V[sd]; Ns=N[sd]; k=len(sd); up=A(0,0,1)
    ax=np.cross(Ns,up); ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-9; ay=np.cross(Ns,ax); th=np.radians(rng.normal(55,28,k)); L=ax*np.cos(th)[:,None]+ay*np.sin(th)[:,None]
    st=1+(aniso-1)*rng.random(k); w=rng.uniform(.85,1.2,k)
    warp=V+.018*np.c_[nz(V,9),nz(V+5,9),nz(V+9,9)]
    d,ix=cKDTree(C).query(warp,k=10); D=warp[:,None]-C[ix]; al=(D*L[ix]).sum(2); dd=np.sqrt(np.maximum((D**2).sum(2)-al**2*(1-1/st[ix]**2),0))/w[ix]
    o=np.argsort(dd,1); r=np.arange(len(V)); d1,d2=dd[r,o[:,0]],dd[r,o[:,1]]; own=ix[r,o[:,0]]; e=d2-d1
    n=Ns+rng.normal(size=(k,3))*tilt; n/=np.linalg.norm(n,axis=1,keepdims=True); off=rng.normal(size=k)*.10*spacing[sd]
    h=-((V-C[own])*n[own]).sum(1)/np.maximum((N*n[own]).sum(1),.45); lim=.30*spacing; h=np.clip(h,-lim,lim)*flat+off[own]*flat
    jw=.009+.011*(nz(V,14)+1); ck=np.exp(-(e/jw)**2)*crack
    return N,h,ck,own,k
def lang_son_l2():
    """đá Nàng Tô Thị theo 9 ảnh thật nhiều góc: đầu là khối đá rời có chỏm sẫm, ngực là một phiến lớn, con ở vai phải (ảnh), váy xoè về bên trái ghép bằng nhiều phiến đá"""
    g=G(); r=np.random.default_rng(12); nz=Noise3(5); k=2/517; X=lambda x:(x-1200)*k; Z=lambda y:(520-y)*k; S=lambda L:[(Z(y),X(a),X(b)) for y,a,b in L]
    skirt=loft(S([(535,1050,1288),(500,1055,1284),(450,1062,1291),(400,1072,1291),(350,1085,1278),(300,1097,1280),(270,1110,1288),(250,1128,1297),(232,1146,1294),(214,1162,1286),(196,1176,1268),(180,1186,1250)]),[(-.06,.37),(.3,.33),(.7,.27),(1.0,.23),(1.15,.21),(1.25,.17),(1.32,.12)])
    torso=loft(S([(225,1158,1244),(195,1166,1238),(170,1158,1236),(145,1144,1240),(122,1143,1238),(110,1150,1234),(100,1164,1232),(88,1170,1232)]),[(1.1,.18),(1.4,.175),(1.55,.16),(1.62,.135),(1.70,.12)],cy=-.01)
    child=loft(S([(235,1236,1296),(205,1236,1295),(180,1238,1290),(150,1240,1288),(130,1244,1282),(118,1248,1274)]),[(1.1,.15),(1.3,.145),(1.45,.13),(1.56,.10)],cy=-.03)
    E=lambda x,y,rx,rz,ry,cy=0.,Rm=None:ellipsoid(A(X(x),cy,Z(y)),A(rx*k,ry,rz*k),R=Rm,nu=48,nv=30)
    P=[skirt,torso,child,E(1262,100,27,29,.105,-.05),E(1202,54,38,45,.150,-.005),E(1190,66,30,30,.125,-.045),E(1212,17,25,13,.10,.02),E(1292,236,9,30,.09,.0),E(1240,165,16,62,.085,-.02),E(1238,112,16,22,.07,-.02)]  # hai khối cuối lấp khe giữa mẹ và con
    # đá gốc nhô quanh chân và mỏm đá bên cạnh
    P.append(loft([(-.80,-.98,.86),(-.45,-.92,.80),(-.20,-.80,.70),(-.06,-.66,.56),(.03,-.50,.44)],[(-.80,.80),(-.45,.74),(-.20,.62),(-.06,.50),(.03,.38)],p=2.8,n=140,m=60))
    for x,y,z,a,b,c in ((-.70,.04,-.05,.17,.22,.30),(-.52,-.30,-.10,.20,.18,.20),(.56,.06,-.05,.15,.20,.22),(.46,-.30,-.10,.18,.18,.18),(.34,.40,-.10,.24,.18,.20),(-.34,.42,-.08,.24,.18,.24),(-.90,-.05,-.30,.16,.24,.34)): P.append(rockV(A(x,y,z),(a,b,c),int(r.integers(1e6)),amp=.10,nu=40,nv=26,R=rot(r.normal(size=3),r.uniform(0,25))))
    V,T=fuse(P,vox=.0072,close=.010); z=V[:,2]; SS=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    fig=SS(z,.02,.10)*((np.abs(V[:,0]+.12)<.60)); head=((z>Z(100))&(V[:,0]<X(1229)))|(z>Z(76)); chest=(V[:,0]<X(1239))&(z>Z(203))&~head; baby=(V[:,0]>=X(1232))&(z>Z(215))&~head; low=z<.03
    smooth=lambda m,a,b:np.where(m,a,b)
    sp=np.clip(.118*(1+1.7*nz.fbm(V,3.2,2)),.066,.23); sp[chest]=.44; sp[head]=.13; sp[baby]=.12; sp[low]=.24
    ck_=np.clip(.80+.5*nz.fbm(V+2,5,2),.3,1.); ck_[chest]=.45; ck_[head]=.35; ck_[baby]=.7; ck_[low]=.18
    fl=np.full(len(V),.95); fl[chest]=.12; fl[head]=.30; fl[baby]=.30; fl[low]=.55
    N,h,ck,own,n=stones(V,T,sp,ck_,fl,r,nz,tilt=.28,aniso=3.0); LOG('phiến đá',n)
    karst=nz.fbm(V*A(1,1,.45),6,5,ridge=True); fine=nz.fbm(V,26,3); pit=np.clip(nz.fbm(V,13,3)-.18,0,1)
    V2=V+N*(h-.022*ck+.018*karst*smooth(low,3.0,1.)+.0045*fine-.026*pit*smooth(low,1.,.35))[:,None]
    tone=np.random.default_rng(3).uniform(.17,.44,n)[own]; tone=tone*(1+.28*fine+.22*karst)-.42*pit
    stain=SS(nz.fbm(V*A(1,1,.35),4.5,3),.05,.45); tone=tone*(1-.55*stain); cap=SS(z,Z(36),Z(24)); tone=tone*(1-.62*cap); tone=np.where(low,tone*.92,tone); tone=tone*np.where(head,.62+.55*SS(nz.fbm(V+4,5.5,2),.0,.35),1.)
    warm=np.clip(stain*.6+ck,0,1)[:,None]; C=tone[:,None]*(A(1,1.0,.985)*(1-warm)+A(1.04,.96,.86)*warm); ckc=np.clip(ck*1.5,0,.90)[:,None]; C=C*(1-ckc)+A(.075,.062,.046)*ckc; C=np.where(low[:,None],C*A(.94,.98,1.04),C)
    k_=~((V2[:,2]<-.74)); T=T[k_[T].any(1)]; g.add(V2,T,4500); g.heads.append((A(X(1205),0,Z(60)),.24)); g.done('lang_son_l2',(1,1,1),0,.92,C=np.clip(C,.03,.86).astype(np.float32),ao=.85,ext=.055,size=int(os.environ.get('LS_SIZE',512)))
SM=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def polyd(P,L):
    """khoảng cách từ các điểm (x,z) tới đường gấp khúc L: dùng để khắc khe nứt đo trên ảnh"""
    d=np.full(len(P),9.); L=np.array(L,float)
    for a,b in zip(L,L[1:]): t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*(b-a),axis=1))
    return d
def karst(V,T,nz,amp=1.,flute=9.,cell=.11,seed=2):
    """vân đá vôi: phiến đứng góc cạnh, rãnh nước chảy dọc sắc nét, hốc nhỏ. Trả về đỉnh mới, độ gồ, độ sẫm của khe (0..1)"""
    N=vnormals(smoothv(V,T,6),T); st=1-np.clip(np.abs(N[:,2])*1.3-.35,0,1); w=V+.022*np.c_[nz(V,7),nz(V+3,7),nz(V+7,7)]; rg=np.random.default_rng(seed)
    # phiến đá: ô Voronoi kéo dài theo chiều đứng, mỗi ô một độ nhô và độ nghiêng riêng
    S=A(1,1,.36); Q=w*S; o=rg.permutation(len(Q)); sd=Q[o[:min(len(o),int(len(o)*0+max(24,np.ptp(Q[:,0])*np.ptp(Q[:,2])/cell**2*5)))]]; d,ix=cKDTree(sd).query(Q,k=2); own=ix[:,0]; tl=rg.normal(size=(len(sd),3))*.30; pl=(rg.normal(size=len(sd))*.13*cell)[own]+((Q-sd[own])*tl[own]).sum(1); pl=np.clip(pl,-.3*cell,.3*cell); jc=np.exp(-((d[:,1]-d[:,0])/(.10*cell))**2)
    f1=nz.fbm(w*A(1,1,.13),flute,2); f2=nz.fbm(w*A(1,1,.16)+2,flute*2.3,2); g1=np.exp(-(f1/.060)**2)*st; g2=np.exp(-(f2/.10)**2)*st; big=nz.fbm(w*A(1,1,.8),3.4,2); fn=nz.fbm(V*A(1,1,.5),34,3); pit=np.clip(nz.fbm(V*A(1,1,.5),17,2)-.30,0,1)
    dk=np.clip(.75*g1+.40*g2+.45*jc+1.2*pit,0,1); return V+N*(np.asarray(amp)*(.016*big+pl-.020*g1-.009*g2-.010*jc+.0045*fn-.03*pit))[:,None],.8*fn+.5*f1+4*pl,dk
def islet(c,rx,ry,h,seed,nz,peaks=3,vox=.012,green=0.):
    """đảo đá vôi Hạ Long phía xa: vách dựng đứng, đỉnh tròn phủ cây; trả về lưới và màu"""
    g=np.random.default_rng(seed); P=[]
    for k in range(peaks):
        u=(k+.5)/peaks*2-1; hh=h*(1. if k==seed%peaks else g.uniform(.58,.86)); r=rx/peaks*g.uniform(1.15,1.45); x=u*rx*.62; d=ry*g.uniform(.75,1.); y=g.uniform(-.2,.2)*ry
        P.append(loft([(-.03,x-r*.92,x+r*.92),(.03,x-r*.90,x+r*.90),(.07,x-r,x+r),(hh*.55,x-r*.90,x+r*.88),(hh*.82,x-r*.66,x+r*.62),(hh*.95,x-r*.36,x+r*.36),(hh,x-r*.1,x+r*.1)],[(-.03,d*.92),(.03,d*.9),(.07,d),(hh*.55,d*.85),(hh*.82,d*.6),(hh*.95,d*.32),(hh,d*.08)],cy=y,n=70,m=50,p=2.6))
    V,T=fuse(P,vox=vox,close=.012); V0=V; V,f,pit=karst(V+A(*c),T,nz,1.2 if not green else 2.6*h,6. if not green else 14.,.13 if not green else .35*h,seed); N=vnormals(smoothv(V,T,3),T); gr=np.clip(SM(N[:,2],.10,.45)+.95*SM(nz.fbm(V*A(1,1,.5),5,3),.0,.25)*SM(V[:,2],.05,.12)+green,0,1); lf=nz.fbm(V,22,3)
    V=V+N*(gr*(.012+.020*lf))[:,None]; rock=np.outer(.27*(1+.35*f)*(1-.65*pit),A(1,.97,.88)); wet=SM(-V[:,2],-.055,-.02)[:,None]; rock=rock*(1-wet)+A(.10,.085,.06)*wet
    return V,T,np.clip(rock*(1-gr[:,None])+np.outer(1+.9*lf,A(.040,.078,.020))*gr[:,None],.012,.8)
def quang_ninh_l3():
    """hòn Trống Mái đo đường viền theo ảnh chụp chính diện (1600x960): hòn Trống bên trái, hòn Mái bên phải; vài đảo đá phía xa"""
    g=G(); nz=Noise3(11); k=1/775; X=lambda x:(x-780+15*(x>780))*k; Z=lambda y:(890-y)*k; S=lambda L:[(Z(y),X(a),X(b)) for y,a,b in L]
    tr=loft(S([(935,300,560),(892,255,600),(850,215,640),(800,160,652),(765,118,672),(748,105,700),(700,112,705),(650,103,705),(612,115,696),(590,165,690),(540,180,685),(500,178,690),(450,212,712),(400,228,712),(350,240,722),(325,262,724),(290,298,727),(250,300,728),(205,318,708),(180,345,655),(162,390,600),(150,440,540)]),[(-.06,.20),(0,.235),(.06,.28),(.15,.35),(.19,.38),(.30,.37),(.36,.34),(.5,.31),(.7,.26),(.85,.20),(.93,.13),(.96,.07)],n=170,m=110,p=2.9)
    beak=ellipsoid(A(X(728),.07,Z(392)),A(50*k,.10,84*k),R=rot([0,1,0],-12),nu=50,nv=34)
    back=loft([(-.06,-.93,-.60),(.10,-1.0,-.55),(.20,-1.02,-.55),(.34,-.96,-.52),(.45,-.86,-.50),(.50,-.74,-.55)],[(-.06,.10),(.10,.15),(.30,.13),(.5,.05)],cy=.27,n=90,m=50)
    ma=loft(S([(940,1000,1225),(898,968,1255),(870,925,1290),(850,896,1320),(820,878,1345),(800,852,1372),(786,846,1430),(767,838,1494),(745,834,1480),(715,826,1470),(690,827,1478),(640,838,1524),(605,848,1508),(575,838,1474),(545,816,1432),(520,818,1400),(490,826,1346),(450,828,1286),(415,826,1232),(400,818,1188),(370,806,1160),(340,797,1112),(300,784,1080),(270,790,1056),(250,806,1036),(200,818,1006),(180,832,994),(165,872,968),(156,915,950)]),[(-.06,.15),(0,.17),(.06,.20),(.14,.25),(.19,.265),(.33,.25),(.5,.215),(.65,.19),(.8,.165),(.9,.115),(.95,.05)],n=190,m=110,p=3.0)
    Vs=[]
    for nm,P,cr,n in (('trong',[tr,beak,back],[([(165,588),(250,625),(330,662),(410,686),(480,684)],.030,.013),([(400,488),(470,560),(560,625),(640,672),(700,742)],.026,.011),([(480,684),(560,700),(640,745)],.022,.010),([(592,180),(602,300),(640,350)],.045,.012),([(410,690),(406,840)],.016,.010),([(250,330),(290,480),(300,600)],.014,.009)],3300),
                      ('mai',[ma],[([(816,412),(895,416)],.045,.012),([(895,416),(880,520),(862,640),(850,760)],.026,.013),([(900,185),(975,280),(1000,360)],.016,.009),([(1150,470),(1200,560),(1240,640),(1340,690)],.016,.008),([(850,700),(1000,690),(1200,700)],.008,.012),([(1150,390),(1290,480),(1420,580)],.012,.010)],2700)):
        V,T=fuse(P,vox=.0066,close=.006); q=np.c_[V[:,0],V[:,2]]+.012*np.c_[nz(V,9),nz(V+4,9)]; N=vnormals(smoothv(V,T,5),T); ck=np.zeros(len(V))
        for L,d,w in cr: e=np.exp(-(polyd(q,[(X(x),Z(y)) for x,y in L])/w)**2)*(.45+.55*(np.abs(N[:,1])>.35)); V=V-N*(d*e)[:,None]; ck=np.maximum(ck,e*min(1,d/.022))
        up=SM(V[:,2],.13,.24); V,f,pit=karst(V,T,nz,.62+.22*SM(V[:,2],.12,.35),10. if nm=='trong' else 7.,.115 if nm=='trong' else .16,3); z=V[:,2]+.034*nz(V,6)
        # màu theo cao độ mực nước: hàu sẫm, đá ướt vàng nâu, dải đá trắng, đá xám phong hoá
        low=1-SM(z,.03,.075); wet=1-SM(z,.14,.19); pale=(1-SM(z,.27,.40+.0))*(1-wet)
        gray=np.outer(.235*(1+.42*f),A(1.02,.97,.88)); cream=np.outer(.56*(1+.26*f),A(1.02,.90,.70)); och=np.outer(.33*(1+.35*f),A(1.08,.82,.50)); oy=np.outer(.115*(1+.8*nz.fbm(V,40,2)),A(1.1,.78,.50))
        st=SM(nz.fbm(V*A(1,1,.18),6,3),.02,.35)[:,None]; sc=.75*SM(-nz.fbm(V*A(1,1,.2)+5,8,3),.12,.45)[:,None]*(1-st); gray=gray*(1-.35*st)*(1-sc)+cream*.62*sc
        C=gray*(1-pale[:,None])+cream*pale[:,None]; C=C*(1-wet[:,None])+och*wet[:,None]; C=C*(1-low[:,None])+oy*low[:,None]; C=C*(1-.80*np.clip(ck*.9+.75*pit*(1-.5*(wet+pale)),0,1))[:,None]
        T=T[(V[:,2]>-.05)[T].any(1)]; g.add(V,T,n); Vs.append(np.clip(C,.012,.85))
    for c,a in (((X(705),-.05,-.005),(.085,.06,.030)),((X(845),.02,-.01),(.034,.026,.032))):
        V,T=rockV(c,a,5,amp=.1,nu=36,nv=22); g.add(V,T,70); Vs.append(np.tile(A(.17,.115,.065),(len(V),1)))
    for c,rx,ry,h,sd,pk,n in (((.58,.82,0),.36,.15,.50,4,3,620),((-.86,.80,0),.24,.14,.36,7,2,420),((.02,.93,0),.15,.08,.25,9,1,200)):
        V,T,C=islet(c,rx,ry,h,sd,nz,pk); T=T[(V[:,2]>-.02)[T].any(1)]; g.add(V,T,n); Vs.append(C)
    g.done('quang_ninh_l3',(1,1,1),0,.93,C=np.concatenate(Vs).astype(np.float32),ao=.8,ext=.05,size=int(os.environ.get('SZ',768)))
def forest(V,T,mask,rmin,rmax,seed,up=.55):
    """rừng nhìn từ xa: phủ các vòm tán lên mặt đất theo ô; trả về đỉnh mới, độ sáng tối trong tán, màu riêng từng cây"""
    g=np.random.default_rng(seed); ids=np.where(mask>.5)[0]; ids=g.permutation(ids)[:26000]; P=V[ids]; R=g.uniform(rmin,rmax,len(P)); tr=cKDTree(P); dead=np.zeros(len(P),bool); keep=[]
    for i in range(len(P)):
        if dead[i]: continue
        keep.append(i); dead[tr.query_ball_point(P[i],R[i]*1.05)]=True
    C,R=P[keep],R[keep]; d,ix=cKDTree(C).query(V,k=4); q=1-(d/R[ix])**2; h=R[ix]*np.sqrt(np.clip(q,0,1)); j=h.argmax(1); r=np.arange(len(V)); h=h[r,j]; own=ix[r,j]; N=vnormals(smoothv(V,T,8),T); D=N+A(0,0,up); D/=np.linalg.norm(D,axis=1,keepdims=True)
    return V+D*(h*mask*.95)[:,None],np.clip(q[r,j],0,1)**.5,g.random(len(C))[own]
def cao_bang_l2():
    """thác Bản Giốc theo 7 ảnh thật: thác chính ba tầng ở giữa và bên phải, thác phụ bên trái, doi rừng nhô ra ở giữa, bãi cát trước doi"""
    g=G(); nz=Noise3(21); SP=.0052; xs=np.arange(-.775,.7751,SP); ys=np.arange(-.60,.6151,SP); X,Y=np.meshgrid(xs,ys,indexing='ij'); P=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]; n1=nz.fbm(P,5,3).reshape(X.shape); n2=nz.fbm(P+3,14,2).reshape(X.shape); x=X+.016*n1; y=Y+.020*n1+.008*n2
    yl=lambda x:-.150-.070*np.exp(-((x-.33)/.10)**2)+.030*np.exp(-((x+.05)/.10)**2)-.020*np.exp(-((x+.24)/.05)**2)     # mép tầng dưới
    n3=nz.fbm(P*A(1,1,1)+8,24,2).reshape(X.shape); drop=lambda d,a,b:(.80*SM(d,-a,b)+.20*SM(d,-a*2.3,-a*.4)); d=y-yl(x)+.010*n3; H=np.full(X.shape,.004); low=(x>-.315)&(x<.475); H=np.where(low,np.maximum(H,(.170+.04*np.clip(d,0,.35)+.007*n2)*drop(d,.024,.012)),H)
    ms=lambda X,Y:np.hypot((X-.135)/.225,(Y-.235)/.225)*(1+.16*np.sin(3*np.arctan2(Y-.235,X-.135)+.6)+.09*np.sin(7*np.arctan2(Y-.235,X-.135))); e=ms(x,y); H=np.maximum(H,.165+(.138+.02*(1-e)+.008*n2)*drop(1-e,.11,.05)*(e<1.35)-(e>=1.35)*.17); kn=np.exp(-(((x-.385)/.055)**2+((y-.215)/.12)**2)); H=np.where(kn>.12,np.maximum(H,.15+.20*np.sqrt(kn)+.02*n1),H)
    f=np.hypot((x-.575)/.155,(y-.255)/.285); H=np.where(f<1.25,np.maximum(H,.330-.245*SM(f,.60,1.22)+.014*n2+.010*n3),H)
    d=y-(.315+.05*np.cos((x+.13)*14)*(x<.10)-.05*SM(x,.10,.35)); H=np.maximum(H,(.425+.05*SM(y,.35,.6)+.012*n1)*(.42+.58*SM(d+.010*n3,-.026,.010))*(d>-.04))
    notch=np.exp(-((x-.27)/.035)**2)*SM(y,.22,.27); H=H-.055*notch*(H>.35)                                   # suối nhỏ tầng trên cùng
    # khối rừng bên trái: hốc thác phụ rồi tới doi nhô ra
    yf=-.075+.055*np.cos((x+.60)*16)*np.exp(-((x+.60)/.14)**4)-.165*SM(x,-.50,-.40); d=y-yf; L=(x<-.300+.03*SM(y,.0,.3)); H=np.where(L,np.maximum(H,drop(d+.012*n3,.026,.010)*(.405+.05*SM(y,.1,.5)+.022*SM(x,-.52,-.42)*SM(-y,-.25,.05)+.012*n1)),H)
    # sườn phải thoải xuống bờ nước
    R=.030+.36*SM(y,-.30,.18)*SM(x,.600,.745)+.22*SM(y,.02,.36)*SM(x,.55,.76)+.055*SM(x,.47,.56)*SM(y,-.27,-.17); H=np.where((x>.47),np.maximum(H,R+.012*n1),H)
    s=np.clip(((y+.20)*(-.42)+0),0,1); sand=np.hypot((x+.405-.12*(y+.20))/(.085+.02*n1),(y+.36)/.215); H=np.maximum(H,.056-.030*sand**2+.004*n2)
    ed=np.minimum(np.minimum(X+.775,.775-X),np.minimum(Y+.60,.615-Y)); H=np.where(ed<SP*.9,np.minimum(H,H),H); H=np.maximum(H,.004)
    nx,ny=X.shape; V=np.concatenate([np.c_[X.ravel(),Y.ravel(),H.ravel()],np.c_[X.ravel(),Y.ravel(),np.full(X.size,-.02)]]); q=np.arange(nx*ny).reshape(nx,ny); F=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); m=nx*ny; rim=np.concatenate([q[:-1,0],q[-1,:-1],q[:0:-1,-1],q[0,:0:-1]]); rn=np.roll(rim,-1)
    T=np.concatenate([tri(F),tri(F[:,::-1]+m),tri(np.c_[rim+m,rn+m,rn,rim])]); V,T=fuse([(V,T)],vox=.0056,close=.002); keep=(V[:,2]>.022)[T].any(1); V,T=compact(V,T[keep])[:2]
    N=vnormals(smoothv(V,T,4),T); X0,Y0,Z0=V.T; steep=1-SM(N[:,2],.45,.72); wall=(np.minimum(np.minimum(X0+.775,.775-X0),np.minimum(Y0+.60,.615-Y0))<.010)
    st=nz.fbm(V*A(1,1,.05),26,2); s2=nz.fbm(V*A(1,1,.08)+4,60,2)
    band=lambda a,b,s=.008:SM(X0,a-s,a+s)*(1-SM(X0,b-s,b+s))
    zl=Z0<.215; w=zl*(Y0<.0)*(band(-.305,-.245)*1.+band(-.195,-.115)*.95+band(-.115,.175)*.80+band(.175,.440)*1.)            # tầng dưới
    e=ms(X0,Y0); w=np.maximum(w,(e<1.30)*(Z0>.150)*(Y0<.29)*(band(-.10,-.045)*.9+band(-.03,.125)*.85+band(.125,.330)*1.))   # tầng giữa
    f=np.hypot((X0-.575)/.155,(Y0-.255)/.285)+.05*nz.fbm(V,14,2); fan=(f<1.35)*(Y0<.30)*(X0>.42)*(X0<.735); w=np.maximum(w,fan*np.clip(band(.44,.560)*.95+band(.592,.705)*.95,0,1)); steep=np.maximum(steep,fan*(f>.6)*.9)
    w=np.maximum(w,(X0>-.300)*(X0<.07)*(Y0>.20)*(Y0<.42)*(Z0>.18)*np.clip(band(-.290,-.210)*.85+band(-.190,-.130)+band(-.115,-.085)*.9+band(-.02,.035),0,1))                       # tầng trên
    w=np.maximum(w,band(.232,.302)*(Y0>.16)*(Y0<.42)*(Z0>.29))
    steep=np.maximum(steep,(np.abs(X0-.267)<.045)*(Y0>.16)*(Y0<.42)*(Z0>.29)*1.); sec=(X0<-.44)*(Y0<.03); w=np.maximum(w,sec*np.clip(band(-.725,-.695)*.9+band(-.655,-.600)+band(-.560,-.480)*.85,0,1)); w=np.where(wall,0,SM(1.15*w+.62*st+.45*s2,.42,.85)*(w>.02))
    fall=np.clip(w,0,1)*steep; e2=np.exp(-((e-1)/.06)**2)
    # mặt nước trên các bậc
    flat=1-steep; shelf=flat*(Z0>.150)*(Z0<.235)*(X0>-.30)*(X0<.46)*(Y0>-.25)*(Y0<.36); top=flat*((e<1.0)*(Z0>.28)*(Y0<.30)+(np.hypot((X0-.575)/.155,(Y0-.255)/.285)<.70)*(Y0<.33)*(Z0>.27)+(np.abs(X0-.267)<.04)*(Y0>.18)*(Y0<.42)*(Z0>.28)); moss=np.maximum(SM(nz.fbm(V+7,11,2),.10,.26)*(1-.9*(e<1.02)*SM(-nz.fbm(V+7,11,2),-.35,-.2)),(np.exp(-(((X0-.385)/.055)**2+((Y0-.215)/.12)**2))>.16)*1.); water=np.clip(shelf+top,0,1)*(1-.95*moss)*~wall
    sandm=flat*(Z0<.075)*(X0<-.22)*(Y0<-.13)*~wall; rk=(1-np.clip(fall+water,0,1))
    fo=rk*(1-sandm)*np.where(shelf+top>.3,0.,1.)*np.where((steep>.5)&(Z0<.40)&(X0>-.30)&(X0<.46),SM(nz.fbm(V+9,7,2),.10,.3)*.0,1.)
    alc=(X0<-.44)*(X0>-.76)*(Y0<.02)*steep; fo=fo*(1-alc*.999)*(~wall)*(Z0>.05); fo=np.where(fan>0,fo*SM(f,1.05,1.2),fo); fo=np.clip(fo,0,1)*(1-(np.abs(X0-.267)<.055)*(Y0<.43)*(Y0>.15)); 
    V1,sh,cid=forest(V,T,SM(fo,.4,.8),.020,.046,5); bush=SM(rk*moss*(shelf+top),.3,.6)*(~wall); V1,sh2,cid2=forest(V1,T,bush,.010,.018,8) if (bush>.5).sum()>50 else (V1,sh,cid)
    bmp=nz.fbm(V*A(1,1,.35),13,3); V2=V1+N*(steep*(1-fo)*(1-fall)*(~wall)*(.012*bmp)+fall*(.0105+.0065*st+.0050*s2)+water*(.0015*s2))[:,None]
    # màu
    rock=np.outer(.125*(1+.8*bmp),A(1.05,.86,.52)); mossc=np.outer(1+.7*nz.fbm(V,30,2),A(.115,.125,.022)); base=rock*(1-.6*SM(bmp,-.1,.3))[:,None]+mossc*.6*SM(bmp,-.1,.3)[:,None]
    c1,c2,c3=A(.022,.052,.011),A(.060,.115,.020),A(.135,.175,.035); u=cid[:,None]; gr=np.where(u<.6,c1+(c2-c1)*u/.6,c2+(c3-c2)*(u-.6)/.4)*(.32+.78*sh)[:,None]*(1+.35*nz.fbm(V,55,2))[:,None]
    u=cid2[:,None]; gb=(c2+(c3-c2)*u)*(.35+.75*sh2)[:,None]; s3=nz.fbm(V*A(1,1,.06)+9,42,3); wt=np.outer(np.clip(.74+.55*s3+.40*s2+.12*st,.16,.95),A(.90,.985,1.0)); aqua=np.outer(1+.25*s2,A(.16,.42,.36))
    near=np.zeros(len(V)); tr=cKDTree(V[fall>.6]); dd,_=tr.query(V); near=np.exp(-(dd/.020)**2); aqua=aqua*(1-near[:,None])+A(.80,.92,.90)*near[:,None]
    mix=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]
    C=mix(base,gr,SM(fo,.4,.8)); C=mix(C,aqua,water); C=mix(C,gb,bush*(1-fall)); C=mix(C,wt,SM(fall,.25,.6)); C=mix(C,np.outer(1+.25*bmp,A(.52,.38,.20)),sandm); C=mix(C,np.outer(1+.4*nz.fbm(V,12,2),A(.17,.105,.055)),wall*1.)
    dirt=SM(-Z0,-.040,-.020)*(1-sandm); C=mix(C,A(.16,.12,.06)[None],np.clip(dirt*(1-fall),0,1)*.6)
    fx=V[(fall>.6)&(Z0<.075)][:,:2]; W_,H_=640,336; gx,gy=np.meshgrid(np.linspace(-.78,.78,W_),np.linspace(.20,-.62,H_)); Q=np.c_[gx.ravel(),gy.ravel(),np.zeros(gx.size)]; dd,_=cKDTree(fx).query(Q[:,:2]); rip=nz.fbm(Q*A(1,2.2,1),16,3); sw=nz.fbm(Q+2.*np.c_[nz(Q,3),nz(Q+3,3),0*dd]*.05,8,2,ridge=True)
    fm=np.clip(np.exp(-dd/.045)*(1.25+.8*rip)+.55*np.exp(-dd/.17)*SM(sw+.3*rip,.42,.72),0,1); shal=np.exp(-(np.hypot((Q[:,0]+.42)/.15,(Q[:,1]+.36)/.28))**2*1.1)
    c_=A(.030,.235,.200)*(1+.20*rip)[:,None]; c_=c_*(1-.55*np.exp(-dd/.20))[:,None]+A(.12,.46,.38)*(.55*np.exp(-dd/.20))[:,None]; c_=c_*(1-.6*shal[:,None])+A(.26,.40,.26)*.6*shal[:,None]; c_=c_*(1-fm[:,None])+A(.86,.93,.92)*fm[:,None]; c_=np.clip(c_,0,1); c_=np.where(c_<=.0031308,c_*12.92,1.055*c_**(1/2.4)-.055)
    from PIL import Image; Image.fromarray((c_.reshape(H_,W_,3)*255).astype(np.uint8)).save(OUT+'tex_bg_ho.png')
    g.add(V2,T,int(os.environ.get('BG_N',7000))); Cs=[np.clip(C,.008,.95)]
    for c,rx,ry,h,sd,pk,gn,n in (((-.60,.530,.41),.12,.050,.235,4,2,.70,240),((-.29,.540,.43),.12,.040,.18,8,2,.75,200),((-.02,.530,.43),.09,.050,.275,9,1,.65,200),((.20,.550,.43),.08,.035,.165,3,1,.75,130),((.60,.480,.42),.125,.080,.33,7,2,.60,420)):
        v,t,c_=islet(c,rx,ry,h,sd,nz,pk,vox=.0085,green=gn); g.add(v,t,n); Cs.append(np.clip((c_*.95+.022)*A(.84,1.06,1.05),.008,.9))
    g.done('cao_bang_l2',(1,1,1),0,.90,C=np.concatenate(Cs).astype(np.float32),ao=.80,ext=.030,size=int(os.environ.get('SZ',1024)))
def disc(x0,x1,z,ry,rz,y=0.,tilt=0.,n=60):
    """cụm khói mây tạc dẹt, nhọn dần về đầu x1 (như trên cột đài Đồng Lộc)"""
    v,f=ellipsoid(A(0,0,0),A(1,1,1),nu=n,nv=24); t=(v[:,0]+1)/2; k=np.clip(1-t,0,1)**.45; v=np.c_[x0+(x1-x0)*t,y+v[:,1]*ry*(.35+.65*k),v[:,2]*rz*(.30+.70*k)]; v[:,2]+=z+tilt*t-.35*rz*np.clip(-v[:,2]/rz,0,1); return v,(f if x1>x0 else f[:,::-1])
def ha_tinh_l3():
    """tượng đài Chiến thắng Đồng Lộc: ba nhân vật trên đỉnh cột (z=0 là mặt cột) và các cụm khói mây hai bên thân cột; vị trí đo trên ảnh chụp chéo góc trái"""
    g=G(); g.fig('dl_front',980,(.06,-.24,.02),0); g.fig('dl_left',900,(-.27,.02,.02),-48); g.fig('dl_top',1100,(.03,.20,.70),0); nz=Noise3(4)
    P=[loft([(-.02,-.26,.42),(.40,-.24,.40),(.78,-.16,.30),(.98,-.10,.20)],[(-.02,.13),(.4,.13),(.8,.12),(.98,.08)],cy=.26,n=80,m=50,p=3.)]
    for x0,x1,z,rz,y in ((.20,.56,.46,.045,.20),(.18,.52,.66,.060,.24),(.15,.46,.86,.040,.20),(.10,.70,1.20,.050,.26),(.05,.44,1.44,.060,.22),(-.05,-.36,1.60,.045,.24),(.0,.28,1.70,.040,.18),(-.02,-.24,1.76,.035,.16)): P.append(disc(x0,x1,z,.15,rz,y,.02))
    V,T=fuse(P,vox=.010); g.part((V,T),240)
    k=.0088; L=[]; R=[]
    for x1,z,rz in ((-.90,-.70,.085),(-1.26,-1.06,.085),(-.82,-1.42,.050),(-.92,-2.30,.080),(-1.00,-2.76,.110)): L.append(disc(-.34,x1,z,.24,rz,.05,.03))
    for x1,z,rz in ((1.42,-.74,.095),(1.24,-.97,.10),(.98,-1.47,.07),(.92,-1.67,.06),(1.12,-1.84,.07),(.96,-2.06,.07)): R.append(disc(.30,x1,z,.26,rz,.05,.02))
    R+=[ellipsoid(A(.80,.05,-.62),A(.22,.16,.16)),ellipsoid(A(.70,.05,-1.18),A(.17,.14,.15)),ellipsoid(A(.84,.05,-1.40),A(.17,.14,.17)),ellipsoid(A(.56,.05,-1.90),A(.15,.13,.17))]
    for Q,n in ((L,240),(R,380)):
        V,T=fuse(Q,vox=.017,close=.02); V=V+vnormals(V,T)*(.012*nz.fbm(V,3.5,2))[:,None]; g.part((V,T),n)
    g.done('ha_tinh_l3',(.72,.68,.62),0,.80,tint=((.36,.33,.28),.45),size=int(os.environ.get('SZ',640)))
def ha_tinh_l3_doi():
    """đồi Mũi Mác và chân núi Trọ Voi phủ thông, phía sau sa bàn; đơn vị là đơn vị sa bàn"""
    g=G(); nz=Noise3(31); SP=.0058; xs=np.arange(-.775,.7751,SP); ys=np.arange(-.02,.6151,SP); X,Y=np.meshgrid(xs,ys,indexing='ij'); P=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]; n1=nz.fbm(P,4,3).reshape(X.shape); x=X+.02*n1; y=Y+.02*n1
    front=.175-.10*SM(x,.05,.40)+.05*np.exp(-((x-.02)/.12)**2); H=.042+.135*SM(y,front-.02,front+.16)*SM(x,-.20,.16)+.075*SM(y,.40,.58)*(1-SM(x,-.2,.2))+.03*n1*SM(y,.2,.4)
    cl=SM(-np.maximum(np.abs(X+.475)-.265,np.abs(Y-.205)-.205),-.012,.012); H=H*(1-cl)+.052*cl; tw=1-SM(np.hypot(X-.40,Y-.325),.150,.185); H=H*(1-tw)+.180*tw       # sân khu mộ, sân tháp chuông
    nx,ny=X.shape; q=np.arange(nx*ny).reshape(nx,ny); F=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); m=nx*ny; rim=np.concatenate([q[:-1,0],q[-1,:-1],q[:0:-1,-1],q[0,:0:-1]]); rn=np.roll(rim,-1)
    V=np.concatenate([np.c_[X.ravel(),Y.ravel(),H.ravel()],np.c_[X.ravel(),Y.ravel(),np.full(m,-.02)]]); T=np.concatenate([tri(F),tri(F[:,::-1]+m),tri(np.c_[rim+m,rn+m,rn,rim])]); V,T=fuse([(V,T)],vox=.0062,close=.002); V,T=compact(V,T[(V[:,2]>.012)[T].any(1)])[:2]
    N=vnormals(smoothv(V,T,4),T); X0,Y0,Z0=V.T; wall=np.minimum(np.minimum(X0+.775,.775-X0),.615-Y0)<.010; fr=.175-.10*SM(X0,.05,.40)+.05*np.exp(-((X0-.02)/.12)**2)
    clr=(np.maximum(np.abs(X0+.475)-.265,np.abs(Y0-.205)-.205)<.004)|(np.hypot(X0-.40,Y0-.325)<.150)|(np.abs(X0-.40+.10*SM(Y0,.0,.2)-.10)<.026)*(Y0<.2); fo=(Y0>fr-.005+.02*nz.fbm(V,8,2))*(~clr)*(~wall)*1.
    V1,sh,cid=forest(V,T,fo,.018,.036,6,up=1.4); lf=nz.fbm(V,60,2); V1=V1+N*(fo*.006*lf)[:,None]
    c1,c2,c3=A(.018,.046,.014),A(.040,.088,.020),A(.105,.150,.034); u=cid[:,None]; gr=np.where(u<.7,c1+(c2-c1)*u/.7,c2+(c3-c2)*(u-.7)/.3)*(.30+.80*sh)[:,None]*(1+.45*lf)[:,None]; grass=np.outer(1+.35*nz.fbm(V,26,3),A(.150,.190,.050)); C=grass*(1-fo[:,None])+gr*fo[:,None]
    pv=(np.hypot(X0-.40,Y0-.325)<.150)*1.; C=C*(1-pv[:,None])+np.outer(1+.1*lf,A(.44,.42,.38))*pv[:,None]; w=wall[:,None]*1.; C=C*(1-w)+np.outer(1+.4*nz.fbm(V,12,2),A(.17,.105,.055))*w
    g.add(V1,T,1800); g.done('ha_tinh_l3_doi',(1,1,1),0,.92,C=np.clip(C,.008,.9).astype(np.float32),ao=.8,ext=.03,size=int(os.environ.get('SZ',640)))
def dong_thap_l1():
    """tượng Phật Di Lặc chùa Vĩnh Tràng: ngồi, chân phải chống gối, tay phải cầm chuỗi hạt trên gối, tay trái đặt lên lá sen; cao 1 đơn vị"""
    from scipy.spatial import cKDTree
    g=G(); E=lambda c,r,R=None: ellipsoid(A(*c),A(*r),R,nu=40,nv=26); L=lambda P,r,**k: tube([A(*p) for p in P],r,20,**k); nz=Noise3(12)
    B=[E((0,.10,.55),(.275,.19,.175)),E((0,.12,.34),(.33,.25,.24)),E((-.01,-.03,.36),(.285,.235,.20)),E((-.125,-.055,.535),(.135,.10,.075)),E((.125,-.055,.535),(.135,.10,.075)),E((0,.07,.70),(.13,.12,.07)),E((-.24,.10,.615),(.12,.13,.10)),E((.24,.10,.615),(.12,.13,.10)),
       E((0,.03,.845),(.132,.135,.135)),E((0,.045,.885),(.122,.130,.118)),E((0,-.01,.785),(.118,.115,.075)),                                             # đầu, má, cằm
       L([(-.29,.09,.63),(-.355,.04,.52),(-.385,-.06,.41)],[.098,.100,.080]),L([(-.385,-.06,.41),(-.46,-.17,.415),(-.55,-.27,.475)],[.070,.060,.043]),
       L([(.29,.09,.63),(.365,.03,.52),(.385,-.05,.43)],[.098,.100,.085]),L([(.385,-.05,.43),(.385,-.15,.38),(.375,-.24,.345)],[.066,.056,.043]),
       E((-.52,.10,.13),(.20,.24,.15)),L([(-.32,.10,.12),(-.45,-.08,.30),(-.545,-.20,.385)],[.14,.115,.085]),L([(-.545,-.20,.385),(-.555,-.23,.20),(-.55,-.24,.02)],[.088,.105,.120]),L([(-.62,-.05,.36),(-.66,.0,.18),(-.67,.0,.01)],[.06,.09,.11]),          # chân phải chống gối, áo phủ
       E((.40,-.02,.17),(.27,.26,.165)),E((.555,-.06,.16),(.150,.20,.150)),L([(.56,-.20,.11),(.25,-.33,.085),(-.10,-.355,.07)],[.105,.088,.066]),E((-.22,-.365,.060),(.115,.062,.052)),E((0,.20,.12),(.45,.20,.13)),E((.02,-.17,.105),(.40,.20,.115)),E((-.50,-.07,.20),(.165,.18,.215)),E((-.36,-.06,.14),(.14,.20,.16)),E((0,.06,.745),(.105,.11,.06)),
       L([(.60,.02,.20),(.68,.0,.10),(.76,-.01,.035)],[.06,.055,.045],flat=.55)]
    V,T=capholes(*fuse(B,vox=.0085,close=.012)); V=smoothv(V,T,14); X,Y,Z=V.T; N=vnormals(V,T); fr=SM(-N[:,1],.0,.4); gs=lambda x,z,rx,rz: np.exp(-((X-x)/rx)**2-((Z-z)/rz)**2); hd=(Z>.71)*(np.abs(X)<.16)*fr
    d=-.010*gs(-.03,.265,.022,.020)*fr*(Y<0)+hd*(.022*gs(0,.858,.020,.022)+.010*gs(0,.885,.012,.03)+.012*(gs(-.068,.842,.034,.026)+gs(.068,.842,.034,.026))-.010*(gs(-.056,.900,.034,.013)+gs(.056,.900,.034,.013))+.008*(gs(-.058,.925,.042,.008)+gs(.058,.925,.042,.008)))
    mz=.800+7.*X**2; mo=np.exp(-((Z-mz)/.0085)**2)*SM(.058-np.abs(X),0,.012)*hd; ez=.899-9.*(np.abs(X)-.056)**2; ey=np.exp(-((Z-ez)/.0042)**2)*SM(.028-np.abs(np.abs(X)-.056),0,.008)*hd; d=d-.016*mo+.006*np.exp(-((Z-mz-.013)/.006)**2)*SM(.062-np.abs(X),0,.012)*hd-.004*ey
    robe=((np.abs(X)>.36)|(Z<.20))*1.; fold=np.sin((X*.8+Z*1.1+.25*nz.fbm(V,3,2))*42)*SM(np.abs(X),.38,.48)+np.sin((Z*1.5+Y*.6+.3*nz.fbm(V,3,2))*46)*SM(X,.10,.35)*(Z<.24); d=d+.0085*fold*robe*(Z>.015)*(Z<.62)*(1-gs(-.22,.06,.14,.07))
    V=V+N*d[:,None]; P=[(V,T)]
    def surf(x,z):
        q=V[(np.abs(V[:,0]-x)<.012)&(np.abs(V[:,2]-z)<.012)]; return q[q[:,1].argmin()] if len(q) else A(x,-.2,z)
    bead=lambda Q,r: [ellipsoid(A(*q),A(r,r,r),nu=10,nv=7) for q in Q]
    path=[(-.115,.70),(-.10,.60),(-.13,.53),(-.27,.42),(-.31,.35),(-.25,.292),(-.10,.300),(.08,.335),(.17,.395),(.14,.465),(.10,.53),(.105,.62),(.115,.70)]; q=np.array(path); s_=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.linspace(0,s_[-1],78); ex=np.array([surf(np.interp(a,s_,q[:,0]),np.interp(a,s_,q[:,1]))+A(0,-.004,0) for a in t]); D=bead(ex,.0115)
    c=A(-.565,-.335,.385); D+=bead([c+A(.092*math.sin(a),-.012*math.cos(a),.105*math.cos(a)) for a in np.linspace(0,2*math.pi,21)[:-1]],.0175); D+=[ellipsoid(A(-.565,-.30,.488),A(.075,.055,.030))]+[tube([A(-.625+.03*k,-.30,.492),A(-.63+.032*k,-.352,.488),A(-.625+.030*k,-.358,.455)],.0155,10) for k in range(5)]
    D+=[ellipsoid(A(.385,-.275,.325),A(.058,.050,.028))]+[tube([A(.340+.028*k,-.27,.335),A(.338+.029*k,-.325,.315),A(.340+.029*k,-.335,.280)],.0145,10) for k in range(4)]
    for sg in(-1,1): D+=[ellipsoid(A(sg*.140,.045,.850),A(.022,.036,.062)),tube([A(sg*.143,.03,.82),A(sg*.150,.015,.755),A(sg*.165,-.01,.715)],[.016,.018,.030],12)]
    for k in range(5): D.append(ellipsoid(A(-.325+.004*k,-.385+.012*k,.098-.019*k),A(.030,.018,.0105)))                                              # ngón chân
    D+=[ellipsoid(A(-.55,-.375,.028),A(.085,.06,.032)),tube([A(-.40,.05,.545),A(-.365,-.065,.500),A(-.285,-.085,.505)],[.030,.026,.02],12),tube([A(.42,.05,.56),A(.42,-.06,.505),A(.31,-.09,.49)],[.030,.026,.02],12)]
    rg=np.random.default_rng(5)
    for k in range(9): a=k/8; D.append(tube([A(.10+.30*a,-.345+.03*math.sin(k*2.),.150+.12*a),A(.12+.30*a+.03*math.sin(k*1.7),-.375,.175+.12*a),A(.15+.30*a+.05*math.sin(k*2.3),-.355,.215+.105*a+.02*math.cos(k*3.))],[.030,.026,.010],10,flat=.5))       # lá sen cuộn trên đùi
    for u,z0,r in ((0,.205,.016),(1,.185,.013)): D.append(tube([surf(x,z0+.05*x*x-.02*abs(x))+A(0,.004,0) for x in np.linspace(-.27,.26,24)],r,10))      # mép áo dưới bụng
    V1,T1=fuse(P+D,vox=.0060,close=.004); V1=V1*A(1,1,1); V1[:,2]=np.maximum(V1[:,2],0); X,Y,Z=V1.T; hd=(Z>.71)*(np.abs(X)<.13)*(Y<-.02); m1=np.exp(-((Z-(.800+7.*X**2))/.0075)**2)*SM(.054-np.abs(X),0,.012)*hd; e1=np.exp(-((Z-(.899-9.*(np.abs(X)-.056)**2))/.0042)**2)*SM(.028-np.abs(np.abs(X)-.056),0,.008)*hd; b1=.5*np.exp(-((Z-(.932-7.*(np.abs(X)-.056)**2))/.004)**2)*SM(.034-np.abs(np.abs(X)-.056),0,.01)*hd
    k=np.clip(m1+e1+b1,0,1)[:,None]; C=(A(.80,.70,.55)*(1-k)+A(.10,.04,.03)*k).astype(np.float32); g.heads.append((A(0,.0,.85),.17)); g.add(V1,T1,3000); g.done('dong_thap_l1',(1,1,1),0,.70,C=C,ao=.85,size=int(os.environ.get('SZ',512)))
if __name__=='__main__':
    for n in sys.argv[1:]: clear(); globals()[n]()
