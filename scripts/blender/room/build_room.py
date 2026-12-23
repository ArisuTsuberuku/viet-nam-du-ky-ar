"""build_room.py — dung phong kieu Dong Duong quanh ban choi. uv0 = vat lieu lat, uv1 = lightmap; do vat nho tach rieng
thanh luoi DO_VAT de nuong anh sang theo dinh. Don vi: met."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
# --- san, tran
quad([(-HX,-HY,0),(HX,-HY,0),(HX,HY,0),(-HX,HY,0)],'PH_GACH',[(u*HX*2/.4+.25,v*HY*2/.4+.25) for u,v in((0,0),(1,0),(1,1),(0,1))])
quad([(-HX,HY,H),(HX,HY,H),(HX,-HY,H),(-HX,-HY,H)],'PH_TRAN',[(0,0),(4,0),(4,4),(0,4)])
for k in range(-2,3): box(k*1.35,0,H-.10,.17,2*HY,.20,'PH_GO_DAM')
for s in(-1,1): box(0,s*(HY-.07),H-.14,2*HX,.14,.28,'PH_GO_DAM'); box(s*(HX-.07),0,H-.14,.14,2*HY,.28,'PH_GO_DAM')
# --- tuong tay: 3 cua so vom
W=1.16; Z0=.30; ZT=2.45
def vom(c,w,z0,zt,n=14): 
    r=w/2; return [(c-r,z0),(c+r,z0)]+[(c+r*math.cos(math.pi*i/n),zt+r*math.sin(math.pi*i/n)) for i in range(n+1)]
CW=(-2.05,0,2.05)
Mw=Matrix(((0,0,1,-HX),(1,0,0,0),(0,1,0,0),(0,0,0,1)))   # u->y, v->z, w->+x
wall2d([(-HY,0),(HY,0),(HY,H),(-HY,H)],[vom(c,W,Z0,ZT) for c in CW],.22,'PH_VUA',Mw)
for c in CW:
    # khung + song cua
    P=vom(c,W,Z0,ZT); Q=vom(c,W+.18,Z0-.09,ZT); 
    wall2d(Q,[P],.10,'PH_GO',Matrix.Translation((.05,0,0))@Mw)
    box(-HX+.06,c,Z0-.06,.26,W+.30,.06,'PH_GO')
    for s in (-1,0,1):
        box(-HX-.10,c+s*W/2*(.98 if s else 0),(Z0+ZT)/2,.05,.05,ZT-Z0,'PH_MAU',KEM,div=8,rm=GO_SON)
    box(-HX-.10,c,ZT,.056,W,.06,'PH_MAU',KEM,div=6,rm=GO_SON)
    for q in(.33,.66): box(-HX-.10,c,Z0+(ZT-Z0)*q,.04,W,.035,'PH_MAU',KEM,div=6,rm=GO_SON)
    for a in(45,90,135): box(-HX-.10,c+math.cos(math.radians(a))*W/4,ZT+math.sin(math.radians(a))*W/4,.035,.035,W/2,'PH_MAU',KEM,rot=Matrix.Rotation(math.radians(90-a),4,'X').inverted())
    # canh chop mo vao phong 64 do: hai canh ke nhau o mang tuong giua cach nhau hon 30 cm, khong cham nhau
    for s in(-1,1):
        A=math.radians(64); hinge=Vector((-HX+.125,c+s*(W/2+.035),0)); wd=W/2-.01; d=Vector((math.sin(A),s*math.cos(A),0)); rz=Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); zd,zu=Z0+.01,ZT+.20
        def pc(u,z,su,sz,t=.034,rx=None,col=XANH,div=1,rm=GO_SON):
            p=hinge+d*u; box(p.x,p.y,z,su,t,sz,'PH_MAU',col,rot=(rz@rx if rx else rz),div=div,rm=rm)
        for u in(.032,wd-.032): pc(u,(zd+zu)/2,.064,zu-zd,div=9)
        mid=(zd+zu)/2
        for z,h in((zd+.055,.11),(mid,.09),(zu-.045,.09)): pc(wd/2,z,wd-.128,h,.032,div=3)
        for a,b in((zd+.11,mid-.045),(mid+.045,zu-.09)):
            n=round((b-a)/.083)
            for i in range(n): pc(wd/2,a+(b-a)*(i+.5)/n,wd-.128,.066,.008,Matrix.Rotation(math.radians(36),4,'X'),div=2)
        for z in(zd+.25,mid,zu-.25): pc(-.004,z,.05,.10,.042,None,lin('#7a6a48'),rm=DONG_B)
        pc(wd-.02,mid-.18,.02,.13,.05,None,DONG,rm=DONG_B)
quad([(-HX-1.6,-5.2,-1.0),(-HX-1.6,5.2,-1.0),(-HX-1.6,5.2,5.4),(-HX-1.6,-5.2,5.4)],'PH_NGOAI',[(0,0),(1,0),(1,1),(0,1)])   # mat huong vao phong
# --- 3 tuong con lai
Mn=Matrix(((1,0,0,0),(0,0,-1,HY),(0,1,0,0),(0,0,0,1))); Ms=Matrix(((-1,0,0,0),(0,0,1,-HY),(0,1,0,0),(0,0,0,1))); Me=Matrix(((0,0,-1,HX),(-1,0,0,0),(0,1,0,0),(0,0,0,1)))
rect=[(-HX,0),(HX,0),(HX,H),(-HX,H)]
for M in(Mn,Ms,Me): wall2d(rect,[],.1,'PH_VUA',M)
def onwall(M,u,v,w,su,sv,sw,m,col=None,**k):
    p=M@Vector((u,v,w)); r=M.to_3x3(); d=[abs(x) for x in (r@Vector((su,sv,sw)))]; return box(*p,*d,m,col,**k)
# op chan tuong + phao chi
for M,skip in((Mn,()),(Ms,()),(Me,((-.75,.75),))):
    def segs(a,b): 
        out=[(a,b)]
        for s0,s1 in skip: out=[q for (x,y) in out for q in((x,min(y,s0)),(max(x,s1),y)) if q[1]-q[0]>.05]
        return out
    for a,b in segs(-HX,HX):
        c=(a+b)/2; l=b-a
        onwall(M,c,.08,.025,l,.16,.05,'PH_GO_DAM'); onwall(M,c,1.02,.03,l,.07,.06,'PH_GO_DAM'); onwall(M,c,.55,.008,l,.90,.016,'PH_GO')
        n=max(1,round(l/.70))
        for i in range(n): onwall(M,a+(i+.5)*l/n,.55,.02,l/n-.16,.66,.028,'PH_GO',bev=.010)
    onwall(M,0,3.18,.02,2*HX,.05,.04,'PH_GO_DAM')
for a,b in((-HY,-2.05-.7),(-2.05+.7,-.7),(.7,2.05-.7),(2.05+.7,HY)):
    box(-HX+.03,(a+b)/2,.08,.05,b-a,.16,'PH_GO_DAM'); box(-HX+.03,(a+b)/2,1.02,.06,b-a,.07,'PH_GO_DAM'); box(-HX+.01,(a+b)/2,.55,.02,b-a,.9,'PH_GO')
# --- cua dong
for s in(-1,1):
    onwall(Me,s*.36,1.12,.03,.70,2.20,.05,'PH_GO')
    for z,h in((.42,.62),(1.22,.72),(1.92,.42)): onwall(Me,s*.36,z,.055,.50,h,.03,'PH_GO',bev=.012)
    o=Me@Vector((s*.07,1.08,.09)); lathe(*o,[(0,-.03),(.022,-.024),(.032,-.008),(.032,.008),(.022,.024),(0,.03)],'PH_MAU',DONG,14,rm=DONG_B)
for s in(-1,1): onwall(Me,s*.77,1.20,.045,.12,2.40,.09,'PH_GO_DAM')
onwall(Me,0,2.31,.05,1.66,.16,.10,'PH_GO_DAM'); onwall(Me,0,2.62,.02,1.40,.42,.03,'PH_GO')
for i in range(9): onwall(Me,-.62+i*.155,2.62,.04,.03,.40,.03,'PH_GO_DAM')
onwall(Me,0,2.86,.045,1.66,.08,.09,'PH_GO_DAM')
# --- tranh
OT={'ban_do':(0,0,1024,1024),'hue':(0,1228,1024,820),'ho_guom':(1024,0,1024,614),'ha_long':(1024,614,1024,614),'hoi_an':(1024,1228,1024,820)}
def tranh(M,u,v,sz,k,fr=.07):
    x,y,w,h=OT[k]; hs=sz*h/w; a,b,c,d=(x+3)/2048,1-(y+h-3)/2048,(x+w-3)/2048,1-(y+3)/2048
    onwall(M,u,v,.02,sz+2*fr,hs+2*fr,.04,'PH_GO_DAM',bev=.010)
    for s in(-1,1): onwall(M,u+s*(sz/2+fr/2),v,.044,fr*.62,hs+2*fr-.01,.026,'PH_GO',bev=.010); onwall(M,u,v+s*(hs/2+fr/2),.0425,sz+2*fr-.01,fr*.62,.026,'PH_GO',bev=.010)
    onwall(M,u,v,.041,sz+.022,hs+.022,.006,'PH_MAU',DONG,rm=DONG_B); quad([M@Vector((u+p*sz/2,v+q*hs/2,.0465)) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))],'PH_TRANH',[(a,b),(c,b),(c,d),(a,d)])
tranh(Ms,0,2.14,1.52,'ho_guom'); tranh(Ms,-2.25,2.10,1.02,'hoi_an'); tranh(Ms,2.25,2.10,1.02,'hue'); tranh(Me,-2.15,2.14,1.12,'ban_do'); tranh(Me,2.15,2.10,1.30,'ha_long')
# --- ke sach tuong bac
BX,BH,BD=3.3,2.70,.34; yb=HY-.05-BD/2
def sh(x,z,sx,sz,m='PH_GO',lui=0): box(x,yb+lui/2,z,sx,BD-lui,sz,m)
box(0,HY-.06,BH/2,BX,.03,BH,'PH_GO_DAM')
cols=5; cw=BX/cols
for i in range(cols+1): sh(-BX/2+i*cw,BH/2,.045,BH)
for z in(.05,.62,1.06,1.50,1.94,2.36,BH): sh(0,z,BX-.002 if z<BH else BX+.06,.045,lui=.008 if z<BH else -.004)
box(0,yb-.02,BH+.07,BX+.16,BD+.08,.09,'PH_GO_DAM'); 
for i in range(cols): 
    box(-BX/2+(i+.5)*cw,yb-BD/2+.0,.335,cw-.07,.03,.50,'PH_GO',bev=.012); lathe(-BX/2+(i+.5)*cw,yb-BD/2-.03,.36,[(0,-.018),(.013,-.013),(.018,0),(.013,.013),(0,.018)],'PH_MAU',DONG,12,rm=DONG_B)
yf=yb-BD/2
KS=list(range(32)); R.shuffle(KS); ks=[0]
def so():
    ks[0]+=1; return KS[ks[0]%32]
def day_sach(x0,x1,z,hmax,nghieng=True):
    """xep sach dung sat nhau, ho 1.5 mm; cuon cuoi co the tua vao cuon truoc dung goc hinh hoc, khong xuyen ke hay sach khac"""
    x=x0; hp=0
    while True:
        w=R.uniform(.020,.046); h=hmax*R.uniform(.72,.97); d=R.uniform(.17,.215)
        if x+w>x1-.002: break
        con=x1-.002-(x+w)
        if nghieng and hp and con<.085 and con>.022:
            h=min(h,hp*.98); sn=min(.26,con/h); th=math.asin(sn)
            # goc trai duoi cham ke, canh trai tren cham cuon truoc
            M=Matrix.Translation((x+h*sn+.0015,yf+.036,z))@Matrix.Rotation(-th,4,'Y'); sach(M,w,h,d,so()); return
        sach(Matrix.Translation((x,yf+.034+R.uniform(0,.010),z)),w,h,d,so()); x+=w+.0015; hp=h
def chong_sach(x,z,n=4):
    """chong sach nam ngang, gay quay ra ngoai; tra ve do cao mat tren"""
    for i in range(n):
        w=R.uniform(.026,.042); h=R.uniform(.215,.245)-i*.008; d=R.uniform(.17,.19); M=Matrix.Translation((x-h/2+R.uniform(-.006,.006),yf+.04+R.uniform(0,.012),z+w))@Matrix.Rotation(math.pi/2,4,'Y'); sach(M,w,h,d,so(),True); z+=w+.0008
    return z
SEN=(0,0,1024,512); SON=(1024,0,2048,512)
B_TYBA=[(.050,0),(.054,.012),(.075,.05),(.098,.11),(.094,.17),(.060,.235),(.036,.285),(.034,.325),(.052,.365)]
B_MAI=[(.052,0),(.058,.03),(.075,.11),(.104,.22),(.110,.27),(.090,.315),(.046,.338),(.040,.352),(.052,.368)]
B_CHOE=[(.075,0),(.080,.015),(.110,.09),(.142,.20),(.146,.27),(.120,.335),(.085,.362),(.082,.385)]
B_TOI=[(.050,0),(.056,.010),(.090,.05),(.098,.095),(.074,.140),(.030,.185),(.022,.26),(.024,.32),(.034,.345)]
def trong_mieng(x,y,z,r): gom(x,y,z,[(r,0),(r*.92,-.012),(0,-.03)],None,lin('#c9ccc4'),MEN,24,3,smooth=0)
def binh(x,y,z,s=1,k=0):
    P=[B_TYBA,B_CHOE,B_TOI,B_MAI,B_TOI][k%5]; Q=[(r*s,h*s) for r,h in P]; ph=R.uniform(0,6.28)
    if k%5==0: gom(x,y,z,Q,SON,ph=ph)
    elif k%5==1:   # choe co nap
        gom(x,y,z,Q,SEN,ph=ph,seg=24,n=15); t=P[-1][1]*s; gom(x,y,z+t,[(.100*s,0),(.098*s,.018*s),(.070*s,.052*s),(.022*s,.066*s),(.014*s,.074*s),(.026*s,.094*s),(.018*s,.112*s),(0,.118*s)],(0,410,1024,512),ph=ph,seg=22,n=11); return
    elif k%5==2: gom(x,y,z,Q,None,lin('#7fae98'),MEN,ph=ph,shade=lambda t,i:tuple(v*(.80+.34*math.sin(math.pi*min(1,t*1.1))) for v in lin('#86b39c')))
    elif k%5==3: gom(x,y,z,Q,SEN,ph=ph)
    else: gom(x,y,z,Q,None,lin('#7a3f1e'),.5+.5*.22,ph=ph,shade=lambda t,i:lin('#3a1d10') if t<.12 or t>.9 else tuple(a+(b-a)*t for a,b in zip(lin('#5a2a14'),lin('#a8602c'))))
    trong_mieng(x,y,z+Q[-1][1]-.001,Q[-1][0])
ZS=(.6425,1.0825,1.5225,1.9625,2.3825); HC=(.385,.385,.385,.365,.285)   # mat ke va khoang ho tren moi tang
KIEU=[['s','b','s','c','s'],['b','s','v','s','c'],['s','c','t','b','s'],['c','s','v','s','b'],['s','v','s','c','s']]   # cot x tang: s=day sach, b=sach+binh, c=sach+chong sach, v=hai binh, t=trong dong
for i in range(cols):
    for j,z in enumerate(ZS):
        x0=-BX/2+i*cw+.030; x1=x0+cw-.060; hm=HC[j]*.86; q=KIEU[i][j]; nh=HC[j]/.40
        if i==2 and j==1: q='t'
        elif i==2 and j==2: q='s'
        if q=='s': day_sach(x0,x1,z,hm)
        elif q=='b': day_sach(x0,x0+(x1-x0)*.60,z,hm); binh(x1-.115,yb+.01,z,.84*nh,R.choice((0,2,3,4)))
        elif q=='c':
            day_sach(x0,x0+(x1-x0)*.50,z,hm); t=chong_sach(x1-.135,z,3 if j<4 else 2)
            if j<4: gom(x1-.135,yb-.02,t,[(.020,0),(.024,.004),(.046,.030),(.052,.050)],(0,410,1024,512),seg=20,n=8); trong_mieng(x1-.135,yb-.02,t+.049,.052)
        elif q=='v': binh(x0+.15,yb,z,.88*nh,R.choice((0,3))); binh(x1-.15,yb,z,.72*nh,R.choice((2,4)))
# trong dong nho giua ke: than co hoa van thuyen va nguoi, mat co ngoi sao noi
box(0,yb,1.0825+.014,.50,.27,.028,'PH_GO_DAM',bev=.006); zt=1.0825+.028
gom(0,yb-.01,zt,[(.150,0),(.152,.006),(.138,.045),(.100,.10),(.094,.15),(.104,.19),(.150,.222),(.164,.246),(.160,.268)],(0,832,1024,1024),(1,1,1),.5*.42,seg=32,n=14)
gom(0,yb-.01,zt+.268,[(.160,0),(.156,.004),(.05,.0045),(0,.006)],None,lin('#8a6a34'),.5*.40,36,4,smooth=0)
# --- tu cho tuong nam + den ban, binh
ys=-HY+.05+.21
box(0,ys,.44,1.9,.42,.62,'PH_GO'); box(0,ys,.775,2.02,.47,.05,'PH_GO_DAM',bev=.01)
for s in(-1,1):
    for t in(-1,1): box(s*.88,ys+t*.17,.07,.08,.08,.14,'PH_GO_DAM')
for i in range(4): box(-.705+i*.47,ys+.215,.44,.41,.025,.50,'PH_GO',bev=.012); lathe(-.705+i*.47,ys+.24,.46,[(0,-.016),(.012,-.011),(.016,0),(.012,.011),(0,.016)],'PH_MAU',DONG,12,rm=DONG_B)
binh(-.36,ys-.01,.80,1.02,1); binh(.03,ys+.05,.80,.80,4); binh(.40,ys,.80,1.12,0)
def denban(x,y,z):
    gom(x,y,z,[(.085,0),(.088,.010),(.070,.022),(.030,.045),(.026,.075),(.046,.12),(.050,.155),(.034,.20),(.016,.235),(.013,.30),(.012,.37)],None,DONG,DONG_B,16,16)
    V=[];F=[]; n=40; P=[(.152,.335),(.128,.42),(.098,.51),(.088,.545)]
    for r,h in P: V+=[(r*(1+.022*(i%2))*math.cos(2*math.pi*i/n),r*(1+.022*(i%2))*math.sin(2*math.pi*i/n),h) for i in range(n)]
    for a in range(len(P)-1): F+=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for i in range(n)]
    me=bpy.data.meshes.new('ch'); me.from_pydata(V,[],F); o=add(me,'PH_DEN',None,Matrix.Translation((x,y,z)),uv=None); ca=me.color_attributes['Col']; c=lin('#ffd89a')
    for lp in me.loops: a=lp.vertex_index//n; k=(.82,1.12,.98,.72)[a]*(1 if lp.vertex_index%2 else .86); ca.data[lp.index].color=(*[v*k for v in c],1)
denban(-.80,ys,.80); denban(.80,ys,.80)
# --- dong ho qua lac va non la tren tuong bac
def dongho(x,z):
    y=HY-.05; box(x,y-.065,z,.34,.13,.86,'PH_GO_DAM',bev=.012); box(x,y-.07,z+.455,.40,.15,.05,'PH_GO',bev=.012); box(x,y-.07,z-.445,.38,.145,.05,'PH_GO',bev=.012); box(x,y-.066,z+.50,.20,.11,.06,'PH_GO',bev=.02)
    ya=y-.1315; n=28; cz=z+.235; r=.135; me=bpy.data.meshes.new('m'); me.from_pydata([(x+r*math.sin(2*math.pi*i/n),ya-.004,cz+r*math.cos(2*math.pi*i/n)) for i in range(n)],[],[tuple(range(n))[::-1]]); l=me.uv_layers.new(name='UVMap')
    for lp in me.loops: a=2*math.pi*lp.vertex_index/n; l.data[lp.index].uv=((1120+93*math.sin(a))/AW,1-(928-93*math.cos(a))/AH)
    add(me,'PH_MAU',None,None,uv=1,rm=.5+.5*.35)
    X90=Matrix.Rotation(math.pi/2,4,'X'); gom(x,ya,cz,[(r+.012,-.002),(r+.016,.008),(r+.006,.016),(r-.004,.006)],None,DONG,DONG_B,28,4,mw=X90,smooth=0)
    box(x,ya+.001,z-.165,.225,.004,.40,'PH_MAU',lin('#1a0f0a'),rm=.5+.5*.25,div=4)
    for s in(-1,1): box(x+s*.118,ya-.004,z-.165,.012,.012,.42,'PH_MAU',DONG,rm=DONG_B,div=3)
    for s in(-1,1): box(x,ya-.004,z-.165+s*.205,.24,.012,.012,'PH_MAU',DONG,rm=DONG_B)
    box(x+.02,ya-.008,z-.13,.008,.004,.30,'PH_MAU',DONG,rm=DONG_B,rot=Matrix.Rotation(.10,4,'Y')); gom(x+.034,ya-.004,z-.285,[(.046,0),(.044,.006),(.02,.010),(0,.011)],None,DONG,DONG_B,20,4,mw=X90,smooth=0)
dongho(2.42,2.12)
def nonla(x,z,s=1):
    M=Matrix.Rotation(math.radians(96),4,'X'); gom(x,HY-.075,z,[(.215*s,0),(.200*s,.018*s),(.10*s,.110*s),(.02*s,.183*s),(0,.190*s)],(1216,832,1408,1024),(1,1,1),VAI,28,9,mw=M,smooth=0,rep_u=1)
nonla(-2.38,2.16); nonla(-2.02,1.86,.92)
# --- cay
def cay(x,y,z=0,kind=0,s=1.0):
    gom(x,y,z,[(.125*s,0),(.130*s,.012*s),(.170*s,.08*s),(.208*s,.20*s),(.206*s,.27*s),(.186*s,.325*s),(.196*s,.350*s),(.200*s,.365*s)],(0,180,1024,512),seg=24,n=11); gom(x,y,z+.365*s,[(.200*s,0),(.186*s,.003*s),(.178*s,-.012*s),(.170*s,-.045*s)],None,lin('#dfe3dc'),MEN,24,4,smooth=0); gom(x,y,z+.32*s,[(.172*s,0),(.08*s,.012*s),(0,.018*s)],None,lin('#2e2016'),VAI,16,3,smooth=0)
    V=[];F=[];C=[]; zb=z+.33*s
    def la(P,W,c,nx=2,cup=.25,up=Vector((0,0,1))):
        """dai la theo duong P, nua rong W, long mang; song la sang hon mep"""
        n=len(V); q=nx+1
        for i,(p,w) in enumerate(zip(P,W)):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); sd=t.cross(up); sd=sd.normalized() if sd.length>1e-3 else Vector((1,0,0)); nn=sd.cross(t).normalized()
            for k in range(q):
                a=k/nx*2-1; V.append(p+sd*w*a+nn*w*cup*abs(a)**1.5); g=1.22-.40*abs(a)+.10*(i/len(P)); C.append(tuple(min(1,v*g) for v in c))
        for i in range(len(P)-1):
            for k in range(nx): F.append((n+q*i+k,n+q*i+k+1,n+q*i+q+k+1,n+q*i+q+k))
    G=[lin(h) for h in('#3f6b35','#4f7f3c','#2f5a30','#5b8a3e')]; tint=lambda c:tuple(v*R.uniform(.82,1.15) for v in c)
    if kind==0:   # cau canh: tau la long chim, la chet cong xuong
        for k in range(12):
            a=k*2.4+R.random()*.4; L=R.uniform(.78,1.12)*s; e=R.uniform(.60,1.28); dr=Vector((math.cos(a),math.sin(a),0)); N=14; P=[Vector((x,y,zb))+dr*L*t*math.cos(e*(1-.5*t))+Vector((0,0,L*(1.45*t*math.sin(e)-.75*t*t))) for t in [i/N for i in range(N+1)]]; la(P,[.007*s*(1-.7*i/N) for i in range(N+1)],lin('#6d8f45'),2,.6)
            for i in range(3,N+1):
                t=(P[i]-P[i-1]).normalized(); sd=t.cross(Vector((0,0,1))).normalized(); l=(.27*math.sin(math.pi*min(1,(i-1.2)/(N-.2)))**.7+.05)*s
                for sg in(-1,1):
                    q=P[i]; d=(sd*sg+t*R.uniform(.5,.75)).normalized(); c=tint(R.choice(G)); la([q,q+d*l*.5+Vector((0,0,.022*s)),q+d*l+Vector((0,0,-.06*s))],[.005*s,.016*s,.001],c,2,.35)
    else:   # cay la to hinh tim, cuong dai
        for k in range(15):
            a=k*2.4+R.random()*.5; L=R.uniform(.42,.86)*s; e=R.uniform(.72,1.36); dr=Vector((math.cos(a),math.sin(a),0)); b=Vector((x,y,zb))+dr*.03*s; m=b+dr*L*.45*math.cos(e)+Vector((0,0,L*math.sin(e)))
            P=[b.lerp(m,t)+Vector((0,0,.10*L*math.sin(math.pi*t))) for t in(0,.33,.66,1)]
            for u in(Vector((0,0,1)),dr): la(P,[.008*s,.007*s,.006*s,.005*s],lin('#5d7f3e'),2,.0,u)
            l=R.uniform(.26,.38)*s; H=[0,.10,.26,.46,.66,.84,.95,1]; Wd=[.10,.30,.40,.385,.30,.17,.07,.003]; dp=R.uniform(.55,.95); Q=[m+dr*l*(t-.10)*math.cos(dp*t)+Vector((0,0,-l*dp*.62*t**1.7+.012*s)) for t in H]; la(Q,[w*l for w in Wd],tint(R.choice(G)),6,.22)
    me=bpy.data.meshes.new('cay'); me.from_pydata(V,[],F); o=add(me,'PH_MAU',None,None,smooth=True,rm=LA); ca=me.color_attributes['Col']
    for lp in me.loops: ca.data[lp.index].color=(*C[lp.vertex_index],LA)
cay(-HX+.47,HY-.47,0,0,1.25); cay(HX-.47,HY-.47,0,1,1.30); cay(-HX+.47,-HY+.47,0,1,1.25); cay(HX-.47,-HY+.47,0,0,1.2)
# --- den long 4 goc
LC=['#d8402c','#e8a82e','#3a8f7a','#c85a8a']
for i,(x,y) in enumerate(((-2.35,2.35),(2.35,2.35),(-2.35,-2.35),(2.35,-2.35))):
    z=2.95; box(x,y,(z+.30+H)/2,.008,.008,H-z-.30,'PH_MAU',(.05,.04,.03),div=3); c=lin(LC[i]); n=11; ns=24
    P=[(.085,-.235)]+[(.075+.175*math.cos(a)**.8,.235*math.sin(a)) for a in [math.radians(-78+156*k/n) for k in range(n+1)]]+[(.085,.235)]; V=[];F=[]; m=len(P)
    for r,h in P: V+=[(r*(1-.028*(k%2))*math.cos(2*math.pi*k/ns),r*(1-.028*(k%2))*math.sin(2*math.pi*k/ns),h) for k in range(ns)]
    for a in range(m-1): F+=[(a*ns+k,a*ns+(k+1)%ns,(a+1)*ns+(k+1)%ns,(a+1)*ns+k) for k in range(ns)]
    me=bpy.data.meshes.new('dl'); me.from_pydata(V,[],F); add(me,'PH_DEN',None,Matrix.Translation((x,y,z))); ca=me.color_attributes['Col']
    for lp in me.loops: a=lp.vertex_index//ns; k=(.55+.60*math.sin(math.pi*a/(m-1)))*(1 if lp.vertex_index%2==0 else .72); ca.data[lp.index].color=(*[min(1,v*k) for v in c],1)
    for zz,f in(((-.262),1),(.235,-1)): gom(x,y,z+zz,[(0,0),(.060,.001),(.098,.004),(.104,.016),(.092,.027),(0,.028)],None,lin('#4a2412'),GO_SON,20,6,smooth=0)
    gom(x,y,z-.52,[(.030,0),(.026,.10),(.020,.20),(.008,.215),(.020,.235),(.006,.258)],None,c,VAI,12,6,smooth=0,shade=lambda t,k,c=c:(*[v*(.8+.4*(k%2)) for v in c],VAI)); gom(x,y,z+.263,[(.020,0),(.024,.012),(.006,.04)],None,DONG,DONG_B,12,3,smooth=0)
# --- ghe quanh ban
def ghe(a):
    M=Matrix.Rotation(a,4,'Z'); 
    def b(x,y,z,sx,sy,sz,m='PH_GO',rx=0,**k):
        p=M@Vector((x,y,z)); box(*p,sx,sy,sz,m,rot=M@Matrix.Rotation(rx,4,'X'),**k)
    y=-1.52; b(0,y,.44,.46,.44,.045,bev=.010); b(0,y,.40,.42,.40,.05,'PH_GO_DAM')
    for s in(-1,1): b(s*.19,y+.18,.20,.045,.045,.41); b(s*.19,y-.19,.24,.045,.045,.48); b(s*.20,y-.235,.74,.042,.042,.58,rx=.16); b(s*.19,y,.18,.03,.36,.03)
    b(0,y-.275,1.00,.50,.035,.10,rx=.16,bev=.008); b(0,y-.225,.60,.40,.03,.05,rx=.16)
    for k in(-2,-1,0,1,2): b(k*.065,y-.25,.79,.022,.014,.36,rx=.16)
for k in range(4): ghe(k*math.pi/2)
# --- chan ban + yem (mat ban la khoi rieng trong tro choi)
for s in(-1,1):
    for t in(-1,1): lathe(s*1.06,t*1.06,0,[(0,0),(.035,0),(.05,.03),(.035,.08),(.05,.20),(.062,.36),(.05,.46),(.065,.50),(.065,.722)],'PH_GO_DAM',None,14)
    box(s*1.06,0,.655,.035,2.0,.13,'PH_GO_DAM'); box(0,s*1.06,.655,2.0,.035,.13,'PH_GO_DAM')
# --- noi tat ca + lightmap uv
bpy.ops.object.select_all(action='DESELECT')
NG=[o for o in OBJ if o.data.materials[0].name=='PH_NGOAI'][0]; NG.visible_shadow=False; NG.name='NGOAI'; OBJ.remove(NG)
DV=[o for o in OBJ if o.data.materials[0].name=='PH_MAU']; OBJ=[o for o in OBJ if o not in DV]
for o in DV: o.select_set(True)
bpy.context.view_layer.objects.active=DV[0]; bpy.ops.object.join(); dv=bpy.context.object; dv.name='DO_VAT'; print('do vat goc',len(dv.data.vertices),'tris',sum(len(p.vertices)-2 for p in dv.data.polygons)); bpy.ops.object.select_all(action='DESELECT')
for o in OBJ: o.select_set(True)
bpy.context.view_layer.objects.active=OBJ[0]; bpy.ops.object.join(); room=bpy.context.object; room.name='PHONG'; me=room.data
print('tris',sum(len(p.vertices)-2 for p in me.polygons),'mats',[m.name for m in me.materials])
l=me.uv_layers.new(name='LM'); me.uv_layers.active=l
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0016,area_weight=0,scale_to_bounds=False,margin_method='FRACTION')
bpy.ops.object.mode_set(mode='OBJECT')
# vat che sang: mat ban va hom ban co (khong xuat)
def occ(n,x,y,z,sx,sy,sz,c):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); o.name=n; m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); o.data.materials.append(m)
occ('CHE_BAN',0,0,.738,2.432,2.432,.026,lin('#6b3a1c')); occ('CHE_HOM',0,0,.765,.704,.704,.03,lin('#9c6a38'))
bpy.ops.wm.save_as_mainfile(filepath=WORK+'/room.blend')
