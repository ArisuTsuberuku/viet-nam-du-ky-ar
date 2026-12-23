from kit import *
from khoi_2 import tuongbao
from khoi_3 import mainho
def ca_mau_l1(s):
    """Nha Cong tu Bac Lieu: biet thu Phap hai tang vua vang kem, cua chop xanh lam, gio da xep o goc, phao chi trang, lan can mai, cong sat"""
    s.use=(); V='#f1dfa9'; T='#f6efdc'
    s.cell('chop',5,9,cua_chop('#3b8fc4','#25628c','#6bb4de',2),10); s.cell('chopmo',5,9,cua_kinh('#3b8fc4','#23333c',2,3,'#3f5866'),10); s.cell('bien1',10,2.4,bien('NHÀ CÔNG TỬ BẠC LIÊU','#7a2a22','#f6dfa0'),14)
    g=s.ground('co','#6f9d48'); g.paint(('r',-58,-44,58,40),'gach','#cf9575',12,edge='#a49a88'); g.paint(('r',-78,46,78,62),'nhua','#74777c'); g.paint(('r',-78,41,78,46),'lat','#c9bda9',9); g.lines([((x,54),(x+7,54)) for x in range(-76,76,14)],.8,'#ece8dc')
    W_,D_,Z=92.,34.,-10.; h1,h2=17.,16.
    s.box('da',0,0,Z,W_+3,3.4,D_+3,'#b5a88f',sub=11); s.loft('vua',s.rect(W_+3,D_+3),[(0,0),(.6,.3),(.6,.9),(-1.5,1.1)],T,0,3.4,Z,sub=14)
    def mat(w,xs,big=False):
        """mot mat hai tang; xs vi tri cua"""
        for t,(y,h) in enumerate(((4.3,h1),(4.3+h1,h2))):
            ops=[]
            for i,x in enumerate(xs):
                door=t==0 and big and i==len(xs)//2; ops.append(dict(x=x,w=5.6 if not door else 7.4,h=10.2 if not door else 12.6,y=2.4 if not door else 0,k='vuong',f=('at','#ffffff','chop' if (i+t)%4!=1 else 'chopmo'),t=1.2,trim=(.9,.6,T)))
            with s.at(0,y,0): s.wall('vua',w,h,1.8,ops,V,sub=9,back=False)
            for o in ops: s.box('vua',o['x'],y+o['y']+o['h']+1.3,.5,o['w']+3,1.,1.8,T,sub=20); s.box('vua',o['x'],y+o['y']-.8,.4,o['w']+2.4,.8,1.4,T,sub=20) if o['y'] else None
            if t: [s.box('vua',o['x'],y+o['y']+o['h']+2.3,.3,3.2,1.2,1,T,sub=20) for o in ops]
        for sg in(-1,1):   # goc xep da
            for j in range(11): s.box('vua',sg*(w/2-(1.8 if j%2 else 1.4)),4.5+j*3.,.35,3.6 if j%2 else 2.8,2.5,1.,'#e6d49c',sub=20)
    with s.at(0,0,Z+D_/2): mat(W_,[-39,-28.6,-18.2,0,18.2,28.6,39],True)
    with s.at(0,0,Z-D_/2,180): mat(W_,[-36,-20,0,20,36])
    for sg in(-1,1):
        with s.at(sg*W_/2,0,Z,90*sg): mat(D_,[-10,0,10])
    R=s.rect(W_,D_)
    s.loft('vua',R,[(0,0),(.9,.3),(.9,1.),(0,1.3)],T,0,4.3+h1-.6,Z,sub=14); y=4.3+h1+h2
    s.loft('vua',R,[(0,-1.4),(.8,-1.0),(.8,-.2),(2.0,.8),(2.0,2),(.2,2.2)],T,0,y,Z,sub=14,cap=True,capm='lat',capc='#c9bfa8')
    # khoi giua nho ra co ban cong
    with s.at(0,0,Z+D_/2+4.6):
        for x in(-6.8,6.8): s.box('vua',x,3.4,0,2.6,1.4,2.6,T); s.col('vua',x,4.6,0,1.0,h1-1.6,T,10,cap=T)
        s.box('vua',0,4.3+h1-1.2,-2,18,2.2,8.6,V,sub=9); s.loft('vua',s.rect(18,8.6),[(0,0),(.7,.3),(.7,1)],T,0,4.3+h1+1.,-2,cap=True); s.rail([(-8.6,-2),(-8.6,2),(8.6,2),(8.6,-2)],4.3+h1+2,4.4,T,post=T,pw=1.5,knob=False); s.stairs('da',0,0,4.3,9.5,1.6,12,4,'#cdbfa4',cheek=1.8,cc=T,cm='vua'); s.pic('bien1',0,h1+3.3,2.5,11,1.9)
    # lan can mai + trang tri dinh giua
    Y=y+2; q=W_/2-.6; z0,z1=Z-D_/2+.6,Z+D_/2-.6
    for a,b in(((-q,z1),(-10,z1)),((10,z1),(q,z1)),((q,z1),(q,z0)),((q,z0),(-q,z0)),((-q,z0),(-q,z1))): s.rail([a,b],Y,5,T,post=V,every=13,pw=2.2,capw=1.8)
    with s.at(0,Y,z1): s.silh('vua',[(-10,0),(10,0),(10,5.6),(7.4,6),(6.2,8.6),(3,9.4),(0,11.8),(-3,9.4),(-6.2,8.6),(-7.4,6),(-10,5.6)],V,1.8); s.silh('vua',[(-5.4,1.4),(5.4,1.4),(5.4,5.4),(3.4,7),(0,8.4),(-3.4,7),(-5.4,5.4)],T,2.5); s.lathe_x('vua',0,4.4,1.4,1.7,.5,'#d9b45a',12)
    with s.env():
        for x in(-44,-24,24,44): 
            X=x; s.box('vua',X,0,39,4.4,13,4.4,V,sub=8); s.loft('vua',s.rect(4.4,4.4),[(0,0),(1,.5),(1,1.4),(0,2)],T,X,13,39,cap=True); s.lathe('vua',[(1.2,0),(1.3,.4),(.6,.9),(1.7,2.4),(1.2,3.6),(0,4.6)],X,15,39,8,T)
        for a,b in((-41.6,-26.4),(26.4,41.6),(-78,-46.4),(46.4,78)): s.box('vua',(a+b)/2,0,39,b-a,3.4,2,V,sub=9); s.rail([(a,39),(b,39)],3.4,7.6,'#24505c',cell='songsat',cap=False)
        for sg in(-1,1):
            with s.at(sg*21.6,0,39,-sg*62): s.pic('songsat',-sg*6,.3,0,12,12.5,'#1f5f58',m='atm',both=True)
        for i,(x,z) in enumerate(((-66,30),(-52,30),(52,30),(66,30))): s.palm(x,z,22,9,seed=i+2,lean=1.4,sag=.6)
        s.palm(-66,-30,38,13,seed=9); s.tree(66,-34,34,15,'#588a3a',seed=4,k=4); s.tree(-58,-52,26,11,'#679a44',seed=5,k=2)
        for i,x in enumerate((-36,-16,16,36)): s.pot(x,14,1.1,0,seed=i,plant='hoa',pc=('#e0506a','#e8b43a')[i%2]); 
        s.hedge(-58,20,-58,-30,3,3); s.hedge(58,20,58,-30,3,3)
def quanam(s,x,y,z,k=1.,col='#f4f1ea'):
    """tuong Quan Am dung tren toa sen (dang nho): ao choang hai lop xep nep, mu, hao quang"""
    with s.at(x,y,z,0,k):
        for j,(r,h,n) in enumerate(((3.4,.0,12),(2.8,1.1,10))):
            for i in range(n):
                a=360*i/n+j*15
                with s.at(0,h,0,a): s.grid('vua',A([[(-.9,0,r*.55),(0,-.1,r*.62),(.9,0,r*.55)],[(-1.0,.9,r*.95),(0,.8,r*1.05),(1.0,.9,r*.95)],[(0,1.9,r*1.02),(0,2.0,r*1.08),(0,1.9,r*1.02)]]),col,None,smooth=True,flip=False)
        s.lathe('vua',[(2.6,0),(2.9,1.2),(2.7,2.2),(0,2.2)],0,0,0,12,col)
        n=20; th=np.linspace(0,2*pi,n+1); pr=[(2.1,2.2),(1.9,3.4),(1.62,5.6),(1.5,7.6),(1.66,9.4),(1.72,10.6),(1.35,11.8),(.62,12.4),(.5,12.9)]
        R=A([p[0] for p in pr])[:,None]*(1+.07*np.sin(th*9+.6)*np.linspace(1,.0,9)[:,None]); X=np.stack([np.sin(th)*R,np.broadcast_to(A([p[1] for p in pr])[:,None],R.shape),np.cos(th)*R*.78],2); s.grid('vua',X,col,None,smooth=True,flip=ccwv(X))
        s.blob('vua',0,14.0,.05,.92,col,1,1.18,2,.0); s.lathe('vua',[(.9,0),(.95,.6),(.6,1.5),(.25,2.0),(0,2.1)],0,14.5,-.1,10,col)
        v=np.linspace(0,1,6); vb=np.stack([np.stack([sg*(.95+.75*np.sin(v*pi*.8)),15.2-11.8*v,-.35-.2*np.sin(v*pi)+0*v],1) for sg in(-1,1)],0); s.grid('vua',vb,col,None,smooth=True); s.grid('vua',vb,col,None,smooth=True,flip=True)   # khan choang sau
        s.tube('vua',[(-1.55,10.6,.2),(-1.9,8.8,.9),(-.5,9.0,1.6),(.2,10.2,1.6)],[.5,.52,.36,.24],col,6); s.tube('vua',[(1.55,10.6,.2),(1.9,8.6,.8),(1.0,7.6,1.6),(.3,7.6,1.9)],[.5,.52,.36,.24],col,6); s.tube('vua',[(-1.9,8.6,.8),(-2.0,6.2,.8),(-1.8,4.4,.7)],[.5,.42,.1],col,6); s.tube('vua',[(1.9,8.4,.8),(2.0,6.0,.8),(1.8,4.2,.7)],[.5,.42,.1],col,6)
        s.lathe('vua',[(.1,0),(.32,.2),(.36,.8),(.14,1.2),(.2,1.5)],.3,7.5,2.0,6,col)
def ccwv(X): 
    a,b=X.shape[0]//2,0; n=np.cross(X[a+1,b]-X[a,b],X[a,b+1]-X[a,b]); return n[2]<0
def cao_bang_l1(s):
    """Chua Phat Tich Truc Lam Ban Gioc: tam quan hai tang mai tren san lon, tuong Quan Am trang, chua chinh phia sau, nui da voi xanh bao quanh"""
    s.use=(); s.cell('cua',10,8,cua_ban(4,'#7a4026','#5a2c1a','#9a5a36'),9); s.cell('bien1',10,2.4,bien('PHẬT TÍCH TRÚC LÂM','#8a1f1a','#f3cf6a'),14)
    M='#c0603a'; T='#e4dccb'; D='#c9c1b2'
    g=s.ground('co','#6a9a45'); g.paint(('r',-13,40,13,62),'lat','#d3c8b6',11); g.paint(('r',-60,56,60,62),'dat','#c7a97c',rough=.6)
    y0=11.; s.loft('da',s.rect(112,62),[(1.4,0),(0,y0-1.4),(.8,y0-1.2),(.8,y0)],'#b8b0a2',0,0,3,sub=9,cap=True,capm='gach',capc='#cf9678')
    s.stairs('da',0,0,y0,47,34.4,19,9,'#d6cdbd',cheek=2.6,cc=T,cm='vua',ch=3)
    for a,b in(((-55,33),(-12.5,33)),((12.5,33),(55,33)),((55,33),(55,-27)),((-55,-27),(-55,33))): s.rail([a,b],y0,4.8,T,cell='hoachanh',post=T,every=14,pw=1.7,knob=False)
    # tam quan / gac hai tang mai
    zc=16
    s.box('da',0,y0,zc,34,1.6,22,D,sub=9,topm='lat',topc='#c9a88c')
    for x in(-14,-5.4,5.4,14):
        for z in(-8.4,0,8.4): (x in(-14,14) or z) and s.col('go',x,y0+1.6,zc+z,.9,10.6,'#8a4a2c',8,D)
    s.box('go',0,y0+11,zc+8.4,30,1.2,1,'#9a5a36',sub=12); s.box('go',0,y0+11,zc-8.4,30,1.2,1,'#9a5a36',sub=12); [s.box('go',x,y0+11,zc,1,1.2,18,'#9a5a36',sub=12) for x in(-14,14)]
    for sg in(-1,1): s.box('vua',sg*10,y0+1.6,zc,.9,9.6,9,'#efe6d3',sub=9)
    s.pic('bien1',0,y0+9.4,zc+9.1,9,2.2)
    s.roof(s.rect(45,33),s.rect(21,10.6),y0+12,6.2,M,m='ngoi',lift=4.4,cong=1.4,sub=7,nv=4,z=zc,hip='#e0d6c4',hipr=.8,lipc='#e8cdb8')
    s.box('go',0,y0+17.4,zc,20,6.4,10,'#8a4a2c',sub=6); [s.box('go',x,y0+18.4,zc+5.1,2.6,4,.4,'#c98a4e',sub=9) for x in(-7.2,-3.6,0,3.6,7.2)]
    mainho(s,0,y0+23.2,zc,33,21,7.6,M,noc=17,r=1.,lift=3.8,mid='nguyet',m='ngoi',bo='#e0d6c4',nv=4,sub=6)
    # chua chinh phia sau, cao hon
    zc=-14; s.box('da',0,y0,zc-4,78,4.4,26,D,sub=11,topm='lat',topc='#c9a88c'); s.stairs('da',0,y0,y0+4.4,zc+14.5,zc+9,18,4,D)
    with s.at(0,y0+4.4,zc+4): s.wall('go',66,11,1,[dict(x=x,w=9.8,h=9.2,k='vuong',f=('at','#ffffff','cua'),t=1) for x in(-26.4,-13.2,0,13.2,26.4)],'#7a4026',sub=12,back=False)
    for sg in(-1,1): s.box('vua',sg*33.4,y0+4.4,zc-4,1.4,11,17,'#efe6d3',sub=9)
    s.box('vua',0,y0+4.4,zc-12.5,67,11,1,'#efe6d3',sub=12)
    for x in(-33,-19.8,-6.6,6.6,19.8,33): s.col('go',x,y0+4.4,zc+7.4,.9,11,'#8a4a2c',8,D)
    mainho(s,0,y0+15,zc-3,82,32,12,M,noc=60,r=1.1,lift=4,mid='nguyet',m='ngoi',bo='#e0d6c4',sub=8,nv=4)
    # Quan Am o san ben phai
    s.box('da',38,y0,16,11,3.4,11,D,sub=9); s.lathe('da',[(4.6,0),(4.6,1.4),(3.8,2)],38,y0+3.4,16,12,D); quanam(s,38,y0+5.2,16,1.18)
    s.lathe('kim',[(1.5,0),(1.3,.4),(2.2,1.3),(2.3,2.4),(1.7,3.2),(2,3.7),(1.5,3.7),(0,3.1)],0,y0,30,10,'#8a6a3c')
    s.box('vua',-38,y0,16,8,1.4,8,D); [s.col('vua',-38+a,y0+1.4,16+b,.7,8,T,6) for a in(-3,3) for b in(-3,3)]; mainho(s,-38,y0+9.4,16,13,13,5,M,noc=1.,mid=0,r=.6,lift=2.2,m='ngoi',bo='#e0d6c4',sub=6,nv=3); s.lathe('kim',[(1.9,0),(1.7,1.4),(1.2,2.8),(0,3.4)],-38,y0+4.6,16,10,'#7d6a45')
    with s.env():
        r=s.r   # nui da voi: chop tron phu cay xanh
        for i,(x,z,R,h) in enumerate(((-58,-42,22,50),(-30,-50,20,62),(4,-54,19,46),(36,-48,21,66),(62,-40,20,48),(-70,-10,13,26),(71,-6,12,24))):
            s.karst(x,z,R,h,seed=i,tufts=3)
        for i in range(12): a=s.r.uniform(0,1); x=-74+148*a; s.bush(x,-30-6*math.sin(i*2.),3.6,'#5a8a3a',seed=i,y=6+4*math.sin(i)) if abs(x)>44 else None
        for sg in(-1,1): s.tree(sg*66,30,28,12,'#649a40',seed=3+sg,k=3); s.pine(sg*30,48,17,6,'#4d7a45',seed=7+sg,tiers=4); s.pot(sg*15.5,30,1.1,y0,seed=sg+3)
        for i,c in enumerate(('#d9a52a','#c8323a','#3d6ea5','#e8e4da','#d9a52a','#c8323a')): x=(-1 if i<3 else 1)*(20+(i%3)*12); s.flag(x,0,50,15,5.4,col=c,star=False,ph=i)
def dong_thap_l2(s):
    """Nha co Huynh Thuy Le: mat tien trang loang mau thoi gian, ba vom lon hai hoc nho, hoa van dap noi, dai lan can, mai ngoi am duong hai dau cong kieu Hoa"""
    s.use=(); V='#ebe5d6'; T='#f7f2e6'; M='#8a4c3a'
    s.cell('cua',6,10,cua_ban(2,'#4a2f22','#33201a','#6d4833',True),9); s.cell('chop',5,9,cua_chop('#58705f','#3c5044','#7d9682',2),9)
    def dap(d,W,H):
        d.rectangle((0,0,W,H),fill='#d9d1bf'); d.rectangle((W*.02,H*.1,W*.98,H*.9),outline='#9c927d',width=int(H*.06)); r=np.random.default_rng(3); n=9
        for i in range(n):
            x=(i+.5)*W/n
            for k in range(6): a=k*pi/3+i; X,Y=x+H*.2*math.cos(a),H*.5+H*.2*math.sin(a); q=H*.11; d.ellipse((X-q,Y-q,X+q,Y+q),fill=('#b7a98b','#a08d6c','#c4b79b')[i%3])
            q=H*.12; d.ellipse((x-q,H*.5-q,x+q,H*.5+q),fill='#8f5a48' if i%2 else '#5d7f8a')
    s.cell('dap',30,3.4,dap,10)
    def ong(d,W,H):
        d.rectangle((0,0,W,H),fill='#e3dccb')
        for i in range(3):
            x0=(i+.06)/3;x1=(i+.94)/3; d.rectangle((x0*W,H*.1,x1*W,H*.9),fill=('#c9b48a','#93aab0','#c9b48a')[i],outline='#8f846e',width=int(H*.05)); cx=(x0+x1)/2*W; q=H*.22; d.ellipse((cx-q*2,H*.5-q,cx+q*2,H*.5+q),fill='#8a5a45')
    s.cell('o',14,3.6,ong,10)
    g=s.ground('gach','#c9a184'); g.paint(('r',-78,-62,-46,62),'co','#6f9d48'); g.paint(('r',46,-62,78,62),'co','#6f9d48'); g.paint(('r',-46,20,46,54),'lat','#cbbca2',14); g.paint(('r',-78,54,78,62),'lat','#b9b1a3',9)
    Z=10.; w=74.; y0=4.
    s.box('da',0,0,Z-20,w+4,y0-.8,46,'#b3a891',sub=11); s.loft('vua',s.rect(w+4,46),[(0,0),(.6,.2),(.6,.8)],T,0,y0-.8,Z-20,cap=True,capm='lat',capc='#c79a80',sub=14); s.stairs('da',0,0,y0,Z+8.6,Z+3,22,4,'#cbbfa6',cheek=1.6,cc=T,cm='vua')
    H=21.
    with s.at(0,y0,Z):
        ops=[dict(x=-25,w=14,h=8.6,t=4.5,trim=(1.3,1.,T)),dict(x=0,w=15,h=8.8,t=4.5,trim=(1.3,1.,T)),dict(x=25,w=14,h=8.6,t=4.5,trim=(1.3,1.,T)),dict(x=-12.5,w=5,h=7.6,y=3,t=1.4,trim=(.7,.6,T),f=('vuacu','#b7b9ae')),dict(x=12.5,w=5,h=7.6,y=3,t=1.4,trim=(.7,.6,T),f=('vuacu','#b7b9ae'))]
        s.wall('vuacu',w,H,4.5,ops,V,sub=6,back=False)
        for x in(-36,-16.6,-8.6,8.6,16.6,36): s.box('vua',x,0,.6,2.2,H-1,1.6,T,sub=8); s.box('vua',x,0,.8,3,1.8,2.2,'#d9d1bf'); [s.box('vua',x,2.6+j*2.6,1.2,1.5,1.7,1.,'#d3c9b4',sub=30) for j in range(6)]; s.loft('vua',s.rect(2.2,1.6),[(0,0),(.6,.4),(.6,1.2)],T,x,H-3.4,.6,cap=True)
        for x in(-25,0,25): s.pic('dap',x,H-4.2,.12,15.6,3.0); 
        for x in(-25,0,25):
            with s.at(x,17.2,1.2): s.silh('vua',[(-1.8,-1.2),(1.8,-1.2),(2.2,.4),(.9,1.8),(0,2.2),(-.9,1.8),(-2.2,.4)],'#cfc3a8',.8)
        s.loft('vua',s.rect(w,4.5),[(0,0),(1.,.5),(1.,1.2),(2.,2.),(2.,2.8),(.6,3)],T,0,H,-2.25,cap=True)
        y=H+3; s.box('vuacu',0,y,-2.2,w-1,6.4,2.4,V,sub=9)
        for x in(-29.4,-14.7,14.7,29.4): s.pic('o',x,y+1.2,-.9,12.4,4)
        s.box('vuacu',0,y,-1.6,15,9.4,3,V,sub=9); s.pic('o',0,y+3,.05,12.4,4.6)
        for x in(-36,-22,-7.6,7.6,22,36): s.box('vua',x,y,-2,2.4,7.4,3.2,T,sub=9); s.lathe('vua',[(1.1,0),(1.2,.4),(.5,.9),(1.4,2.2),(1,3.2),(0,4.2)],x,y+7.4,-2,8,T)
        s.loft('vua',s.rect(w-1,2.4),[(0,0),(.9,.4),(.9,1.2)],T,0,y+6.4,-2.2,cap=True)
        with s.at(0,y+9.2,-1.6): s.silh('vua',[(-7.4,0),(7.4,0),(7,1.8),(4.4,2.4),(3.6,4.8),(1.4,5.6),(0,7.6),(-1.4,5.6),(-3.6,4.8),(-4.4,2.4),(-7,1.8)],T,2.); s.lathe_x('vua',0,3,1.2,1.7,.5,'#8f5a48'); s.lathe_x('vua',0,3,1.5,1.,.4,'#d9c08a')
        # tuong trong hien + cua
        with s.at(0,0,-9): s.wall('vuacu',w-4,H,1.4,[dict(x=0,w=8,h=14,k='vuong',f=('at','#ffffff','cua'),t=1.2,trim=(.8,.5,T)),dict(x=-25,w=8,h=13,k='vuong',f=('at','#ffffff','cua'),t=1.2,trim=(.8,.5,T)),dict(x=25,w=8,h=13,k='vuong',f=('at','#ffffff','cua'),t=1.2,trim=(.8,.5,T))],'#d9d3c2',sub=11,back=False)
        for sg in(-1,1):
            with s.at(sg*w/2,0,-20.5,90*sg): s.wall('vuacu',37,H+1,1.6,[dict(x=x,w=5.4,h=9.4,y=2,k='vuong',f=('at','#ffffff','chop'),t=1.1,trim=(.7,.5,T)) for x in(-11,1)],V,sub=9,back=False)
        with s.at(0,0,-39,180): s.wall('vuacu',w,H+1,1.6,[dict(x=x,w=5.4,h=9.4,y=2,k='vuong',f=('at','#ffffff','chop'),t=1.1) for x in(-26,-9,9,26)],V,sub=11,back=False)
    # mai hai doc, bo noc vong dai kieu Hoa
    zc=Z-22.5; yb=y0+H+1.; hw=w/2+1; n=16; xs=np.linspace(-hw,hw,n+1); up=4.6*np.abs(xs/hw)**3
    for sg in(-1,1):
        v=np.linspace(0,1,6); X=np.stack([np.stack([np.full(6,x),yb+15*(v**1.25)+u*(.25+.75*v),zc+sg*18.6*(1-v)],1) for x,u in zip(xs,up)],0); U=np.stack([np.broadcast_to(xs[:,None],(n+1,6)),np.broadcast_to(-v*24,(n+1,6))],2); s.grid('ngoiong',X,M,U,smooth=True,flip=ccw(X) is False)
        for i in(0,-1): s.tube('vua',X[i]+A([0,.5,0]),.9,T,5)
    for sgx in(-1,1):   # dau hoi
        x=sgx*(hw-.6); t=np.linspace(-1,1,9); top=yb+15*(1-np.abs(t))**1.25+4.4*(1-np.abs(t))*.9; G=np.stack([np.stack([np.full(9,x),np.full(9,yb-1.),zc+t*18.4],1),np.stack([np.full(9,x),top,zc+t*18.4],1)],1); s.grid('vuacu',G,V,G[...,[2,1]]*A([1,-1]),flip=sgx>0)
    P=np.stack([xs,yb+15.4+up*1.15,xs*0+zc],1); s.tube('vua',P,1.35,T,6,k=1.2)
    for sg in(-1,1):
        with s.at(sg*hw,yb+15.4+5.2,zc,0,(sg*1.2,1.2,1.2)): s.silh('vua',[(-3.4,-.8),(1.0,-.4),(4.2,2.2),(5.4,5.2),(3.6,3.8),(1.2,2.6),(-1.2,2.4),(-3.2,1.2)],'#cfc6b2',1.4)
    with s.at(0,yb+17,zc): s.lathe_x('vua',0,2.4,0,1.9,1,'#b0573a'); 
    for sg in(-1,1):
        with s.at(sg*3.4,yb+16.4,zc,0,(sg,1,1)): s.dragon('vua','#cfc6b2',L=15)
    with s.env():
        for i,(x,z,k,p) in enumerate(((-30,30,1.7,'hoa'),(-20,36,1.5,'hoa'),(28,32,1.7,'tue'),(19,36,1.5,'hoa'),(-38,24,1.3,'bonsai'),(37,24,1.3,'bonsai'))): s.pot(x,z,k,0,col='#8c3f2c',plant=p,pc=('#5f9a42','#d9b23a','#5f9a42','#6aa045')[i%4],seed=i)
        s.palm(-60,-34,36,13,seed=3); s.palm(62,-30,40,13,seed=4); s.tree(-62,22,28,12,'#649a40',seed=5,k=3); s.tree(62,26,26,11,'#6fa345',seed=6,k=3); s.tree(56,-54,26,11,'#578a3a',seed=7,k=2)
        for sg in(-1,1): s.hedge(sg*47,-40,sg*47,44,2.6,3); s.bush(sg*60,48,4,'#e0506a' if sg>0 else '#6fa345',seed=8+sg)
        s.bush(-66,-4,5,'#649a40',seed=21); s.bush(66,2,4.6,'#649a40',seed=22)
def dong_thap_l3(s):
    """Lang cu Pho bang Nguyen Sinh Sac: mai vom ban tay up mau trang, chin dau rong vuon ra mep, mo da hoa cuong, san lat xen dai co, ho sen, tuong lua"""
    s.use=('coto',); W_='#f5f4f0'; g=s.ground('co','#6f9f49'); g.paint(('c',0,-6,56,.86),'lat','#d9d3c6',14,edge='#b3aa9a')
    for i in range(6): g.paint(('ring',0,-6,30+i*4.6,30.7+i*4.6),'co','#6f9f49',soft=.3)
    g.paint(('r',-8,34,8,62),'lat','#d9d3c6',11); Z=-14.
    for i,(r,h) in enumerate(((31,1.5),(28.6,3.),(26.2,4.5))): s.lathe('vua',[(r,0),(r,h),(r-3,h)],0,0,Z,32,('#e3dfd6','#ebe7de','#efece4')[i])
    s.lathe('lat',[(24,4.5),(0,4.5)],0,0,Z,24,'#e6e1d6')
    # mai: 9 mui xep nan quat, moi mui la vong cong, mep vuon ra
    n=9; A0,A1=-112,112; 
    for i in range(n):
        a0=math.radians(A0+(A1-A0)*i/n); a1=math.radians(A0+(A1-A0)*(i+1)/n); am=(a0+a1)/2; v=np.linspace(0,1,8); q=np.linspace(-1,1,5); X=np.zeros((5,8,3)); 
        for j,qq in enumerate(q):
            a=am+qq*(a1-a0)/2; R=3+27.5*v+ (1-qq*qq)*2.2*v**2; hh=27.5-1.0*v-(9.6-4.2*math.cos(a))*v**2.4+ (1-qq*qq)*2.0*np.sin(v*pi*.9+.1); X[j]=np.stack([np.sin(a)*R,hh,np.cos(a)*R+Z-6],1)
        s.grid('vua',X,W_,None,smooth=True,flip=not ccw(X)); X2=X*A([1,1,1])-A([0,1.2,0]); s.grid('vua',X2,'#dfddd6',None,smooth=True,flip=ccw(X2)); s.grid('vua',np.stack([X[:,-1],X2[:,-1]],1),W_,None,flip=True); s.grid('vua',np.stack([X[:,-1],X2[:,-1]],1),W_,None,flip=False)
    for i in range(n+1):
        a=math.radians(A0+(A1-A0)*i/n); v=np.linspace(0,1,7); R=3+27.5*v; P=np.stack([np.sin(a)*R,28.0-1.0*v-(9.6-4.2*math.cos(a))*v**2.4,np.cos(a)*R+Z-6],1); s.tube('vua',P,.62,W_,5)
        if 0<i<n+1 and i<=9:   # dau rong o dau gan
            e=P[-1]
            with s.at(e[0],e[1],e[2],math.degrees(a)-90): s.silh('vua',[(-1,-.9),(1.6,-1.0),(3.4,-.4),(4.8,-.6),(5.6,.4),(4.6,.8),(5.2,1.8),(4.0,2.0),(3.2,3.6),(2.4,2.4),(1.2,3.0),(.6,1.4),(-1,.9)],W_,1.4)
    s.lathe('vua',[(4,0),(3.6,1.2),(1.6,2),(0,2.2)],0,26.6,Z-6,12,W_)
    for a in(-104,-62,62,104): s.tube('vua',[(math.sin(math.radians(a))*19,4.5,math.cos(math.radians(a))*19+Z-6),(math.sin(math.radians(a))*21,14,math.cos(math.radians(a))*21+Z-6),(math.sin(math.radians(a))*24,23,math.cos(math.radians(a))*24+Z-6)],[1.6,1.2,1.0],W_,8)
    s.lathe('vua',[(20,4.5),(20,14)],0,0,Z-6,20,'#e9e6de') if 0 else s.box('vua',0,4.5,Z-18,26,17,2,'#ece9e1',sub=9)
    s.box('da',0,4.5,Z,8,2.2,14,'#8f9296',sub=6); s.box('bong',0,6.7,Z,6.4,1.2,12,'#5c6066',sub=9); s.box('bong',0,4.5,Z-9,6,9,1.4,'#6b6f75',sub=9); s.lathe('kim',[(1.3,0),(1.1,.4),(1.9,1.2),(1.9,2),(1.4,2.7),(1.6,3),(0,2.6)],0,4.5,Z+10,10,'#b8883e')
    for i,(x,z) in enumerate(((-7,Z+4),(7,Z+4),(-7,Z-4),(7,Z-4))): s.pot(x,z,.8,4.5,plant='hoa',pc=('#e8c23a','#e0506a')[i%2],seed=i,col='#e6e1d6')
    s.stairs('vua',0,0,4.5,Z+36,Z+26,18,5,'#e6e1d6',cheek=1.4,cc=W_,ch=1.6)
    # den da, cot co, ho sen
    x,z=-38,24; s.lathe('da',[(3.4,0),(3.4,1),(1.6,1.6),(1.2,4),(2.4,5),(2.4,5.6)],x,0,z,8,'#cfcabd'); s.box('da',x,5.6,z,3,3,3,'#bdb7a8'); s.roof(s.rect(7,7),s.rect(.4,.4),8.6,2.6,'#c2bcae',m='datho',lift=.8,cong=1.3,sub=4,nv=2,x=x,z=z,soffit=None,day=.4)
    s.flag(38,0,24,40,11); s.box('da',38,0,24,5,2,5,'#cfcabd')
    with s.env():
        s.lathe('vua',[(11,0),(11,1.4),(9.6,1.4),(9.6,.4)],0,0,45,24,'#e6e1d6') if 0 else None
        for sg in(-1,1):
            for j,(x,z) in enumerate(((34,2),(26,22),(18,34))): s.pot(sg*x,z,1.6,0,seed=j+sg*3+5,col='#c96a48' if j%2 else '#8f8a80')
            s.tree(sg*62,-34,36,17,'#578a3a',seed=2+sg,k=4,tr=1.8); s.tree(sg*36,-52,32,14,'#4f8037',seed=5+sg,k=3); s.palm(sg*66,6,30,11,seed=8+sg); s.tree(sg*64,40,24,10,'#6ea348',seed=11+sg,k=2); s.hedge(sg*12,52,sg*50,52,2.6,2.4)
