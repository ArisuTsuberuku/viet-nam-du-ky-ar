from mau import *
from khoi_11 import oto,xemay
def tp_hcm_l1(s):
    """Cho Ben Thanh: cua Nam tuong kem, vom lon, thap dong ho vuong loe hien, mai ngoi do bon mai; hanh lang vom hai ben; nha long cho mai ngoi hai lop"""
    V='#efdcb8'; T='#faf0da'; R_='#b5482f'; r12=range(12)
    def dh(d,W,H):
        d.rectangle((0,0,W,H),fill=V); d.ellipse((W*.03,H*.03,W*.97,H*.97),fill='#faf0da'); d.ellipse((W*.08,H*.08,W*.92,H*.92),fill='#2f6f9a'); d.ellipse((W*.15,H*.15,W*.85,H*.85),fill='#f7f3ea')
        for i in r12: a=i*pi/6; d.line((W*(.5+.24*math.sin(a)),H*(.5-.24*math.cos(a)),W*(.5+.33*math.sin(a)),H*(.5-.33*math.cos(a))),fill='#2f6f9a',width=15)
        d.line((W*.5,H*.5,W*.5,H*.24),fill='#1f4a68',width=15); d.line((W*.5,H*.5,W*.66,H*.60),fill='#1f4a68',width=18)
    def chop(d,W,H): d.rectangle((0,0,W,H),fill='#8b8474'); [d.line((0,H*i/12,W,H*i/12),fill='#b9b09c' if i%2 else '#6f695c',width=12) for i in range(13)]
    def loc(d,W,H): d.rectangle((0,0,W,H),fill='#f5e8cc'); [d.rectangle((W*(i+.2)/12,H*(j+.16)/2,W*(i+.8)/12,H*(j+.84)/2),fill='#a08c6c') for i in range(12) for j in range(2)]
    def hieu(c): return lambda d,W,H:[d.rectangle((0,0,W,H),fill='#4a4438'),d.rectangle((W*.05,H*.05,W*.95,H*.34),fill=c),d.rectangle((W*.12,H*.14,W*.7,H*.24),fill='#f4efe0'),d.rectangle((W*.06,H*.40,W*.94,H),fill='#7d8a8c')]+[d.line((0,H*(.42+i*.08),W,H*(.42+i*.08)),fill='#98a5a6',width=6) for i in range(8)]
    s.cell('dh',5,5,dh,15); s.cell('chop',6,6,chop,8); s.cell('loc',14,3,loc,8); s.cell('h1',7,8,hieu('#2f78b0'),8); s.cell('h2',7,8,hieu('#c0452f'),8); s.cell('h3',7,8,hieu('#3f8a5a'),8); s.cell('chu',24,3.2,bien('CHỢ BẾN THÀNH','#efdcb8','#3a3026','#efdcb8'),16)
    s.cell('phu',4,5,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c9a050'),d.rectangle((W*.1,H*.08,W*.9,H*.92),fill='#e4c98a'),d.ellipse((W*.25,H*.2,W*.75,H*.62),fill='#a5803a'),d.rectangle((W*.2,H*.68,W*.8,H*.8),fill='#a5803a')],8)
    s.cell('chop2',12,3,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#6b5a44')]+[d.rectangle((W*(i+.1)/14,0,W*(i+.5)/14,H),fill='#e4d4b0') for i in range(14)],8)
    g=s.ground('nhua','#8b8e92'); g.paint(('r',-78,-62,78,20),'gach','#c9a08a',12,edge='#d9d0c0'); g.lines([[(x,26),(x,56)] for x in range(-20,21,5)],2.4,'#eeeadc'); g.lines([[(a,41),(a+9,41)] for a in list(range(-76,-30,15))+list(range(28,76,15))],.7,'#e8e4d4')
    zf=2.
    # nha long cho
    s.box('vua',0,0,-30,146,12.4,54,V,sub=12,top=False); s.roof(s.rect(152,60),s.rect(112,16),12.2,8.6,R_,z=-30,lift=0,cong=1.05,sub=7,nv=2,hip=hx(R_)*.8,hipr=.6,dao=False,nu0=3); s.box('vua',0,20,-30,108,5,13,V,sub=14,top=False)
    for r,z in((0,-23.4),(180,-36.6)): [s.pic('chop2',x,20.8,z,13,3.6,r=r) for x in range(-45,46,15)]
    s.roof(s.rect(114,20),s.rect(98,.8),24.6,7.6,R_,z=-30,lift=0,cong=1.05,sub=7,nv=2,hip=hx(R_)*.8,hipr=.6,dao=False,nu0=3); s.box('ngoi',0,32,-30,99,.7,1.6,hx(R_)*.8)
    for x in(-50,50):    # hai mai ngang
        with s.at(x,0,-8): s.roof(s.rect(30,22),s.rect(20,.6),12.2,8,R_,lift=0,cong=1.05,sub=7,nv=2,hip=hx(R_)*.8,hipr=.6,dao=False,nu0=2)
    # hanh lang vom hai ben
    for sg in(-1,1):
        with s.at(sg*53,0,zf+2):
            s.wall('vua',44,14,1.6,[dict(x=(i-1.5)*10.8,w=8.6,h=5.4,k='vom',t=1.6,trim=(.9,.4,T)) for i in range(4)],V,sub=11,back=False); [s.pic(('h1','h2','h3','h1')[(i+(sg>0))%4],(i-1.5)*10.8,0,-5.2,9.6,9.8) for i in range(4)]; s.box('vua',0,12.6,-1,45,2.2,4,T,sub=14,bot=True); s.box('vua',0,14.8,-3,45,.9,8,T); [s.box('vua',(i-2)*10.8,0,.4,1.9,12.6,1,T) for i in range(5)]
            s.box('nhua',0,0,-2.4,44,.3,5.6,'#a59a88')
    # khoi giua
    with s.at(0,0,zf+8):
        def khoi(w,h,x): 
            with s.at(x,0,0): s.wall('vua',w,h,12,[dict(x=0,w=10,h=9.4,k='vuong',t=1.8,trim=(.9,.5,T),f=('at','#ffffff','chop'))],V,sub=10,top=True); s.pic('loc',0,13.2,.12,13.4,2.9); s.pic('phu',0,18.2,.2,3,3.8); s.box('vua',0,h-2,-5.6,w+.9,1.1,13.2,T,sub=14,bot=True); s.box('vua',0,h,-5.8,w+.4,1.2,12.6,T)
        khoi(18,25,-23); khoi(18,25,23)
        with s.at(0,0,1.2):
            s.wall('vua',28,33,13,[dict(x=0,w=13.6,h=13.6,k='vom',t=6,trim=(1.3,.7,T),f=('tron','#2a2622'),**{'in':5.8})],V,sub=10,top=True); [s.box('vua',sg*12.6,0,.5,2.4,32,1.2,T,sub=12) for sg in(-1,1)]; s.box('vua',0,31.6,-5.8,29,1.2,14.4,T,sub=14,bot=True); s.box('vua',0,33,-5.8,28.6,1,14,T); s.pic('phu',0,23.6,.3,4.2,5.4); s.pic('chu',0,34,1.32,24.4,3.3); s.quad('vua',(12.4,34,1.2),(-12.4,34,1.2),(-12.4,37.2,1.2),(12.4,37.2,1.2),V)
            for sg in(-1,1): s.box('kim',sg*4.8,0,-4,.3,9.6,.3,'#6a6458')
            s.box('go',0,11.4,-4.6,13,.6,1.6,'#c9b48a') 
    # thap
    with s.at(0,33,zf-3.2):
        w=20.5; s.box('vua',0,0,0,w+2,2.6,w+2,T,sub=11); s.box('vua',0,2.6,0,w-2,20,w-2,V,sub=9,top=False)
        for a in range(4):
            with s.at(0,0,0,a*90):
                [s.box('vua',sg*(w/2-2.2),2.6,w/2-2.2,3.4,20,3.4,T,sub=11,top=False) for sg in(1,)]; s.pic('dh',0,5.6,w/2-.7,10.4,10.4); s.box('vua',0,17.2,w/2-1,12,1,1.2,T); s.pic('chop2',0,18.8,w/2-.8,11,2.8)
        s.loft('vua',s.rect(w,w),[(-1,21.6),(.4,22.4),(.4,23.2),(1.8,25.4),(1.8,26.2)],T,sub=11,cap=True); s.box('vua',0,26.2,0,w-1,4.4,w-1,V,sub=11,top=False)
        for a in range(4):
            with s.at(0,0,0,a*90): s.pic('chop2',0,26.8,w/2-.4,15,3.2); [s.box('vua',sg*(w/2+.6),26.2,w/2+.6,1.3,4.6,1.3,T) for sg in(1,)]; [s.box('vua',u,26.2,w/2+.6,1,4.6,1,T) for u in(-4,4)]
        s.roof(s.rect(w+10,w+10),s.rect(1,1),30.2,8.6,R_,lift=.4,cong=1.25,sub=6,nv=4,hip=hx(R_)*.85,hipr=.6,dao=False,nu0=2,soffit='#d9c49a'); s.lathe('kim',[(1.1,0),(.9,1),(.4,1.8),(.9,2.8),(.3,4),(.16,10.5)],0,38.4,0,7,'#5a5f64')
    with s.env():
        for sg in(-1,1):
            [s.pot(sg*x,19,1.5,0,seed=int(x)) for x in(12.5,33,46)]
            for x in(21,60):
                [s.crown(sg*x,2.6+j*3.6,18,3.3-j*.7,'#4a7f38','lanho',9,seed=x+j,sq=.62,core=.8) for j in range(3)]; s.tube('go',[(sg*x,0,18),(sg*x,10,18)],.5,'#6b4c33',5)
            s.lamp(sg*39,23,28,two=True); s.flag(sg*30,17,20,13,8)
        canh(s,[(-70,-56,.8),(70,-56,.8)],26,11); oto(s,-58,34,0,'#e8e8e4'); oto(s,50,34,0,'#d8a83a'); oto(s,34,50,180,'#e8e8e4','xe'); oto(s,-44,52,180,'#c0392b')
        [xemay(s,x,z,r,c) for x,z,r,c in((-34,30,0,'#c0392b'),(-27,46,180,'#2f5f9a'),(28,28,0,'#2f7f6a'),(66,46,180,'#c0392b'),(12,47,180,'#d8a83a'),(-66,46,180,'#2f7f6a'))]
def tp_hcm_l3(s):
    """Landmark 81: bo ong vuong giat cap quanh loi, gan dung sang mau, chop thap co cot; khoi de trung tam thuong mai, cong vien va khu can ho ven song"""
    def mat(d,W,H):
        d.rectangle((0,0,W,H),fill='#243846'); nx=6; ny=10; r=np.random.default_rng(4)
        for j in range(ny):
            for i in range(nx): c=('#33505f','#3f6374','#2c4554','#557d8c','#f2d79a')[int(r.choice(5,p=[.34,.27,.22,.10,.07]))]; d.rectangle((W*(i+.12)/nx,H*(j+.14)/ny,W*(i+.88)/nx,H*(j+.90)/ny),fill=c)
        for i in range(nx+1): x=W*i/nx; d.line((x,0,x,H),fill='#d8dbd8',width=12)
    def canho(d,W,H):
        d.rectangle((0,0,W,H),fill='#d9cdb8')
        for j in range(10):
            for i in range(5): d.rectangle((W*(i+.16)/5,H*(j+.2)/10,W*(i+.84)/5,H*(j+.82)/10),fill='#5b6f78' if (i+j)%3 else '#7d929a')
            d.line((0,H*j/10,W,H*j/10),fill='#f2ead8',width=9)
    s.cell('mat',11,18,mat,9); s.cell('canho',11,18,canho,7); s.cell('de',16,6,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#2b3a44')]+[d.rectangle((W*(i+.08)/8,H*(j+.1)/2,W*(i+.92)/8,H*(j+.9)/2),fill=('#6f94a5','#f0d8a0','#557a8a')[(i*3+j)%3]) for i in range(8) for j in range(2)],8); s.cell('chu',18,2.6,bien('LANDMARK 81','#2b3a44','#f4e4b8','#2b3a44',serif=False),14)
    def zs(x): return -47+5*np.sin(x*.035+.6)
    g=s.ground('co','#6fa548'); g.paint(('c',0,2,44),'lat','#d5cfc4',10,edge='#f0ebe0'); g.paint(('r',-78,40,78,56),'nhua','#8b8e92',edge='#d9d5ca'); g.lines([[(a,48),(a+8,48)] for a in range(-76,72,14)],.7,'#eeeadc'); g.paint(('path',[(-70,30),(-52,8),(-40,-12),(-62,-32)],4),'lat','#e4d8c4',8); g.paint(('path',[(70,30),(52,8),(42,-14),(62,-32)],4),'lat','#e4d8c4',8); g.flowers(('c',-58,20,10),['#e8508a','#f4c84a','#f4f0e4'],.12); g.flowers(('c',58,20,10),['#e8508a','#f4c84a','#f4f0e4'],.12)
    X=np.linspace(-78,78,14); zz=zs(X); s.grid('nuoc',np.stack([np.stack([X,X*0+.3,q],1) for q in(zz,(zz-62)/2,X*0-62)],1),'#5f9a94',ao=.5); s.tube('vua',[(x,.5,zs(x)+.3) for x in np.linspace(-77.5,77.5,14)],.7,'#d5cdbd',5)
    # khoi de
    s.loft('vua',s.rect(74,52,6),[(1,0),(1,.8),(0,.8)],'#c9c4b8',0,0,0,sub=16,cap=True,capm='lat',capc='#d5cfc4')
    for w,d,y0,h in((62,42,.8,6.4),(56,37,8.,5.6),(48,32,14.4,4.6)):
        s.box('vua',0,y0,0,w-1,h,d-1,'#2b3a44',sub=99,top=False); n=int(w/11); m=int(d/11); [s.pic('de',(i-(n-1)/2)*(w-1)/n,y0+.4,sg*(d/2-.4),(w-2)/n,h-.8,r=0 if sg>0 else 180) for i in range(n) for sg in(-1,1)]; [s.pic('de',sg*(w/2-.4),y0+.4,(i-(m-1)/2)*(d-1)/m,(d-2)/m,h-.8,r=90*sg) for i in range(m) for sg in(-1,1)]; s.box('vua',0,y0+h,0,w+1.4,.9,d+1.4,'#e9e4d8',sub=14,bot=True)
    s.box('vua',0,6.8,22.4,26,1,6,'#e9e4d8',bot=True); s.box('son',0,7.8,22.6,23,3.4,.8,'#2b3a44'); s.pic('chu',0,8.,23.1,22,3); [s.box('kim',x,0,24.4,.6,6.8,.6,'#c9ccd0') for x in(-11,-4,4,11)]
    # bo ong
    q=8.6; y0=19.; O=[(0,0,137),(0,-1,122),(1,0,113),(0,1,104),(-1,0,128),(1,-1,95),(-1,-1,86),(1,1,77),(-1,1,68),(0,2,50),(0,-2,58),(2,0,64),(-2,0,42)]; hm={(a,b):h for a,b,h in O}
    for a,b,h in O:
        ww=q; x,z=a*q,b*q; top=h
        for k,(dx,dz) in enumerate(((0,1),(1,0),(0,-1),(-1,0))):
            lo=max(y0,hm.get((a+dx,b+dz),0)); n=max(1,round((h-lo)/17)) if h-lo>1 else 0
            with s.at(x+dx*q/2,0,z+dz*q/2,(0,90,180,-90)[k]):
                for j in range(n): s.pic('mat',0,lo+(h-lo)*j/n,.0,q,(h-lo)/n)
                if n: [s.box('son',u,lo,.25,.42,h-lo+(2.6 if abs(u)>3 else 1.4),.7,'#e6dfcc',sub=99) for u in(-q/2+.2,-q/6,q/6)]
        s.box('son',x,h,z,q-.2,.6,q-.2,'#c9c4b4',sub=99); s.box('son',x,h+.5,z,q*.55,1.8,q*.55,'#5a6a72',sub=99)
    # chop
    with s.at(0,137,0):
        for i,(w,h) in enumerate(((6.8,7),(5,6),(3.2,5.6))): y=sum((7,6,5.6)[:i]); s.box('bong',0,y,0,w-1,h,w-1,'#35505e',sub=99); [s.box('son',sx*(w/2-.3),y,sz*(w/2-.3),.6,h+1.2,.6,'#ece4cf',sub=99) for sx in(-1,1) for sz in(-1,1)]; s.box('son',0,y+h-.5,0,w,.5,w,'#ece4cf',sub=99)
        s.tube('kim',[(0,18,0),(0,27,0)],[.7,.25],'#d5d8da',6); s.lathe('den',[(0,0),(.6,.5),(0,1.1)],0,26.8,0,6,'#ff5a4a',ao=0)
    with s.env():
        for i,(x,z,h,r) in enumerate(((-60,-24,46,8),(-40,-34,52,-6),(60,-24,50,-8),(41,-34,44,6))):
            with s.at(x,0,z,r): w=11.5; n=3; [[s.pic('canho',(w/2)*math.sin(k*pi/2),2+(h-2)*j/n,(w/2)*math.cos(k*pi/2),w,(h-2)/n,r=k*90) for j in range(n)] for k in range(4)]; s.box('vua',0,0,0,w+1.4,2.2,w+1.4,'#c9bfa8'); s.box('vua',0,h,0,w+.8,1.2,w+.8,'#efe6d2',sub=99,bot=True); s.box('vua',0,h+1.2,0,w*.5,3,w*.5,'#d9cdb8',sub=99); [s.box('vua',sx*w/2,2,sz*w/2,1,h-2,1,'#efe6d2',sub=99,top=False) for sx in(-1,1) for sz in(-1,1)]
        canh(s,[(-68,2,.9),(68,2,.9),(-48,30,.8),(48,30,.8),(-70,34,.75),(70,34,.75),(-26,-37,.6),(26,-37,.6)],25,11); [s.palm(sg*x,36,18,7,seed=int(x),lean=.6) for sg in(-1,1) for x in(18,32)]; oto(s,-50,44,0,'#e8e8e4'); oto(s,20,44,0,'#c0392b'); oto(s,46,52,180,'#e8b83a'); oto(s,-20,52,180,'#2f5f9a','xe'); s.boat(-30,-56,15,6,.3,'#f0ece0',None); s.boat(40,-55,12,-8,.3,'#7a4a2c')
        s.lathe('da',[(8,0),(8,1),(7,1),(7,.7),(0,.7)],0,.1,33.6,20,'#d9d2c4'); s.lathe('nuoc',[(6.9,0),(0,.05)],0,.9,33.6,16,'#8fd0dc'); [s.tube('bong',[(4*math.sin(a),1,33.6+4*math.cos(a)),(2.4*math.sin(a),4.4,33.6+2.4*math.cos(a)),(.8*math.sin(a),1.4,33.6+.8*math.cos(a))],.25,'#e4f4f8',4) for a in np.linspace(0,2*pi,9)[:-1]]
def tay_ninh_l2(s):
    """Toa Thanh Tay Ninh: hai thap Hiep Thien Dai, cua truoc hai tang co Thien Nhan, chanh dien chin cap mai ngoi do hai lop, thap tron Nghinh Phong, Bat Quai Dai"""
    V='#efc464'; K='#f7e3a8'; R_='#c05a3c'; X_='#4f93b5'; D='#b5322a'
    def cuaso(d,W,H):
        d.rectangle((0,0,W,H),fill=K); d.rectangle((W*.10,H*.04,W*.90,H*.96),fill='#3f7f9f'); [d.rectangle((W*(.16+i*.36),H*(.07+j*.23),W*(.48+i*.36),H*(.25+j*.23)),fill='#6fb0c9') for i in range(2) for j in range(4)]
    def phu(d,W,H):
        d.rectangle((0,0,W,H),fill=D); d.rectangle((W*.12,H*.03,W*.88,H*.97),fill='#f4e6bc'); [d.ellipse((W*.3,H*(.08+i*.18),W*.7,H*(.08+i*.18)+W*.4),fill='#b5322a' if i%2 else '#2f6f8a') for i in range(5)]
    def nhan(d,W,H):
        d.rectangle((0,0,W,H),fill='#4f93b5'); [d.line((W*.5,H*.5,W*(.5+.7*math.cos(a)),H*(.5+.7*math.sin(a))),fill='#f4d35a',width=15) for a in np.linspace(0,2*pi,25)]; d.ellipse((W*.16,H*.22,W*.84,H*.78),fill='#fbf4e0',outline='#7a3a20',width=12); d.ellipse((W*.37,H*.33,W*.63,H*.67),fill='#5a3a24'); d.ellipse((W*.45,H*.43,W*.55,H*.57),fill='#111111')
    def hoa(d,W,H):
        r=np.random.default_rng(2); d.rectangle((0,0,W,H),fill='#2f6f8a'); [d.ellipse((W*x-6,H*y-6,W*x+6,H*y+6),fill=c) for x,y,c in zip(r.random(70),r.random(70),['#f0c84a','#e8604a','#f4ecd0','#5ab08a']*18)]; d.rectangle((0,0,W-1,H-1),outline=K,width=15)
    def lan(d,W,H): d.rectangle((0,0,W,H),fill=X_); [d.ellipse((W*(i+.12)/6,H*.18,W*(i+.88)/6,H*.82),outline='#f4f0dc',width=12) for i in range(6)]
    s.cell('cs',5,11,cuaso,7); s.cell('phu',3,12,phu,7); s.cell('nhan',6,6,nhan,12); s.cell('hoa',9,7,hoa,6); s.cell('lan',12,3,lan,7); s.cell('chu',18,2,bien('ĐẠI ĐẠO TAM KỲ PHỔ ĐỘ','#2f6f8a','#f6e08a','#f4c84a'),11)
    s.cell('vomx',6,9,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#4a3a30'),d.rectangle((W*.1,H*.12,W*.9,H),fill='#7a5a40'),d.rectangle((W*.18,H*.2,W*.82,H*.94),fill='#8a4030'),d.rectangle((W*.47,H*.12,W*.53,H),fill='#4a2a20')],8)
    g=s.ground('co','#6fa045'); g.paint(('r',-32,-62,32,62),'gach','#d09a78',12,edge='#e4dcc8'); g.paint(('r',-78,38,78,54),'nhua','#a5a096',edge='#ddd5c4'); g.paint(('r',-54,-62,-46,38),'nhua','#b0aa9c'); g.paint(('r',46,-62,54,38),'nhua','#b0aa9c')
    zc=-14.; n=9; L=76.; bz=L/n; w=26.; z1=zc+L/2     # than chanh dien: tu z1 lui ve sau
    s.loft('da',s.rect(43,L+6),[(1.2,0),(1.2,1),(0,1),(0,2.2)],'#d5c8b0',0,0,zc-1,sub=11,cap=True,capm='gach',capc='#d8a080')
    for k in range(n):
        z=z1-(k+.5)*bz; e=2.2+k*.35
        for sg in(-1,1):
            # hang cot hien, vom nhon, lan can xanh
            with s.at(sg*19.6,e,z,90*sg): s.wall('vua',bz,9.4,.9,[dict(x=0,w=bz*.68,h=4.6,k='nhon',t=.9,trim=(.6,.35,K))],V,sub=12,back=False,dau=False); s.pic('lan',0,.2,-.2,bz*.9,2.2); s.lathe('vua',[(.95,0),(.62,1.2),(.62,5.2),(1.05,6.4)],bz/2,0,.5,5,K)
            s.pic('vomx',sg*13.1,e+.4,z,bz*.66,8,r=90*sg)
            # mai hien (lop duoi) giat cap, mep cong
            y=e+9.2; P=np.stack([np.stack([[sg*21.8,y+.5*abs(t)**2-.2,z+t*bz/2*1.04],[sg*17.4,y+1.7,z+t*bz/2],[sg*12.8,y+4.8,z+t*bz/2]]) for t in(1,0,-1)]); U=P[...,[2,0]]*A([1,1.15]); s.grid('ngoi',P,R_,U,flip=sg<0,smooth=True); s.grid('go',(P-A([0,.6,0]))[:,:2],'#d8a860',U[:,:2],flip=sg>0); s.tube('vua',[(sg*21.9,y+.7,z+bz*.52),(sg*17.4,y+2.1,z+bz*.5),(sg*12.8,y+5.3,z+bz*.5)],.5,K,4)
            s.pic('hoa',sg*13.1,y+4.4,z,bz*.94,2.6,r=90*sg)
            y=y+7.; P=np.stack([np.stack([[sg*15.8,y+.5*abs(t)-.1,z+t*bz/2*1.04],[sg*10.4,y+1.9,z+t*bz/2],[0,y+8.4,z+t*bz/2]]) for t in(1,-1)]); U=P[...,[2,0]]*A([1,1.15]); s.grid('ngoi',P,R_,U,flip=sg<0,smooth=True); s.grid('go',(P-A([0,.6,0]))[:,:2],'#d8a860',U[:,:2],flip=sg>0) if 1 else None; s.tube('vua',[(sg*15.9,y+.7,z+bz*.52),(sg*10.4,y+2.3,z+bz*.5),(0,y+8.9,z+bz*.5)],.55,K,4)
        s.box('vua',0,2.2,z,w,e+15,bz,V,sub=12,top=False); s.box('son',0,e+24.4,z,1.2,.9,bz,K)
        P=[(-13,e+16),(13,e+16),(0,e+24.6)]; s.add('vua',A([[(p[0],p[1],z+bz/2-.1) for p in P]],float),np.broadcast_to(A([0,0,1.]),(1,3,3)),None,V)
    # Hiep Thien Dai: khoi truoc giua hai thap
    zt=z1+7.5
    for k,(w1,d1,y1) in enumerate(((40,16,0),(37,13.4,1),(34.6,11,2))): s.box('da',0,y1,zt+7,w1,1.05,d1,'#d8cdb8',sub=9)
    with s.at(0,2.2,zt):
        s.box('vua',0,0,0,18,31,13,V,sub=10); s.wall('vua',15,12,1.4,[dict(x=0,w=6.6,h=6.6,k='nhon',t=1.4,trim=(.9,.5,K),f=('at','#ffffff','vomx'))],V) if 0 else None
        with s.at(0,0,6.7): s.pic('vomx',0,0,.1,6.6,9.6); [s.pic('hoa',sg*6,1.4,.1,4.6,7) for sg in(-1,1)]; s.pic('nhan',0,14.6,.12,6.4,6.4); [s.pic('cs',sg*6,14.4,.1,3.4,7) for sg in(-1,1)]; s.pic('chu',0,22.6,.3,15.6,2); s.pic('hoa',0,25.2,.1,14,4.2)
        # hien hai tang: cot rong sen
        s.box('vua',0,11.2,9,18.6,1.3,6.4,K,sub=12,bot=True); s.rail([(-8.8,11.6),(8.8,11.6)],12.5,2.2,K,cell='lan',post=K,every=6,knob=False,pw=1)
        for x in(-7.8,-3.4,3.4,7.8):
            for y,h,c in((0,11.2,D),(12.5,9.2,'#2f7f6a')): s.lathe('son',[(1.1,0),(.72,1.2),(.72,h-1.4),(1.15,h-.3)],x,y,11.2,6,c); t=np.linspace(0,1,9); s.tube('son',np.stack([x+1*np.cos(t*4*pi),y+1.4+t*(h-3),11.2+1*np.sin(t*4*pi)],1),.24,'#f0c84a',3)
        s.roof(s.rect(22,9),s.rect(17,1),21.6,3.6,R_,z=8.6,lift=1.4,cong=1.3,sub=7,nv=2,hip=K,hipr=.5,nu0=2); s.box('vua',0,31,0,19,1,14,K,sub=14,bot=True); s.rail([(-9,6.4),(9,6.4)],32,2,K,cell='lan',post=K,every=6,knob=False,pw=.9)
        s.lathe('son',[(2,0),(1.4,.8),(1.6,2),(1.1,3.4),(.5,4),(.75,4.8),(0,5.8)],0,32,4.6,9,'#f0c84a')      # tuong Di Lac nho tren noc
    # hai thap
    for sg in(-1,1):
        with s.at(sg*15.2,2.2,zt+1):
            w=12.6
            def tang(w,y,h,**k): s.box('vua',0,y,0,w,h,w,V,sub=9,top=False); [s.box('vua',sx*w/2,y,sz*w/2,1.2,h,1.2,K,sub=14,top=False) for sx in(-1,1) for sz in(-1,1)]
            def mai(w,y,h=2.6,o=5.): s.roof(s.rect(w+o,w+o),s.rect(w-1.6,w-1.6),y,h,R_,lift=1.3,cong=1.35,sub=7,nv=2,hip=K,hipr=.42,nu0=2); s.box('vua',0,y-1.2,0,w+1.8,1.2,w+1.8,K,sub=14,bot=True)
            tang(w,0,22); mai(w,22.4); tang(w-1.2,24.4,25); mai(w-1.2,49.6,2.4); tang(w-2.6,51.6,6); mai(w-2.6,58,2.2,4.2); tang(w-5,59.8,5.4); mai(w-5,65.4,4.,3.6); s.lathe('son',[(1.7,0),(1.2,1),(1.5,2),(.7,3.2),(.3,5.4),(.14,8)],0,68.4,0,6,'#e8b83a')
            for a in range(4):
                with s.at(0,0,0,a*90):
                    if a==2 or (a==1 and sg<0) or (a==3 and sg>0): vis=False
                    else: vis=True
                    if vis: s.pic('hoa',0,2.4,w/2+.1,6.2,6); s.box('vua',0,11,w/2+1.2,9.4,.9,3,K,bot=True); s.rail([(-4.4,w/2+2.3),(4.4,w/2+2.3)],11.9,2.2,K,cell='lan',post=K,every=9,knob=False,pw=.8); s.pic('cs',0,12.2,w/2+.1,4.2,8)
                    s.pic('cs',-2.6,27.6,(w-1.2)/2+.1,3.4,16) if vis else None; s.pic('phu',2.6,27.6,(w-1.2)/2+.12,2.6,16) if vis else None; s.box('vua',0,46.4,(w-1.2)/2+.3,8.6,1,.8,K) if vis else None
                    s.pic('vomx',0,52.4,(w-2.6)/2+.1,3.4,4.6); s.box('son',0,51.9,(w-2.6)/2+1,w-1.4,1.4,.4,D,sub=99); s.pic('vomx',0,60.4,(w-5)/2+.1,3,4)
    # Nghinh Phong Dai (giua) va Bat Quai Dai (cuoi)
    with s.at(0,27.4,zc-4): s.box('vua',0,-4,0,12,7,12,V,sub=11); s.box('vua',0,3,0,13.4,.9,13.4,K,bot=True); s.rail([(-6,6),(6,6),(6,-6),(-6,-6)],3.9,1.8,K,closed=True,cell='lan',post=K,every=6,knob=False,pw=.8); s.lathe('vua',[(4.2,0),(4.2,6),(5.2,6.6),(5.2,7.4),(4.4,7.6),(4.6,9),(3.6,11.8),(1.6,13.4),(0,13.8)],0,3.9,0,14,cols=['#efc464','#f7e3a8','#f7e3a8','#f7e3a8']+['#7fb5a8']*4); s.lathe('son',[(.9,0),(1.3,1),(.5,2.4),(.8,3.2),(0,5)],0,17.5,0,7,'#e8b83a'); [s.pic('cs',4.25*math.sin(a),4.6,4.25*math.cos(a),2,4.6,r=math.degrees(a)) for a in np.arange(8)*pi/4]
    with s.at(0,2.2,zc-L/2-1.5):
        o=s.ngon(12.6,8); s.loft('vua',o,[(0,0),(0,29)],V,sub=11); [s.pic('vomx',11.75*math.sin(a),1.4,11.75*math.cos(a),5.6,8.6,r=math.degrees(a)) for a in np.arange(8)*pi/4]
        for y,r1,r2 in((13,17,12.2),(29,16,9)): s.roof(s.ngon(r1,8),s.ngon(r2,8),y,3.6,R_,lift=1.2,cong=1.3,sub=7,nv=2,hip=K,hipr=.45,nu0=1)
        s.loft('vua',s.ngon(8,8),[(0,32),(0,38.4),(.9,39),(.9,40)],V,sub=11,cap=True,capc=K); [s.pic('cs',7.45*math.sin(a),33,7.45*math.cos(a),3,4.8,r=math.degrees(a)) for a in np.arange(8)*pi/4]; s.lathe('vua',[(7,0),(7.2,1.4),(5.8,4.6),(3,6.8),(1.2,7.6),(1.4,9),(0,10.4)],0,40,0,12,'#e4b450'); s.lathe('son',[(.8,0),(1.2,1),(.4,2.2),(.12,5)],0,50.2,0,7,'#e8b83a')
    with s.env():
        [s.pot(sg*28,33,1.5,0,seed=5) for sg in(-1,1)]; canh(s,[(-66,24,1.15),(66,24,1.15),(-67,-12,1.15),(67,-12,1.15),(-64,-46,1.15),(64,-46,1.15)],29,13,n=10); [s.lamp(sg*40,36,18) for sg in(-1,1)]; [s.crown(sg*38,2.2,z,3.2,'#4f8038','lanho',9,seed=int(z)+90+sg,sq=.95,core=.8) for sg in(-1,1) for z in(-28,)]
        for x,z,c in((-9,45,'#ffffff'),(-3,48,'#ffffff'),(6,44,'#ffffff'),(12,49,'#e8c84a')): s.lathe('tron',[(1.1,0),(.9,2.4),(.5,3.6),(0,3.8)],x,.1,z,7,c); s.blob('tron',x,4.5,z,.7,'#d8a880',1,1,1,0)
def quang_ngai_l1(s):
    """Nha tho go Kon Tum: go sam vien vang, dau hoi co cua hoa hong, thap vuong chop nhon co thanh gia, mai ngoi vay doc, hien go hai ben va gian ngang"""
    G_='#3f332c'; G2='#2d2521'; V='#d9ab4e'; R_='#7d5040'; K='#efe2c0'
    def matgo(d,W,H):
        n=5; d.rectangle((0,0,W,H),fill=G_); [d.line((W*i/n,0,W*i/n,H),fill=V,width=9) for i in range(n+1)]; [d.line((0,H*t,W,H*t),fill=V,width=9) for t in(.03,.5,.97)]
    def vong(d,W,H):
        d.rectangle((0,0,W,H),fill=G_); d.ellipse((0,0,W,H),fill=V); d.ellipse((W*.07,H*.07,W*.93,H*.93),fill='#6f8a90'); [d.line((W*.5,H*.5,W*(.5+.43*math.cos(a)),H*(.5+.43*math.sin(a))),fill=G2,width=15) for a in np.arange(12)*pi/6]; d.ellipse((W*.36,H*.36,W*.64,H*.64),fill=V); d.ellipse((W*.41,H*.41,W*.59,H*.59),fill='#b8483a')
    def cs(d,W,H):
        d.rectangle((0,0,W,H),fill=K); d.rectangle((W*.12,H*.3,W*.88,H),fill=G2); d.pieslice((W*.12,H*.05,W*.88,H*.55),180,360,fill=G2); [d.rectangle((W*(.18+i*.34),H*.34,W*(.48+i*.34),H*.95),fill='#8aa5a8') for i in(0,1)]; d.line((W*.12,H*.62,W*.88,H*.62),fill=G2,width=12)
    s.cell('go1',8,10,matgo,8); s.cell('vong',7,7,vong,12); s.cell('cs',5,8,cs,9); s.cell('cua',7,10,cua_ban(4,'#a8683c','#7a4424','#c98a54'),8); s.cell('chop',10,3,lambda d,W,H:[d.rectangle((0,0,W,H),fill=K)]+[d.rectangle((W*(i+.25)/8,H*.12,W*(i+.75)/8,H*.88),fill=G2) for i in range(8)],8)
    g=s.ground('co','#79a848'); g.paint(('r',-34,-62,34,62),'dat','#d9b48e',rough=.4); g.paint(('r',-78,40,78,54),'gach','#cf9f7c',11,edge='#e0d6c2'); g.paint(('path',[(-60,42),(-60,-10),(-40,-40)],5),'dat','#d9b48e',rough=.3)
    zf=26.; L=74.; zc=zf-L/2; w=20.; ye=3.2
    [s.box('da',0,i*.64,zc+3-i*.7,54-i*2.4,.66,L+14-i*2.4,'#cfc6b4',sub=9) for i in range(5)]
    with s.at(0,ye,0):
        h=15.; s.box('go',0,0,zc,w,h,L,K,sub=10,top=False)
        n=9; b=L/n
        for i in range(n+1):
            for sg in(-1,1): s.box('go',sg*(w/2+.1),0,zf-i*b,.9,h,1,G2,sub=14,top=False)
        for i in range(n):
            for sg in(-1,1): s.pic('chop',sg*(w/2+.12),h-3.8,zf-(i+.5)*b,b*.86,3,r=90*sg)
        s.box('go',0,h-.6,zc,w+1.2,1,L+.6,G2,sub=14); maihoi(s,w+5,L+5,h,12.6,R_,m='ngoi',bo=G2,cong=1.02,n=5,bor=.55,day=.8,nz=3); s.box('ngoi',0,h+12.4,zc,1.4,.8,L+5,hx(R_)*.8)
        with s.at(0,0,zc): maihoi(s,2,2,0,2,R_) if 0 else None
        # hoi sau
        s.silh('go',[(-w/2-1,0),(w/2+1,0),(w/2+1,h),(0,h+11.8),(-w/2-1,h)],K,.8) if 0 else None
        with s.at(0,0,zf-L-.1,180): s.silh('go',[(-w/2,0),(w/2,0),(w/2,h),(0,h+11.6),(-w/2,h)],G_,.6); [s.pic('cs',u,3,.4,4.4,8) for u in(-6,0,6)]
        # hai hien ben: mai thap, cot, vom go
        for sg in(-1,1):
            x0=w/2; x1=w/2+9.6; y0=10.6; y1=7.2
            q=[(sg*(x1+1.4),y1-.4,zf-3),(sg*(x1+1.4),y1-.4,zf-L),(sg*x0,y0+.4,zf-L),(sg*x0,y0+.4,zf-3)]; q=q if sg>0 else [q[1],q[0],q[3],q[2]]; s.quad('ngoi',*q,R_,7); p=[(a[0],a[1]-.6,a[2]) for a in q]; s.quad('go',p[1],p[0],p[3],p[2],'#6b4a36',12)
            for i in range(1,n+1):
                z=zf-(i)*b+2.6; s.lathe('go',[(.75,0),(.75,1.2),(.45,1.5),(.42,5.4),(.9,6.4),(.9,6.8)],sg*x1,0,z,7,G2)
                if i<n:
                    with s.at(sg*x1,0,z-b/2,90*sg): s.wall('go',b-1.4,6.9,.5,[dict(x=0,w=b-2.6,h=2.2,k='vom',t=.5,trim=(.35,.25,V))],G_,back=False,dau=False); s.box('go',0,6.6,-.2,b,.8,1,G2)
                with s.at(sg*(w/2),0,z-b/2+ (0 if i<n else 2),90*sg): s.pic('cs',0,.6,.14,4.2,7.6) if i<n else None
            # gian ngang (mai hoi nho ra)
            for i in(5,):
                z=zf-L*.62
                with s.at(sg*(x1-1),0,z,90*sg):
                    with s.at(0,0,-1.4): maihoi(s,20,14,8.2,8.4,R_,m='ngoi',bo=G2,cong=1.02,n=4,bor=.5,day=.7,nz=2)
                    s.silh('go',[(-8.8,7.6),(8.8,7.6),(0,15.6)],G_,.8) if 0 else None
                    with s.at(0,0,4.6): s.silh('go',[(-9,7.8),(9,7.8),(0,15.4)],G_,.5); s.silh('go',[(-6.4,8.4),(6.4,8.4),(0,13.8)],V,.62); s.silh('go',[(-5.6,8.8),(5.6,8.8),(0,13.2)],G2,.7); [s.lathe('go',[(.8,0),(.8,1.2),(.5,1.5),(.46,6),(1,7.4),(1,7.9)],u,0,.2,7,G2) for u in(-8,-2.8,2.8,8)]; [s.wall('go',4.6,7.8,.5,[dict(x=0,w=3.8,h=4,k='vom',t=.5,trim=(.3,.25,V))],G_,back=False,dau=False) if 0 else None]
        # mat tien
        with s.at(0,0,zf+.4):
            W=w+3; s.silh('go',[(-W/2,0),(W/2,0),(W/2,h-1),(0,h+13.4),(-W/2,h-1)],G_,1.) 
            for x0,x1,y0,y1,c in(): pass
            for k in range(3):
                x=(k-1)*7.2; hh=6.6 if k==1 else 5.4
                with s.at(x,0,.75): s.wall('go',7.2,11.6,.7,[dict(x=0,w=4.8,h=hh,k='vom',t=.7,f=('at','#ffffff','cua'))],'#5a463a',back=False); t_=np.linspace(0,pi,9); s.tube('son',[(-2.6,0,.2)]+[(-2.6*math.cos(q),hh+2.6*math.sin(q),.2) for q in t_]+[(2.6,0,.2)],.3,V,4); s.box('son',-3.6,0,0,.5,11.6,.6,V,sub=99)
            s.box('go',0,11.6,.8,W,.7,1.2,V); s.pic('vong',0,13.4,.58,7.2,7.2); [s.pic('go1',sg*6.6,12.4,.56,5,5.2) for sg in(-1,1)]; [s.pic('cs',sg*1.5,21.4,.58,2,3.4) for sg in(-1,1)]
            for sg in(-1,1): s.bar('go',(sg*(W/2+.6),h-2,.6),(0,h+13.6,.6),1.1,V) ; s.box('go',sg*(W/2-.4),0,.6,1.4,h-1,1.2,G2); [s.bar('go',(sg*u,12.2,.62),(sg*u,h+13-(u/(W/2))*14,.62),.35,V) for u in(4.2,9.2)]
            # hai canh thap mat tien
            for sg in(-1,1):
                with s.at(sg*(W/2+4.2),0,-.8): s.silh('go',[(-4.4,0),(4.4,0),(4.4,7.6),(-4.4,11.4)] if sg>0 else [(-4.4,0),(4.4,0),(4.4,11.4),(-4.4,7.6)],G_,.8); s.pic('cs',0,.4,.5,4.4,7.4); s.bar('go',(-4.4 if sg>0 else 4.4,11.5,.3),(5 if sg>0 else -5,7.5,.3),.7,V)
        # thap
        with s.at(0,0,zf-4.6):
            s.box('go',0,20,0,9.6,14.6,9.6,G_,sub=12,top=False); y=34.6
            for a in range(4):
                with s.at(0,0,0,a*90): s.pic('go1',0,24.6,4.86,8,9.4); s.box('go',4.6,20,4.6,1.2,15,1.2,G2); s.rail([(-5.4,5.6),(5.4,5.6)],y+.8,1.8,V,cell='songsat',post=V,every=5.4,knob=True,pw=.6); s.lathe('go',[(.6,0),(.4,.8),(.5,1.6),(0,4)],5.6,y+2.8,5.6,5,V)
            s.box('go',0,y,0,12.4,.8,12.4,V,bot=True); s.box('go',0,y+.8,0,6.8,9.6,6.8,G_,sub=12,top=False)
            for a in range(4):
                with s.at(0,y+.8,0,a*90): [s.pic('cs',u,1.6,3.46,2.3,6.4) for u in(-1.5,1.5)]; s.silh('go',[(-3.8,9),(3.8,9),(0,13)],V,.5) if 0 else None; s.box('go',3.3,0,3.3,.9,9.6,.9,V,top=False); 
                with s.at(3.7*math.sin(a*pi/2),y+10.2,3.7*math.cos(a*pi/2),a*90): s.silh('go',[(-3.2,0),(3.2,0),(0,5.4)],G2,.6); s.silh('go',[(-2.1,.5),(2.1,.5),(0,3.9)],V,.75)
            s.box('go',0,y+10.2,0,8.4,.7,8.4,V,bot=True)
            H0,H1=y+10.8,y+35; c4=[(-1,-1),(1,-1),(1,1),(-1,1)]
            for k in range(8):
                t0,t1=k/8,(k+1)/8; r0,r1=3.4*(1-t0)+.12,3.4*(1-t1)+.12; s.loft('go',s.rect(2*r0,2*r0),[(.0,0),(r1-r0,(H1-H0)/8)],R_ if k%2 else '#5f3c31',0,H0+(H1-H0)*t0,0,sub=20)
            [s.bar('go',(a*3.5,H0,b*3.5),(a*.15,H1,b*.15),.42,V) for a,b in c4]; s.box('son',0,H1,0,.45,6,.45,'#e8d8a8'); s.box('son',0,H1+3.6,0,3,.45,.45,'#e8d8a8')
    with s.env():
        s.stairs('da',0,0,ye,42,31,30,5,'#cfc6b4') if 0 else [s.box('da',0,i*.64,zf+9-i*1.3,40-i*2,.66,10,'#cfc6b4',sub=9) for i in range(5)]
        canh(s,[(-58,14,1.35),(60,16,1.35),(-62,-34,1.2),(62,-30,1.2),(-38,-54,.8),(40,-54,.8)],31,14,cols=('#4a7a35','#5f8f3d','#6a9c42')); [s.pot(sg*24,38,1.3,0,seed=sg+3) for sg in(-1,1)]; s.lamp(44,34,26,two=True)
        # tuong Duc Me nho trong vuon (don gian, trang) + nha rong thu nho phia sau
        with s.at(-44,0,34): s.lathe('da',[(3,0),(3,1),(2.2,1.2),(2.2,3.4),(2.6,3.8),(0,3.8)],0,0,0,8,'#c9c0ae')
        for x,z,c in((-14,48,'#2f5f9a'),(-8,46,'#e8e4da'),(18,50,'#c0392b')): s.lathe('tron',[(1.1,0),(.9,2.4),(.5,3.6),(0,3.8)],x,.1,z,7,c); s.blob('tron',x,4.5,z,.7,'#d8a880',1,1,1,0)
