from mau import *
from khoi_11 import oto,xemay
def hai_phong_l1(s):
    """Nha hat lon Hai Phong: khoi giua nho cao bon cot, tuong vang kem, cua go do, hai canh thap lan can, tam cap rong, co do; quang truong nhua"""
    V='#ecd08a'; W_='#f5ecd6'; s.cell('chop',5,9,cua_kinh('#f0e6cc','#3a4a50',2,3,'#55686e'),9); s.cell('cuado',6,10,cua_ban(4,'#7a2f22','#5a2018','#9a4632'),8); s.cell('bien1',16,2.2,bien('NHÀ HÁT THÀNH PHỐ','#f2e4c0','#7a5a2a','#d9b978',serif=False),13)
    g=s.ground('nhua','#8d9092'); g.paint(('r',-78,-62,78,16),'gach','#cba68a',12,edge='#d9d0c0'); g.paint(('r',-78,-62,78,-50),'co','#6a9a44'); g.lines([[(-60,36),(60,36)],[(-60,52),(60,52)]]+[[(x,36),(x,52)] for x in range(-60,61,15)],.6,'#e8e4d4')
    s.loft('da',s.rect(74,64),[(8,0),(8,.9),(5.4,.9),(5.4,1.8),(2.8,1.8),(2.8,2.7),(0,2.7),(0,3.6)],'#a5a196',0,0,-18,sub=11,cap=True,capm='lat',capc='#c5beb0')
    with s.at(0,3.6,-18):
        s.box('vua',0,0,-6,46,27,42,V,sub=9,topm='vua',topc='#cbb98f'); [s.loft('vua',s.rect(46,42),[(0,0),(1,.5),(1,1.4),(1.6,2),(1.6,2.8),(0,3.2)],W_,0,yy,-6,sub=12,cap=False) for yy in(24.6,)]; s.loft('vua',s.rect(46,42),[(0,0),(.6,.4),(.6,1.2),(0,1.5)],W_,0,13.6,-6); s.rail([(-22,14),(22,14),(22,-26),(-22,-26)],27.8,3,W_,closed=True,cell='contien',post=W_,every=14,knob=False,pw=1.6)
        # khoi giua nho
        with s.at(0,0,15): 
            s.box('vua',0,0,0,30,32,8,V,sub=9); s.wall('vua',30,24,1.6,[dict(x=(i-1)*8.8,w=5.4,h=9.4,k='vuong',t=1.6,trim=(.8,.5,W_),f=('at','#ffffff','cuado')) for i in range(3)],V,sub=9,back=False) if 0 else None
            for i in range(3): x=(i-1)*8.8; s.box('vua',x,0,4.2,6.6,10.8,.5,W_); s.pic('cuado',x,.1,4.5,5.2,9.8); s.box('vua',x,14.6,4.2,6,9.4,.5,W_); s.pic('chop',x,15.2,4.5,4.8,8.2); s.silh if 0 else s.box('vua',x,24,4.3,6.8,.9,1,W_)
            for x in(-13.2,-4.4,4.4,13.2): s.box('vua',x,0,6.2,3.2,2.2,3.2,W_); s.lathe('vua',[(1.25,2.2),(1.2,12),(1.05,22),(1.6,22.8),(1.9,24.2)],x,0,6.2,12,W_); s.box('vua',x,24.2,6.2,3.4,1,3.4,W_)
            s.box('vua',0,25.2,2.4,32,3,11.4,W_,sub=10,bot=True); s.pic('bien1',0,25.5,8.14,17,2.4); s.box('vua',0,28.2,2.4,34,1,13.4,W_); s.box('vua',0,29.2,1,28,5,8,V,sub=10); s.box('vua',0,34.2,1,30,.9,9.4,W_); s.box('vua',0,35.1,1,12,3,5,V); s.silh if 0 else s.box('vua',0,38.1,1,13.4,.8,6,W_); [s.lathe('vua',[(1,0),(1.4,1),(.9,2.4),(0,3.6)],sg*13.4,35.1,3,8,W_) for sg in(-1,1)]
            s.flag(0,38.6,1,15,10); [s.flag(x,35,-1,10,6,ph=i) for i,x in enumerate((-9.6,9.6))]; [s.flag(sg*x,26.4,-4 if x>16 else -1,10,6,ph=x) for sg in(-1,1) for x in(18,22)]
        # cua so hai ben mat truoc va hong
        for sg in(-1,1): x=sg*19; s.box('vua',x,1,15.1,5.6,10.6,.4,W_); s.pic('cuado',x,.6,15.4,4.4,9.6); s.box('vua',x,15,15.1,5.6,8.6,.4,W_); s.pic('chop',x,15.5,15.4,4.4,7.6)
        for sg in(-1,1):
            with s.at(sg*23.1,0,-6,90*sg): [(s.box('vua',u,15,0,5.4,8.8,.4,W_),s.pic('chop',u,15.4,.3,4.4,7.8)) for u in(-15,-7.5,0,7.5,15)]
        # hai canh thap co hien
        for sg in(-1,1): s.box('vua',sg*30,0,-6,14,9.4,34,V,sub=9); s.rail([(sg*24 if sg<0 else 24,11.4),(sg*36.6,11.4)] if sg>0 else [(-36.6,11.4),(-24,11.4)],9.4,2.8,W_,cell='contien',post=W_,every=7,knob=False,pw=1.4); s.box('vua',sg*30,8.8,-6,15,.9,35,W_); s.pic('cuado',sg*30,.2,11.1,5,8); s.roof if 0 else [s.pic('chop',sg*37.1,1.4,u,4.4,6.6,r=90*sg) for u in(-18,-10,-2,6)]
    with s.env():
        [s.pot(sg*x,14,1.3,0,seed=int(x)) for sg in(-1,1) for x in(47,57,67)]; canh(s,[(-60,-34,1.35),(60,-34,1.35),(-62,-4,1.25),(62,-4,1.25),(-34,-56,.9),(34,-56,.9)],31,14,cols=('#4f8035','#6d9c42','#c8502f','#649a40'),tr=1.6); [s.lamp(sg*50,26,24,two=True) for sg in(-1,1)]
        oto(s,-34,44,0,'#e8e8e4'); oto(s,38,56,180,'#c0392b'); [xemay(s,x,z,r,c) for x,z,r,c in((-6,43,0,'#2f5f9a'),(8,48,0,'#c0392b'),(58,43,0,'#2f7f6a'),(-54,56,180,'#c0392b'))]
def khanh_hoa_l2(s):
    """Thap Tram Huong: bup sen hong hai tang canh cao vut, kinh toi giua cac canh, song cuon chan thap, quang truong bien, bai cat, dua"""
    P_='#e8a890'; K='#24424e'
    def bo(X,Z): return np.clip((Z-34-3*np.sin(X*.06))/5,-1,1)
    s.cell('chu',30,3.4,bien('THÁP TRẦM HƯƠNG','#c9a890','#fff2d0','#d8b8a0'),10); s.cell('kinhx',8,14,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#24424e')]+[d.line((0,H*i/9,W,H*i/9),fill='#5f8a98',width=3) for i in range(1,9)]+[d.line((W*i/4,0,W*i/4,H),fill='#4a7282',width=2) for i in range(1,4)],9)
    g=s.ground('co','#6fa045'); g.paint(('r',-78,-62,78,-30),'cat' if 0 else 'dat','#ecd9ae',rough=.5); g.paint(('c',0,2,42),'lat','#d9cbb8',12,edge='#b5a894'); g.paint(('r',-78,46,78,62),'nhua','#8d9092',edge='#d5cfc2'); g.lines([[(-78,54),(78,54)]],.6,'#e8e4d4'); g.paint(('r',-10,38,10,46),'lat','#d9cbb8',10)
    X=np.linspace(-78,78,12); zb=-46+2*np.sin(X*.08); s.grid('nuoc',np.stack([np.stack([X,X*0+.35,zz],1) for zz in(zb,(zb-62)/2,X*0-62)],1),'#3fa8b5',ao=.4); s.tube('nhua',[(x,.5,-46+2*math.sin(x*.08)) for x in np.linspace(-77,77,15)],.4,'#ffffff',4)
    s.lathe('vua',[(34,0),(34,1.2),(31,1.2),(31,2.4),(28,2.4),(28,3.8),(0,3.8)],0,0,2,28,'#d9b8a2',crease=20)
    with s.at(0,0,36.4): s.box('vua',0,0,0,46,4.6,2,'#c9a890',sub=9); s.pic('chu',0,.6,1.04,34,3.6)
    with s.at(0,3.8,2):
        def tang(n,R,H,y0,rot,w=1.18,topk=.10,bup=.12,c=P_,mu=.0):
            t=np.linspace(0,1,9); prof=R*(1+bup*np.sin(t*pi*.9))*(1-t**2.2*(1-topk)); wid=np.clip(1-t**2.2,0,1)**.75
            for k in range(n):
                a0=rot+k*2*pi/n; u=np.linspace(-1,1,5); half=pi/n*w
                Pn=np.stack([np.stack([(prof+.9*(1-uu*uu))*np.sin(a0+uu*half*wid),y0+H*t,(prof+.9*(1-uu*uu))*np.cos(a0+uu*half*wid)],1) for uu in u]); s.grid('vua',Pn,np.broadcast_to(hx(c)*(.93+.10*t[None,:,None]),Pn.shape),None,smooth=True); In=Pn.copy(); In[...,[0,2]]*=.94; s.grid('vua',In,hx(c)*.7,None,smooth=True,flip=True); [s.tube('vua',Pn[i],.34,hx(c)*1.06,3) for i in(0,-1)]
        # loi kinh
        s.lathe('at',[(12.4,0),(13.2,12),(12.6,26),(9,40)],0,0,0,16,'#ffffff') if 0 else None
        for k in range(12):
            a=(k+.5)*2*pi/12; q=np.linspace(0,1,5); rr=np.interp(q,[0,.35,.75,1],[12.6,13.4,11.4,8]); b0,b1=a-pi/12,a+pi/12; u0,v0,u1,v1=s.uv('kinhx'); Pn=np.stack([np.stack([rr*np.sin(b),q*44,rr*np.cos(b)],1) for b in(b0,b1)]); U=np.stack([np.stack([q*0+(u0 if j==0 else u1),v1+(v0-v1)*q],1) for j in(0,1)]); s.grid('at',Pn,'#ffffff',U)
        tang(6,14.8,50,0,0,w=.80,topk=.60,bup=.16); s.lathe('at',[(9,44),(6.4,48),(0,49)],0,0,0,12,hx(K)) if 0 else s.lathe('bong',[(8.2,43.8),(6.6,48),(5.4,52)],0,0,0,12,K); tang(5,7.6,34,40,.3,w=.86,topk=.42,bup=.18,c='#efb39c'); s.lathe('bong',[(6.4,40),(6.8,52),(5,64),(3.4,70)],0,0,0,12,K); tang(4,4.4,20,64,.2,w=1.05,topk=.06,bup=.14,c='#f2bda8'); s.lathe('vua',[(1,80),(.5,86),(.2,92)],0,0,0,6,'#efb39c')
        # song cuon
        for k in range(6):
            a=k*pi/3+pi/6
            with s.at(20*math.sin(a),0,20*math.cos(a),math.degrees(a)): t=np.linspace(0,2.3*pi,14); rr=4.4*(1-t/(2.9*pi)); s.tube('vua',[(-1.4+r_*math.cos(tt+pi*.5),4.6+r_*math.sin(tt+pi*.5),0) for r_,tt in zip(rr,t)],[1.9-.07*i for i in range(14)],'#e2a08a',6); s.lathe('vua',[(2.6,0),(2.8,1.6),(1.6,3),(0,3.4)],3.6,0,0,8,'#dd9880'); s.lathe('vua',[(2.2,0),(2.4,1.4),(1.2,2.6),(0,3)],-5.4,0,.6,8,'#e8ac96')
        [s.stairs('da',0,-3.8,0,33.6,27.6,10,5,'#d8cbb8')]
    with s.env():
        [s.palm(x,z,h,10,seed=i,lean=3) for i,(x,z,h) in enumerate(((-64,-34,32),(-46,-36,28),(48,-36,30),(66,-34,33),(-62,18,30),(62,18,30)))]; [s.pot(sg*x,z,1.3,0,seed=int(x)) for sg in(-1,1) for x,z in((14,42),(28,41))]; canh(s,[(-66,38,.75),(66,38,.75)],28,12)
        for x,z,c in((-30,-41,'#4a7fc0'),(-12,-42,'#e8e4da'),(20,-42,'#d8483a'),(36,-41,'#e8b83a')): s.tube('kim',[(x,0,z),(x,8,z)],.2,'#d5d8da',4); s.lathe('tron',[(4,0),(2.2,1.4),(0,2)],x,7,z,8,c); s.lathe('tron',[(0,1.8),(4,-.1)],x,7,z,8,hx(c)*.6)
        oto(s,-36,50,0,'#e8e8e4'); xemay(s,20,50,0,'#c0392b'); xemay(s,-10,58,180,'#2f5f9a'); oto(s,44,58,180,'#d8a83a'); s.boat(-40,-56,14,8,.3,'#2f5f9a',None); [s.lamp(sg*40,40,20,two=True) for sg in(-1,1)]
def lam_dong_l2(s):
    """Ga Da Lat: ba mai chop nhon ngoi do mat tien vang, dong ho, cua kinh trang hinh thoi, hai canh thap, mai hien; dau may hoi nuoc va duong ray"""
    V='#ecc05a'; R_='#8a2f24'; M='#c86a45'; W_='#f4ecda'
    def oct_(d,W,H): d.rectangle((0,0,W,H),fill='#f4ecda'); [d.rectangle((W*(.06+i*.235),H*(.03+j*.162),W*(.06+i*.235+.17),H*(.03+j*.162+.12)),fill=('#8ab0b8','#d8a84a','#6a98a5')[(i+j)%3]) for i in range(4) for j in range(6)]
    s.cell('kinhm',7,11,oct_,9); s.cell('dai',10,3,lambda d,W,H:[d.rectangle((0,0,W,H),fill=W_)]+[d.rectangle((W*(i+.14)/6,H*.12,W*(i+.86)/6,H*.88),fill='#5a7880') for i in range(6)],9); s.cell('bien1',10,2.4,bien('ĐÀ LẠT','#ecc05a','#8a2f24','#8a2f24',serif=False),13); s.cell('cua',5,8,cua_ban(4,'#8a2f24','#661f18','#a84a38'),8)
    s.cell('dh',4,4,lambda d,W,H:[d.rectangle((0,0,W,H),fill=V),d.ellipse((W*.04,H*.04,W*.96,H*.96),fill='#8a2f24'),d.ellipse((W*.12,H*.12,W*.88,H*.88),fill='#fbf6ea')]+[d.line((W*(.5+.30*math.cos(i*pi/6)),H*(.5+.30*math.sin(i*pi/6)),W*(.5+.36*math.cos(i*pi/6)),H*(.5+.36*math.sin(i*pi/6))),fill='#2a2a2a',width=3) for i in range(12)]+[d.line((W*.5,H*.5,W*.5,H*.22),fill='#1a1a1a',width=4),d.line((W*.5,H*.5,W*.68,H*.58),fill='#1a1a1a',width=5)],14)
    g=s.ground('co','#6a9a48'); g.paint(('r',-74,-34,74,16),'lat','#d3c4ac',12,edge='#a5988a'); g.paint(('r',-78,-62,78,-38),'dat','#a89a88',rough=.3); g.paint(('r',-7,14,7,62),'gach','#c98a72',10); g.flowers(('r',-60,24,-12,54),['#e8508a','#e8c84a','#f4f0e4','#8a5ab5'],.10); g.flowers(('r',12,24,60,54),['#e8508a','#e8c84a','#f4f0e4','#8a5ab5'],.10)
    with s.at(0,0,-8):
        s.box('da',0,0,0,126,1.6,30,'#b5a894',sub=9)
        # hai canh
        for sg in(-1,1):
            with s.at(sg*40,1.6,0):
                s.box('vua',0,0,0,34,11,20,V,sub=9,top=False); s.box('vua',0,0,0,34.4,1.6,20.4,R_); [s.pic('cua',-12.6+i*8.4,.2,10.12,5.4,6.6) for i in range(4)]; [s.pic('dai',-12.6+i*8.4,7.4,10.12,8,2.6) for i in range(4)]; [s.pic('dai',-12.6+i*8.4,3,-10.12,8,5,r=180) for i in range(4)]; s.pic('dai',sg*17.12,3,0,14,5,r=90*sg)
                s.box('ngoi',0,7.,12.4,36,.7,5.4,M,sub=9,bot=True); s.box('vua',0,6.2,14.9,36,1,.6,W_); [s.box('vua',-15+i*10,0,14.4,1,6.4,1,W_) for i in range(4)]
                O=s.rect(40,26,5); s.roof(O,s.rect(26,3,.4),10.6,11,M,lift=0,cong=.92,sub=7,nv=3,hip=hx(M)*.85,hipr=.5,dao=False,nu0=2); s.box('ngoi',0,21.4,0,26,.8,2.4,hx(M)*.85)
        # ba mai chop
        s.box('vua',0,1.6,0,50,15,24,V,sub=9,top=False); s.box('vua',0,1.6,0,50.4,2,24.4,R_)
        for i in range(3):
            x=(i-1)*16.4; h=36. if i==1 else 33.
            with s.at(x,1.6,0):
                w=16.4; ye=15.; 
                for r in(0,180):
                    with s.at(0,0,0,r): s.silh('vua',[(-w/2,ye),(0,h),(w/2,ye),(w/2,ye-1),(-w/2,ye-1)],V,1.) if 0 else None; zf=13.2; P=A([[(-w/2,ye-.2,zf),(w/2,ye-.2,zf),(0,h,zf)]],float); s.add('vua',P,np.broadcast_to(A([0,0,1.]),P.shape),P[...,[0,1]]*A([1,-1]),V); s.quad('vua',(-w/2,0,zf),(w/2,0,zf),(w/2,ye,zf),(-w/2,ye,zf),V); s.pic('kinhm',0,8.4,zf+.1,8.4,12.6) if r==0 else s.pic('dai',0,6,zf+.1,12,5); [s.bar('vua',(sg*w/2,ye-.4,zf+.4),(0,h+.4,zf+.4),1.2,'#c0452f') for sg in(-1,1)]
                    # hai mai doc
                for sg in(-1,1): q=[(sg*(w/2+.2),ye-.4,14.6),(sg*(w/2+.2),ye-.4,-14.6),(0,h+.3,-14.6),(0,h+.3,14.6)]; L=math.hypot(w/2,h-ye); s.grid('ngoi',np.stack([np.stack([A(q[0]),A(q[1])]),np.stack([A(q[3]),A(q[2])])]),M,A([[[0,0],[29,0]],[[0,-L],[29,-L]]]),flip=sg>0); s.grid('go',np.stack([np.stack([A(q[0]),A(q[1])]),np.stack([A(q[3]),A(q[2])])])-A([0,.7,0]),'#5a3a26',flip=sg<0)
                if i==1: s.pic('dh',0,23.4,13.5,5.2,5.2); s.flag(-5,h-8,8,12,6) if 0 else None
                else: s.flag(0,h,10,8,6,star=True,ph=i)
        for i in(-1,1): s.box('vua',i*8.2,1.6,13.4,1.4,16,1.4,W_)
        s.pic('bien1',0,13.4+1.6-.4,14.0 if 0 else 14.6,11,2.6) if 0 else None
        # mai hien giua cong tron
        s.loft('vua',s.rect(54,12,3),[(0,0),(.5,.4),(.5,1.4),(0,1.8)],W_,0,8.4,18,sub=9,cap=True,capm='ngoi',capc=M,botcap=True); s.pic('bien1',0,8.5,24.7,12,1.8) ; [s.box('vua',x,0,22.4,1.6,8.4,1.6,R_) for x in(-22,-11,11,22)]; [s.pic('cua',x,1.8,13.4,6,6.4) for x in(-16,0,16)]
    # duong ray + dau may
    for z in(-44,-52): [s.bar('kim',(-77,1.5,z+k),(77,1.5,z+k),.45,'#8a8f94') for k in(-1.9,1.9)]; [s.box('go',-75+i*5,.4,z,1.5,.8,6.4,'#5f4a3a') for i in range(31)]
    with s.at(6,1.8,-44): daumay(s)
    with s.env():
        T=((-68,-54,30),(68,-54,30),(-70,34,28),(70,34,28),(-66,-20,24),(68,-22,24),(-44,-58,26),(44,-58,26)); [s.pine(x,z,h,8,'#4a7a48',seed=i,tiers=5) for i,(x,z,h) in enumerate(T)]; [s.crown(sg*x,3,z,3.6,'#4f8038','lanho',10,seed=int(x)+sg,sq=.95,core=.8) for sg in(-1,1) for x,z in((12,22),(12,38),(12,54),(36,22))]; oto(s,-40,13,0,'#e8e8e4'); [s.lamp(sg*20,18,18) for sg in(-1,1)]
def daumay(s):
    """dau may hoi nuoc va mot toa xe"""
    D='#23272b'; [s.tube('son',[(x,1.9,sg*2.2),(x,1.9,sg*2.9)],1.9,'#8a2f24',12) for x in(-3,1.6,6.2) for sg in(-1,1)]; [s.tube('son',[(x,1.1,sg*2.2),(x,1.1,sg*2.8)],1.1,'#8a2f24',9) for x in(10.4,13) for sg in(-1,1)]; s.box('son',4,2.4,0,24,1,5.4,D)
    s.tube('son',[(-1,6,0),(14.6,6,0)],2.6,D,14); s.tube('kim',[(14.6,6,0),(15.1,6,0)],2.3,'#5a5f64',14); [s.tube('kim',[(x,6,0),(x+.4,6,0)],2.72,'#b5883a',14,cap=False) for x in(2,6,10)]; s.lathe('son',[(1,0),(.8,3),(1.4,4.4),(1.2,4.6)],12.4,8.2,0,10,D); s.lathe('kim',[(1.2,0),(1.2,1.2),(.4,2),(0,2.2)],7,8.3,0,10,'#b5883a'); s.lathe('son',[(1.2,0),(1.1,1.2),(0,1.8)],3.4,8.3,0,10,D)
    s.box('son',-4.4,3.4,0,6.4,8,5.8,D,sub=9); s.box('bong',-4.4,7.6,0,4.4,2.4,5.94,'#8aa5ad'); s.box('son',-4.4,11.4,0,8,.7,7,'#8a2f24'); s.silh if 0 else s.box('son',16,1.2,0,1,1.8,5.6,'#8a2f24'); s.lathe_x if 0 else s.lathe('den',[(0,0),(.7,.4),(0,.8)],15,8.6,0,7,'#ffe9b0',ao=0)
    with s.at(-22,0,0): s.box('son',0,2.6,0,24,6.6,5.8,'#2f5f4a',sub=9); s.box('bong',0,5.4,0,22,2.4,5.94,'#c9b880'); s.loft('son',s.rect(25,6.6,.8),[(0,9.2),(-.6,10.2),(-1.8,10.8)],'#d9d0bc',cap=True); [s.box('son',-10+i*4,5.2,b*2.98,.5,2.8,.1,'#2f5f4a') for i in range(6) for b in(-1,1)]; [s.tube('son',[(x,1.3,sg*2.2),(x,1.3,sg*2.8)],1.3,'#3a3d42',9) for x in(-8.6,-5.6,5.6,8.6) for sg in(-1,1)]
