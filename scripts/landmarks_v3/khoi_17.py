from mau import *
from o_chuc_nang import nguoi
def lang_son_l2(s):
    """Thanh nha Mac va nang To Thi: tuong da hoc bac tren lung nui, cong vom mo thong hai phia, bac da hai suon, khoi da vong phu ben phai"""
    gx=-18.; YG=14.; D='#a39a8b'; bw=12.
    s.cell('ten',15,3.2,bien('THÀNH NHÀ MẠC','#5c5247','#f0dca8','#c9b27a',True,.72),16)
    zt=lambda x:-10.-9.*((x-gx)/96)**2
    def h0(X,Z): g=np.exp(-((Z-zt(X))/33)**2); n=1.3*np.sin(X*.16+Z*.12)+1.1*np.sin(Z*.22-X*.11+1)+.6*np.sin(X*.35+Z*.27); return 2.6+(YG-2.6)*g+13*(np.abs(X-gx)/96)**1.7*g+n*.8*(1-.5*g)+5.*np.exp(-((X-42)/20)**2-((Z-16)/18)**2)
    def h(X,Z):
        y=h0(X,Z); k=np.abs(X-gx)<bw/2+2.4; a=np.where(Z>-10,1.+(YG-1.)*np.clip((56-Z)/54,0,1),3.+(YG-3.)*np.clip((Z+60)/42,0,1)); y=np.where(k,np.minimum(y,a-1.1),y); return np.where(k&(Z<4)&(Z>-19),YG-.3,y)
    def mau_(X,Z,Y,sl): q=(np.sin(X*.23+Z*.13)+np.sin(Z*.27-X*.19))[...,None]; c=np.where(q>.9,hx('#8bae52'),hx('#6b9844')); k=np.clip((sl[...,None]-.75)/.45,0,1); return c*(1-k)+hx('#9b9080')*k
    cao=s.terrain(h,mau_,46,34,m='co',skirt='#86745a')
    s.stairs('da',gx,.4,YG,58,2,bw,13,'#c4baa6',cheek=1.6,cc='#b3aa99',cm='datho',ch=1.6); s.stairs('da',gx,2.4,YG,-60,-20,bw,11,'#c4baa6',cheek=1.6,cc='#b3aa99',cm='datho',ch=1.6)
    s.box('da',gx,YG-3.,-9,bw+3,3.,24,'#bdb29d',sub=10)
    # tuong thanh: tung doan theo suon nui, mat tuong bac theo do cao, lo chau mai
    r=np.random.default_rng(4); L=12.2; dn=[x for x in np.arange(gx-12-L/2,-84,-L)]+[x for x in np.arange(gx+12+L/2,84,L)]
    for x in dn:
        x0,x1=max(-77.6,x-L/2-.3),min(77.6,x+L/2+.3); xm=(x0+x1)/2; w=x1-x0
        if w<3: continue
        z=zt(xm); g=math.degrees(math.atan(-(zt(xm+1)-zt(xm-1))/2)); yb=min(cao(xm+a,z+b) for a in(-5,0,5) for b in(-4,4))-1.5; yt=cao(xm,z)+13.5
        with s.at(xm,0,z,g):
            s.box('datho',0,yb,0,w,yt-yb,7.6,hx(D)*r.uniform(.94,1.06),sub=8,taper=.35,topm='da',topc='#b3a893')
            m=max(1,round(w/6.1))
            for i in range(m): s.box('datho',-w/2+(i+.5)*w/m,yt,2.4,w/m*.66,5.2,2.4,hx(D)*r.uniform(.92,1.08),sub=9)
            s.box('datho',0,yt,2.4,w-.6,1.7,2.1,D,sub=9); s.box('datho',0,yt,-2.9,w-.6,1.7,1.4,D,sub=9)
    # cong thanh
    with s.at(gx,YG-.4,-9+6.):
        W=25.; H=20.; s.wall('datho',W,H,12,[dict(x=0,w=9.4,h=8.4,t=12,trim=(1.5,.6,'#c0b6a2'))],D,sub=7,seg=10,tm='da',rev='#7d7467',top=True); s.pic('ten',0,14.6,.12,13.6,2.9,ao=.2)
        with s.at(0,0,-12,180): s.wall('datho',W,2,.4,[dict(x=0,w=9.4,h=1.9,k='vuong',t=.3)],D,back=False) if 0 else None
        for z in(-1.4,-10.6): [s.box('datho',-W/2+(i+.5)*W/5,H,z,3.4,4.6,2.4,hx(D)*r.uniform(.94,1.07),sub=9) for i in range(5)]; s.box('datho',0,H,z,W,1.6,2.1,D,sub=9)
        for x in(-W/2+1.2,W/2-1.2): s.box('datho',x,H,-6,2.2,1.6,9,D,sub=9)
        s.flag(0,H,-6,25,13,ph=.5)
    # nang To Thi: khoi da vong phu tac san
    s.tuong('to_thi',43,cao(43,17)-3.2,17,98,0,px=(512,384),q=(78,66),ao=.5,giam=.86)
    for i,(x,z,q) in enumerate(((66,30,6),(24,30,4.2),(62,-2,5.2),(-62,22,5.),(-52,34,3.4),(8,24,3.2),(-70,-40,6.),(34,-44,4.6),(60,-46,6.4))): s.rock(x,z,q,cao(x,z)-.8,'#a09a8c',i+2,sq=.9)
    nguoi(s,gx+2.6,30,'#3f7fae','#2f3540',180,1.+(YG-1.)*(56-30)/54+.6,h=.72,non=True); nguoi(s,gx-3,12,'#c8502a','#3a4a6a',170,1.+(YG-1.)*(56-12)/54+.4,h=.72); nguoi(s,4,20,'#e8b02a','#2f3540',60,cao(4,20),h=.72)
    with s.env():
        for i,(x,z,h_,R) in enumerate(((-56,4,24,10),(-66,44,22,9),(-44,46,19,8),(10,46,20,8.4),(-58,-38,24,10),(12,-42,23,9.6),(48,-32,20,8.4),(70,52,17,7))): s.tree(x,z,h_,R,('#4f8035','#649a40','#578a3a','#6a9c42')[i%4],seed=i*5+2,k=2,y=cao(x,z)-.4)
        for i,(x,z) in enumerate(((-38,26),(-34,-32),(26,46),(56,46),(74,8),(-74,14),(0,-52),(30,-26))): s.bush(x,z,3.6,('#5c8a3c','#6fa345')[i%2],seed=i,y=cao(x,z)-.3)
