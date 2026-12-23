from kit import *
from khoi_2 import tuongbao
def mainho(s,x,y,z,w,d,h,col,**k):
    """mai nho bon mai co bo noc, bo dai, dau dao"""
    L=k.pop('noc',max(1.,w-d*.72)); o=k.pop('mid',None); b=k.pop('bo','#cfc6b4'); r=k.pop('r',.8); m=k.pop('m','ngoiong'); a=dict(lift=2.2,cong=1.35,sub=4.5,nv=4,hip=b,hipr=r*.75,day=.8); a.update(k)
    s.roof(s.rect(w,d),[(-L/2,-.05),(L/2,-.05),(L/2,.05),(-L/2,.05)],y,h,col,m=m,x=x,z=z,**a); s.ridge(L+1.4,y+h+r*.4,z,b,r,.7,'kim' if o!=0 else '',o or None,x=x)
def hai_phong_l2(s):
    """Den Kiep Bac: nghi mon hai tang rong, ba cua vom, cac o hoanh phi, hai tru bieu cao; sau la toa den mai ngoi do"""
    s.cell('cua',6,9,cua_ban(4,'#7a3a24','#5a2818','#99522f',False),7); s.cell('doi',2,18,cau_doi('#e8dcc2','#7a2a1e',9,3),7); s.cell('bien1',14,4,bien('KIẾP BẠC LINH TỪ','#d9cba8','#8a2a1c','#a8824a'),14); s.cell('cuanha',12,9,cua_ban(6),8)
    def rong(d,W,H):
        d.rectangle((0,0,W,H),fill='#d8ceb8'); d.rectangle((W*.02,H*.08,W*.98,H*.92),outline='#a59577',width=int(H*.05)); n=60
        for sg in(0,1):
            P=[((.08+.36*t if not sg else .92-.36*t)*W,H*(.5+.22*math.sin(t*13))) for t in np.linspace(0,1,n)]
            for i,(x,y) in enumerate(P): r=H*(.05+.11*(i/n)); d.ellipse((x-r,y-r,x+r,y+r),fill='#8f8064')
        d.ellipse((W*.46,H*.28,W*.54,H*.72),fill='#b0573a')
    s.cell('rong',26,5,rong,9)
    g=s.ground('co','#6e9a47'); g.paint(('p',[(-13,62),(-10,18),(10,18),(13,62)]),'lat','#c8b99c',12); g.paint(('r',-52,-46,52,18),'gach','#bf9170',12,edge='#8f8371'); g.paint(('path',[(-78,57),(78,57)],7),'dat','#c9ab7c',rough=.4)
    Z=14.; V='#ded3bd'; M='#a5563a'
    with s.at(0,0,Z):
        s.box('da',0,0,-3.5,82,1.6,14,'#a89f90',sub=12)
        ops=[dict(x=-24,w=8.5,h=10,t=5.5,trim=(.8,.6,'#c9bda4')),dict(x=0,w=13,h=13,t=5.5,trim=(1.,.7,'#c9bda4')),dict(x=24,w=8.5,h=10,t=5.5,trim=(.8,.6,'#c9bda4'))]
        with s.at(0,1.6,0): s.wall('vuacu',72,25,5.5,ops,V,sub=8)
        for o in ops:
            for sg in(1,): s.pic('cua',o['x'],1.6,-2.8,o['w'],o['h']+o['w']*.0,both=True); 
            th=np.linspace(0,pi,9); X_=np.stack([np.stack([o['x']-np.cos(th)*o['w']/2,th*0+1.6+o['h'],th*0-2.8],1),np.stack([o['x']-np.cos(th)*o['w']/2,1.6+o['h']+np.sin(th)*o['w']/2,th*0-2.8],1)],1); s.grid('go',X_,'#5a2818',X_[...,[0,1]]); s.grid('go',X_,'#5a2818',X_[...,[0,1]],flip=True)
        for x in(-35.2,-12.5,12.5,35.2): 
            for zz in(.5,-6.0): s.box('vua',x,1.6,zz,3.2,25,1.2,'#e6dcc8',sub=9)
            s.pic('doi',x,4,1.18,2.2,20)
        y=26.6
        for z_,r_ in((.0,0),(-5.5,180)):
            with s.at(0,0,z_,r_):
                s.pic('bien1',0,19.6+1.6+1.2,.15,15,4.2)
                for x in(-24,24): s.pic('rong',x,17.4,.15,17,4.0)
        s.loft('vua',s.rect(72,5.5),[(0,0),(1.6,.8),(1.6,2),(.4,2.4)],'#d3c8b2',0,y,-2.75,cap=True)
        s.box('vuacu',0,y+2.4,-2.75,68,6.4,4.2,V,sub=9); 
        for x in(-27,-9,9,27): s.pic('rong',x,y+3.4,-.55,14,4.2); s.pic('rong',x,y+3.4,-4.95,14,4.2,r=180)
        for x in(-34,-18,0,18,34): s.box('vua',x,y+2.4,-2.75,2.2,7.2,5.0,'#e6dcc8',sub=9)
        s.loft('vua',s.rect(68,4.2),[(0,0),(1.3,.7),(1.3,1.6),(0,2.2)],'#d3c8b2',0,y+8.8,-2.75,cap=True)
        with s.at(0,y+11,-2.75): s.silh('vua',[(-7,0),(7,0),(6,1.6),(3,2.2),(1.6,4.4),(0,5.4),(-1.6,4.4),(-3,2.2),(-6,1.6)],'#cfc3aa',1.6); s.lathe_x('vua',0,2.4,.9,1.4,.4,'#a5563a')
        for sg in(-1,1):   # tru bieu cao
            x=sg*40; s.loft('da',s.rect(6,6),[(0,0),(0,3.2),(-.7,4)],'#b3aa9a',x,0,-1,sub=9,cap=True); s.box('vuacu',x,4,-1,4.6,33,4.6,'#e2d8c4',sub=9); 
            for a in(0,90,-90,180):
                with s.at(x,0,-1,a): s.pic('doi',0,7,2.4,2.6,26)
            s.loft('vua',s.rect(4.6,4.6),[(0,0),(1.2,.8),(1.2,1.8),(-.3,2.4),(-.3,6.2),(1.1,7),(1.1,8),(-.6,8.8)],'#d3c8b2',x,37,-1,cap=True); s.lathe('vua',[(1.6,0),(2.4,1.6),(2.2,3),(.9,4.2),(1.3,5.4),(.5,6.4),(0,8.4)],x,45.8,-1,8,'#c9bda4')
            x2=sg*54; s.box('vuacu',x2,0,-1.5,22,12,3,'#d5cab4',sub=8)  # tuong noi + cong nho
            with s.at(x2,0,.2): s.wall('vuacu',11,14,3.4,[dict(x=0,w=5,h=6.6,t=3.4,f=None,trim=(.7,.5,'#c9bda4'))],V,sub=8); 
            mainho(s,x2,14,-1.5,15,8,4.6,M,noc=9,r=.7,lift=1.8); s.box('ngoiong',sg*66,12,-1.5,4,1,4.6,M)
    # toa den phia sau
    Z=-22
    s.box('da',0,0,Z,66,3.4,28,'#aaa190',sub=11,topm='lat',topc='#b9977c')
    with s.at(0,3.4,Z+9.5): s.wall('vua',60,12,1.2,[dict(x=x,w=9.4,h=9.6,k='vuong',f=('at','#ffffff','cuanha'),t=1.) for x in(-24,-12,0,12,24)],'#6d3b26',sub=11,back=False)
    for sg in(-1,1):
        with s.at(sg*30,3.4,Z,90*sg): s.wall('vuacu',19,12,1,[],'#e0d5bf',sub=10,back=False)
    s.box('vuacu',0,3.4,Z-9.5,60,12,1,'#e0d5bf',sub=12)
    for x in(-30,-18,-6,6,18,30): s.col('go',x,3.4,Z+12.6,.95,12,'#7a3424',8,'#b3aa9a')
    s.box('go',0,14.6,Z+12.6,63,1.3,1.2,'#8a4028',sub=16); mainho(s,0,15.6,Z,73,35,14,M,noc=52,mid='nguyet',m='ngoi',r=1.1,lift=3.6,sub=6,nv=5,bo='#d6c9b0')
    s.lathe('kim',[(2.4,0),(2.0,.6),(3.2,2.0),(3.4,3.4),(2.6,4.6),(3.0,5.2),(2.4,5.2),(0,4.6)],0,0,-1,12,'#8a6a3c')
    with s.env():
        s.tree(-60,-34,44,18,'#527f37',seed=1,k=4,tr=2); s.tree(62,-38,46,19,'#4d7a35',seed=2,k=4,tr=2); s.tree(-40,-54,30,13,'#5f9140',seed=3,k=2); s.tree(38,-54,30,13,'#5f9140',seed=4,k=2)
        for sg in(-1,1): s.tree(sg*48,40,26,11,'#6a9c42',seed=5+sg,k=2); s.pot(sg*17,26,1.1,0,seed=sg+2); s.hedge(sg*20,48,sg*68,48,3,2.6)
def hung_yen_l1(s):
    """Van mieu Xich Dang: nghi mon hai tang, ba cua go, lan can con tien, ba lau nho mai cong; vua cu loang mau thoi gian"""
    s.use=('contien',); s.cell('cua',6,9,cua_ban(2,'#6b3f28','#4d2a1a','#8d5a38'),9); s.cell('doi',2,14,cau_doi('#efe9da','#33302c',8,5),8); s.cell('bien1',14,3.4,bien('VĂN MIẾU XÍCH ĐẰNG','#e6dfcd','#7a2a1e','#8d8472'),14); s.cell('cuanha',12,9,cua_ban(6),8)
    V='#d6d0c2'; T='#c3bcac'; M='#7d6a5c'
    g=s.ground('co','#6e9a47'); g.paint(('r',-56,-50,56,40),'gach','#bb9378',12,edge='#8f8779'); g.paint(('r',-8,30,8,62),'lat','#c9c0ae',11); g.paint(('r',-78,50,78,60),'nhua','#8b8a88')
    Z=20.; W_=70.; Hh=19.
    with s.at(0,0,Z):
        s.box('da',0,0,-5,W_+6,1.5,16,'#a59d8f',sub=12)
        with s.at(0,1.5,0):
            ops=[dict(x=-23,w=8,h=9.4,t=1.6,f=('at','#ffffff','cua'),trim=(.9,.6,T)),dict(x=0,w=12.4,h=10.4,t=1.8,f=('at','#ffffff','cua'),trim=(1.1,.7,T)),dict(x=23,w=8,h=9.4,t=1.6,f=('at','#ffffff','cua'),trim=(.9,.6,T))]
            s.wall('vuacu',W_,Hh,9.6,[dict(o,t=1.6) for o in ops],V,sub=8,back=False)
            with s.at(0,0,-9.6,180): s.wall('vuacu',W_,Hh,2,[dict(o,t=1.6) for o in ops],V,sub=9,back=False)
            for x in(-33.4,-13.8,13.8,33.4):
                s.box('vua',x,0,.5,4.2,Hh,1.6,V,sub=8); s.pic('doi',x,3,1.35,2.4,13.4); s.box('vua',x,0,.7,5,2,2.2,T)
            s.pic('bien1',0,16.6-.4,.2,15,2.5)
            s.loft('vua',s.rect(W_,9.6),[(0,0),(1,.5),(1,1.2),(2.2,2),(2.2,2.8),(1.4,2.8)],T,0,Hh,-4.8,cap=True,capm='lat',capc='#b3aa9a')
            y=Hh+2.8
            for z_ in(1.0,-10.6): s.rail([(-W_/2-.4,z_),(W_/2+.4,z_)],y,5.2,V,cell='contien',post=V,every=11.9,pw=1.8,knob=False)
            for sg in(-1,1): s.rail([(sg*(W_/2+.4),-10.6),(sg*(W_/2+.4),1.0)],y,5.2,V,cell='contien')
            # ba lau
            for x,w,h,d in((-23,13,11,7.4),(0,19,14,8.4),(23,13,11,7.4)):
                with s.at(x,y,-4.8+d/2): s.wall('vuacu',w,h,d,[dict(x=0,w=w*.52,h=h*.34,t=d,trim=(.7,.5,T),dai=1.)],V,sub=7)
                for sg in(-1,1): s.box('vua',x+sg*(w/2-.9),y,-4.8+d/2+.35,1.8,h,1.,T,sub=9)
                s.loft('vua',s.rect(w,d),[(0,0),(1,.6),(1,1.4)],T,x,y+h,-4.8,cap=True); mainho(s,x,y+h+1.2,-4.8,w+7,d+6,3.8 if x else 3.4,M,noc=w-.6,r=.75,lift=2.6,mid=None,**({} if x else dict(noc=w-1)) if False else {})
                if not x:
                    s.box('vuacu',0,y+h+4,-4.8,12,5.4,5.2,V,sub=6)
                    for k in range(5): s.box('tron',-4.4+k*2.2,y+h+5.2,-2.2,1.1,3.2,.3,'#3a342e')
                    mainho(s,0,y+h+9.4,-4.8,18,10.4,4.6,M,noc=10.6,r=.8,mid='nguyet',lift=2.6)
        for sg in(-1,1):
            x=sg*(W_/2+3.2); s.box('vuacu',x,0,-4,3.8,25,3.8,V,sub=8); s.loft('vua',s.rect(3.8,3.8),[(0,0),(1,.6),(1,1.5),(-.2,2),(-.2,4.6),(.9,5.2),(.9,6),(-1,7)],T,x,25,-4,cap=True); s.lathe('vua',[(.9,0),(1.6,1.2),(1.4,2.2),(.4,3.4),(0,5)],x,32,-4,8,T)
            s.box('vuacu',sg*58,0,-4,39-17,8,2,'#c9c2b3',sub=9); s.box('ngoiong',sg*58,8,-4,22,1,3.6,M)
    Z=-24; s.box('da',0,0,Z,72,3,26,'#a59d8f',sub=11,topm='lat',topc='#b9977c')
    with s.at(0,3,Z+8.6): s.wall('go',66,11,1.,[dict(x=x,w=9.6,h=9,k='vuong',f=('at','#ffffff','cuanha'),t=1.) for x in(-26.4,-13.2,0,13.2,26.4)],'#5f3824',sub=12,back=False)
    s.box('vuacu',0,3,Z-9,66,11,1,V,sub=12)
    for sg in(-1,1): s.box('vuacu',sg*33,3,Z,1.4,11,18,V,sub=9)
    for x in(-33,-19.8,-6.6,6.6,19.8,33): s.box('vua',x,3,Z+11.6,1.8,11,1.8,'#cfc9ba',sub=9)
    mainho(s,0,13.6,Z,76,31,11,'#8a5644',noc=66,m='ngoi',r=1.,lift=1.6,sub=6,nv=4,mid='nguyet')
    with s.env():
        for sg in(-1,1): s.pot(sg*14,6,1.5,0,plant='tue',pc='#5f8f3c',seed=sg+2); s.tree(sg*62,-8,36,16,'#54823a',seed=3+sg,k=4,tr=1.8); s.tree(sg*48,-50,30,13,'#62943f',seed=8+sg,k=2); s.tree(sg*60,40,22,9,'#6ea044',seed=12+sg,k=2)
        for i,c in enumerate(('#d9a52a','#c8323a','#7a3f94','#3d8a55')): s.flag(-24+i*16,1.5+Hh+2.8,Z*0+20.8,11,5,col=c,star=False,ph=i)
        s.box('datho',-3,.3,-2,8,.6,5,'#a39a8a') if 0 else None
def nghe_an_l1(s):
    """Cong Tien thanh co Vinh: tuong da ong nau, cong vom vua trang, hai canh tuong xoe, vong lau hai tang mai; hao nuoc sen va cau gach"""
    s.use=('contien',); s.cell('cua',6,9,cua_ban(2,'#5a3a28','#40271a','#7a5236',False),8); s.cell('bien1',10,2.6,bien('TIỀN MÔN','#cfc6b2','#6b2a1c','#8d8472'),14)
    O='#a8683f'; V='#cfc7b5'; M='#5b6470'
    g=s.ground('co','#7ba24c'); g.paint(('r',-9,-10,9,62),'gach','#c08a68',11); g.paint(('r',-78,50,78,62),'nhua','#85868a'); g.paint(('r',-78,18,-9.5,40),'mau','#6c6248',rough=.6); g.paint(('r',9.5,18,78,40),'mau','#6c6248',rough=.6)
    Z=2.
    # tuong da ong hai ben
    for sg in(-1,1): s.loft('gach',[(sg*18,-14),(sg*70,-14),(sg*70,6),(sg*18,6)],[(1.6,0),(0,17)],O,0,0,Z-4,sub=8,cap=True,capm='co',capc='#8aa552'); s.box('gach',sg*44,17,Z+.6,52,2.6,2.8,O,sub=9); s.box('vua',sg*44,19.6,Z+.6,52.6,.7,3.6,V,sub=16)
    with s.at(0,0,Z+9):
        s.wall('vuacu',30,21,24,[dict(x=0,w=11,h=10.6,t=24,trim=(1.3,.9,'#ded7c6'))],V,sub=7,rev='#8d8778')
        s.pic('cua',-7.6,0,-3,5.4,14,r=62,both=True); s.pic('cua',7.6,0,-3,5.4,14,r=-62,both=True) if 0 else None
        for x in(-13.4,-8.4,8.4,13.4): s.box('vua',x,0,.6,2.2,21,1.4,'#ded7c6',sub=8)
        s.pic('bien1',0,17.6,.2,9.5,2.3); s.loft('vua',s.rect(30,24),[(0,0),(1.2,.6),(1.2,1.6),(.2,1.6)],'#d9d1c0',0,21,-12,cap=True,capm='lat',capc='#b9ae9c')
        s.rail([(-14.6,-.8),(14.6,-.8)],22.6,4.2,'#e3dccb',post='#e3dccb',every=9.7,pw=1.6,knob=False)
        for sg in(-1,1): s.rail([(sg*14.6,-23),(sg*14.6,-.8)],22.6,4.2,'#e3dccb',post='#e3dccb',every=11,pw=1.6,knob=False)
    # canh tuong xoe truoc cong
    for sg in(-1,1):
        P=[(sg*15,Z+9),(sg*18.5,Z+9),(sg*26,Z+20),(sg*22.5,Z+21.5)]; s.loft('vuacu',P,[(0,0),(0,13)],V,0,0,0,sub=7,cap=True); s.loft('vua',P,[(.6,0),(.6,1)],'#ded7c6',0,13,0,cap=True,sub=9); s.box('vua',sg*24.2,0,Z+21,4,15,4,'#ded7c6',sub=8); s.lathe('vua',[(1.4,0),(2,1.2),(1.7,2.4),(.5,3.6),(0,5)],sg*24.2,15,Z+21,8,'#ded7c6')
    # vong lau hai tang mai
    y=22.6; zc=Z-3
    s.box('vua',0,y,zc,17,1.2,12,'#c9c0ad',sub=9)
    for x in(-6.6,6.6):
        for z in(-4.2,4.2): s.box('vuacu',x,y+1.2,zc+z,2.0,10.4,2.0,'#d9d1c0',sub=7)
    s.box('vua',0,y+10.4,zc,16,1.3,10.8,'#d9d1c0',sub=9); s.box('vuacu',0,y+1.2,zc-3,8,9,1,'#c9c0ad',sub=8)
    s.roof(s.rect(25,19),s.rect(11.4,6.4),y+11.5,4,M,m='ngoiong',lift=3,cong=1.35,sub=4.5,nv=3,z=zc,hip='#b7b3a8',hipr=.65,lipc='#8d9298')
    s.box('vuacu',0,y+15,zc,11,5,6,'#d9d1c0',sub=6); [s.box('tron',x,y+16.4,zc+3.05,1.8,2.6,.2,'#3a342e') for x in(-3,0,3)]
    mainho(s,0,y+19.4,zc,19,14,5.4,M,noc=8.6,r=.75,mid='nguyet',lift=3,bo='#b7b3a8')
    s.cong_=0
    # cau gach qua hao
    s.box('gach',0,-1,29,18,1.6,24,'#b5714c',sub=9,topm='lat',topc='#cdbfa6'); 
    for sg in(-1,1): s.box('vuacu',sg*8.4,.6,29,1.6,3.6,24,'#cfc7b5',sub=8); [s.box('vua',sg*8.4,.6,z,2.4,5,2.4,'#ded7c6') for z in(17.5,29,40.5)]
    with s.env():
        for sg in(-1,1):
            x0,x1=sorted((sg*9.4,sg*78)); s.poly('nuoc',[(x0,18.4),(x1,18.4),(x1,39.6),(x0,39.6)],.25,'#5f8a78',sub=30,ao=.6); s.box('gach',(x0+x1)/2,0,17.6,x1-x0,1.4,1.6,'#a06a48',sub=20); s.box('gach',(x0+x1)/2,0,40.4,x1-x0,1.4,1.6,'#a06a48',sub=20)
            r=s.r
            for i in range(20):
                x,z=r.uniform(x0+3,x1-3),r.uniform(21,37); R=r.uniform(1.2,2.3); a=np.linspace(0,2*pi,8)[:-1]; s.poly('tron',[(x+R*math.cos(q),z+R*math.sin(q)) for q in a],.45+.02*i,hx('#6fa050')*r.uniform(.8,1.1),ao=.3)
                if i%4==0: s.lathe('tron',[(0,0),(.7,.5),(.9,1.3),(0,2.2)],x,.8,z,6,'#e58aa8',ao=.2)
            s.tree(sg*52,-34,32,14,'#5b8d3c',seed=2+sg,k=3); s.tree(sg*28,-44,28,12,'#6a9c44',seed=6+sg,k=2); s.tree(sg*70,-44,30,12,'#54843a',seed=9+sg,k=2)
            for k in range(6): x=sg*(14+k*11); s.lathe('kim',[(.4,0),(.4,5),(.7,5.2),(.7,5.9),(0,6.3)],x,0,46,6,'#c9ccd0')
            for k in range(5): a=A([sg*(14+k*11),4.8,46.]); b=A([sg*(25+k*11),4.8,46.]); t=np.linspace(0,1,5)[:,None]; s.tube('kim',a*(1-t)+b*t-A([0,1.8,0])*(4*t*(1-t)),.16,'#c9ccd0',seg=3,cap=False)
def quang_tri_l1(s):
    """Thanh co Quang Tri: cong vom vua xam, tru op hoa van, vong lau nho mai cong, tuong thanh, hao nuoc, cau va hai khau than cong"""
    def hv(d,W,H):
        d.rectangle((0,0,W,H),fill='#8f8d87'); a=W/3; w=max(1,int(W*.05))
        for j in range(int(H/a)+2):
            for i in range(4): x,y=i*a-(j%2)*a/2,j*a; d.line([(x,y),(x+a*.9,y+a*.45)],fill='#5f5d59',width=w); d.line([(x+a*.9,y+a*.45),(x+a*.5,y+a)],fill='#c9c6bd',width=w)
        d.rectangle((0,0,W,H),outline='#c9c6bd',width=w)
    s.cell('hv',3,15,hv,9); s.cell('bien1',12,2.6,bien('THÀNH CỔ QUẢNG TRỊ','#77746e','#f0e8d2',None),14)
    V='#a6a49d'; T='#b9b6ad'; M='#7a6f66'
    g=s.ground('co','#6f9a45'); g.paint(('r',-10,-40,10,62),'lat','#c9beb0',11); g.paint(('r',-78,16,-10,34),'mau','#5c5a44',rough=.6); g.paint(('r',10,16,78,34),'mau','#5c5a44',rough=.6); g.paint(('r',-78,52,78,62),'nhua','#87878a'); g.paint(('c',0,-40,16),'lat','#cfc4b4',11,edge='#9a9184')
    Z=6.
    for sg in(-1,1): s.loft('vuacu',[(sg*19,-10),(sg*78,-10),(sg*78,0),(sg*19,0)],[(2.2,0),(0,19)],V,0,0,Z-2,sub=8); s.box('vua',sg*48.5,19,Z-2.6,60,1.4,2.4,T,sub=16); s.poly('co',[(sg*19,Z-12),(sg*78,Z-12),(sg*78,Z-4),(sg*19,Z-4)],19,'#7da24c',sub=16)
    with s.at(0,0,Z+1.4):
        s.wall('vuacu',40,26,16,[dict(x=0,w=13,h=11,t=16,trim=(1.5,1.0,T))],V,sub=7,rev='#6f6d67')
        for sg in(-1,1):
            s.box('vua',sg*16.6,0,.9,5.6,27.4,2.4,T,sub=8); s.box('vuacu',sg*16.6,1.6,1.3,4,11,2.4,V,sub=8); s.box('vuacu',sg*16.6,14.4,1.3,4,10,2.4,V,sub=8); s.pic('hv',sg*10.6,1.5,.15,3.4,20)
        s.pic('bien1',0,20.6,.2,14,2.9); s.loft('vua',s.rect(40,16),[(0,0),(1.2,.6),(1.2,1.8),(.2,2.2)],T,0,26,-8,cap=True,capm='lat',capc='#a8a296',sub=12)
        with s.at(0,28.2,-3): s.wall('vuacu',14,11,10,[dict(x=0,w=5.4,h=4,t=10,trim=(.8,.6,T))],V,sub=7)
        s.loft('vua',s.rect(14,10),[(0,0),(1,.6),(1,1.4)],T,0,39.2,-8,cap=True); mainho(s,0,40.4,-8,21,16,5.6,M,noc=9.6,r=.8,lift=2.6,mid='nguyet',bo='#c3beb2')
        s.box('vua',0,13.4,0,0,0,0,V) if 0 else None
    # nui da, tuong sut lo chien tich
    r=s.r
    for i in range(16): s.box('gach',-52+r.uniform(-8,8),19+r.uniform(0,2.2),Z-3+r.uniform(-1.2,1),r.uniform(2,4),r.uniform(1,2.4),2,'#a0604a',sub=20)
    s.box('gach',0,-1,25,20,1.8,20,'#8d8478',sub=9,topm='lat',topc='#c9beb0')
    for sg in(-1,1): s.box('vuacu',sg*9.4,.8,25,1.8,3.6,20,T,sub=8); [s.box('vua',sg*9.4,.8,z,2.6,5.2,2.6,'#c9c6bd') for z in(16,25,34)]
    for sg in(-1,1):
        with s.at(sg*18,0,44,-sg*18,1.25):   # than cong
            s.box('da',0,0,0,8,1.8,11,'#c2bbad',sub=8)
            for sx in(-1,1): s.silh_side=0; s.box('go',sx*1.9,3.0,-.4,.9,2.0,8.6,'#a5452f',sub=9); [s.box('go',sx*1.9,5.0,zz,.9,1.4,2.2,'#a5452f') for zz in(1.6,)]
            s.box('go',0,3.0,-1.5,4,1.,3,'#8a3626')
            with s.at(0,6.2,.6,R=rx(-9)): s.tube('tron',[(0,0,-5.4),(0,0,-4.8),(0,0,-4.2),(0,0,0),(0,0,6.6),(0,0,7.2),(0,0,7.8)],[.4,.7,1.75,1.6,1.15,1.6,1.4],'#5d5a54',seg=10)
            for sx in(-1,1):
                for zz in(-3,2.6):
                    with s.at(sx*2.9,3.4,zz,90): s.lathe_x('go',0,0,0,1.7,.7,'#7d3222',10)
    # dai tuong niem phia trong
    s.lathe('da',[(15,0),(15,1.6),(12.6,1.6),(12.6,3.2),(10.4,3.2),(10.4,4.8),(7,4.8)],0,0,-40,16,'#b9b2a4'); s.lathe('co',[(10.2,4.8),(7,8.2),(3.4,9.8),(0,10)],0,0,-40,16,'#86a850')
    s.box('vua',0,9.6,-40,2.6,15,2.6,'#e2dccd',taper=.6,sub=9); s.lathe('den',[(0,0),(1.6,1),(1.3,2.6),(0,5)],0,24.6,-40,8,'#ffb45a',ao=0)
    with s.env():
        for sg in(-1,1):
            x0,x1=sorted((sg*10.4,sg*78)); s.poly('nuoc',[(x0,16.6),(x1,16.6),(x1,33.4),(x0,33.4)],.25,'#5d8878',sub=30,ao=.6); s.box('da',(x0+x1)/2,0,34,x1-x0,1.4,1.6,'#a59d8f',sub=20)
            s.palm(sg*36,-26,34,12,seed=2+sg); s.palm(sg*58,-34,38,13,seed=5+sg); s.palm(sg*44,-48,32,12,seed=8+sg); s.tree(sg*66,-52,26,11,'#5f9140',seed=11+sg,k=2); s.bush(sg*30,46,3.6,'#6fa043',seed=3+sg); s.bush(sg*60,42,4,'#d8474f',seed=5+sg)
def an_giang_l1(s):
    """Tam quan Rach Gia: ba vom tron nhu ba cau vong hong, tren moi vom co lau mai ngoi ong, hoanh phi, co; duong co vach vang"""
    s.cell('doi',2.4,12,cau_doi('#c98aa0','#6e2440',6,6,'#7d2e4c'),9); s.cell('tho',5,2.4,bien('RẠCH GIÁ','#a83a5c','#ffe9b8',None),14)
    H='#e79bb0'; HD='#b04a6c'; T='#f3c4cf'; M='#d98a78'
    g=s.ground('nhua','#7d8188') if 0 else s.ground('mau','#6f747c'); g.paint(None,'nhua','#75797f')
    for sg in(-1,1): g.paint(('r',*sorted((sg*56,sg*78))[:1],-62,sorted((sg*56,sg*78))[1],62),'lat','#cfc4b2',13); g.lines([((sg*3.4,-62),(sg*3.4,62))],2.0,'#e9b93a'); g.lines([((sg*29,z),(sg*29,z+7)) for z in range(-60,60,14)],1.0,'#e8e8e6')
    for i in range(9): g.paint(('r',-26+i*6.2,40,-23+i*6.2,50),'mau','#e6e6e2')
    def vong(x,R,h,w,t,z=0):
        """vom day cong hai mep, rong bang w quanh cua ban kinh R"""
        n=16; a=np.linspace(0,pi,n+1); I=np.concatenate([[[x-R,0]],np.stack([x-np.cos(a)*R,h+np.sin(a)*R],1),[[x+R,0]]]); O_=np.concatenate([[[x-R-w,0]],np.stack([x-np.cos(a)*(R+w),h+np.sin(a)*(R+w)],1),[[x+R+w,0]]]); Zf=np.full((len(I),1),t/2)
        s.grid('vua',np.stack([np.concatenate([I,Zf],1),np.concatenate([O_,Zf],1)],1),H,np.stack([I,O_],1),flip=False); s.grid('vua',np.stack([np.concatenate([I,-Zf],1),np.concatenate([O_,-Zf],1)],1),H,np.stack([I,O_],1),flip=True)
        for L,f,c in((I,True,HD),(O_,False,H)): s.grid('vua',np.stack([np.concatenate([L,-Zf],1),np.concatenate([L,Zf],1)],1),c,np.stack([np.stack([L[:,1],L[:,0]*0],1),np.stack([L[:,1],L[:,0]*0+t],1)],1),flip=f,smooth=True) if 0 else s.grid('vua',np.stack([np.concatenate([L,-Zf],1),np.concatenate([L,Zf],1)],1),c,None,flip=f)
        for zz,f in((t/2+.5,False),(-t/2-.5,True)):   # vien do quanh vom
            q=I+nrm(I-A([x,h]))*A([1.3,1.3]); q[0]=[x-R-1.3,0]; q[-1]=[x+R+1.3,0]; Zz=np.full((len(I),1),zz); s.grid('vua',np.stack([np.concatenate([I,Zz],1),np.concatenate([q,Zz],1)],1),HD,None,flip=f)
    vong(0,17,17,7.5,9); vong(-37,9.5,13,5.5,8); vong(37,9.5,13,5.5,8)
    for sg in(-1,1):
        s.box('vua',sg*20.8,0,0,7.4,24,10,H,sub=9); s.box('vua',sg*20.8,0,0,8.6,2.6,11.2,HD,sub=14); s.box('vua',sg*49.6,0,0,5.6,2.6,9.2,HD,sub=14); s.box('vua',sg*26.6,0,0,4,20,8,H,sub=9)
        for zz,r_ in((5.12,0),(-5.12,180)): s.pic('doi',sg*20.8,4.4,zz,3.8,17,r=r_)
    def lau(x,y,w,d,tang,k):
        for t in range(tang):
            hh=5.4*k; s.box('vua',x,y,0,w,hh,d,H,sub=8); [s.box('vua',x+w*(i-1.5)/3.2,y,d/2+.1,.9,hh,.6,T,sub=20) for i in range(4)]; [s.box('vua',x+w*(i-1.5)/3.2,y,-d/2-.1,.9,hh,.6,T,sub=20) for i in range(4)]
            [s.lathe_x('vua',x+w*(i-1)/3.2,y+hh*.5,z,1.3*k,.4,'#7d2e4c',10) for i in range(3) for z in(d/2+.1,-d/2-.1)] if t or tang==1 else [s.pic('tho',x,y+.8,sg*(d/2+.15),w*.7,hh*.7,r=0 if sg>0 else 180) for sg in(-1,1)]
            s.loft('vua',s.rect(w,d),[(0,0),(.8,.4),(.8,1)],T,x,y+hh,0,cap=True); y+=hh+.6
            last=t==tang-1; w2,d2=(w*.80,d*.80); s.roof(s.rect(w+5*k,d+5*k),s.rect(w2,.1 if last else d2),y,(4.2 if last else 2.8)*k,M,m='ngoiong',lift=1.7*k,cong=1.3,sub=4.4,nv=3,x=x,hip='#c4607c',hipr=.62*k,soffit='#c77a90',sofm='vua',day=.7); y+=(4.2 if last else 2.6)*k; w,d=w2,d2
        s.ridge(w+1,y+.3,0,'#c4607c',.8*k,.6,'kim','nguyet' if tang>1 else None,x=x)
        return y
    s.box('vua',0,40.4,0,26,3.0,8.6,H,sub=9); y=lau(0,43.2,25,8,2,1.0); s.flag(0,y,0,13,8)
    for sg in(-1,1): s.box('vua',sg*37,27,0,13,2.2,7.6,H,sub=9); lau(sg*37,29,12.4,7,1,.85)
    with s.env():
        for sg in(-1,1):
            s.box('lat',sg*67,0,0,22,1.2,124,'#d3c9b8',sub=30); s.lamp(sg*60,34,30,1.2,two=True); s.lamp(sg*60,-34,30,1.2,two=True)
            for i,z in enumerate((-46,-16,16,48)): s.tree(sg*70,z,26,9.5,('#5f9540','#6ea348')[i%2],seed=i+sg*3+5,k=2,y=1.2) if i%2==0 else s.cau(sg*70,z,30,i+3,1.2)
            for z in(-30,2,30): s.pot(sg*64,z,1.,1.2,plant='hoa',pc='#e0506a',seed=int(z)+40)
def ha_tinh_l2(s):
    """Cong vom chua Huong Tich: cong vom da vua cu phu reu tren bac da nui Hong Linh, am tho dang sau, da tang reu, tung bach"""
    s.cell('bien1',8,2.4,bien('HƯƠNG TÍCH TỰ','#8d887c','#f1e8cf',None),14); s.cell('cua',10,8,cua_ban(4,'#5f3d28','#452a1b','#7d5538'),8)
    g=s.ground('co','#5f8c42'); g.paint(('path',[(0,62),(-3,48),(1,36)],15),'da','#a39c8c',14,rough=.7,soft=1.); 
    V='#c3bdae'; R='#7f8078'
    f=lambda X,Z:np.sin(X*.09+Z*.05)*.5+np.sin(X*.21-Z*.17+1)*.3+np.sin(Z*.31+X*.13+2)*.25
    def H(X,Z):
        t=np.clip((38-Z)/42,0,1); t=t*t*(3-2*t); u=1-np.clip((np.abs(X)-34)/44,0,1)**1.4*.55; Y=27*t*u; Y=np.where((np.abs(X)<34)&(Z<2),25.6,Y+f(X,Z)*3.2*(Y>.5)); Y=np.where((np.abs(X)<9.5)&(Z>1),np.minimum(Y,26*np.clip((38-Z)/36,0,1)-2.5),Y); return np.maximum(Y,0)
    def mau(X,Z,Y,sl): k=np.clip((sl-.75)*1.1+f(X,Z)*.35,0,1)[...,None]; return hx('#5f8c3c')*(1-k)+hx('#8b8a7e')*k
    cao=s.terrain(H,mau,28,23,z1=38,base=0)
    s.stairs('da',0,0,26,37,3.4,13,15,'#b5ae9e',cheek=2.6,cc='#a29c8d',cm='datho',ch=2.6)
    Z=0.; y=26
    s.box('lat',0,y-1.5,-18,62,1.7,40,'#a59d8b',sub=12)
    with s.at(0,y,Z):
        s.wall('vuacu',32,20,7,[dict(x=0,w=9.6,h=9.6,t=7,trim=(1.1,.8,'#d3cdbd'))],V,sub=6,rev='#77746a')
        for x in(-14.4,-7.4,7.4,14.4): 
            for zz in(.4,-7.4): s.box('vua',x,0,zz,2.2,20,1.2,'#d3cdbd',sub=8)
        s.pic('bien1',0,15.8,.2,8.4,2.5); s.loft('vua',s.rect(32,7),[(0,0),(1.1,.6),(1.1,1.5),(0,2)],'#cfc8b7',0,20,-3.5,cap=True); s.box('vuacu',0,22,-3.5,17,5.6,5,V,sub=7); s.loft('vua',s.rect(17,5),[(0,0),(.9,.5),(.9,1.3)],'#cfc8b7',0,27.6,-3.5,cap=True); mainho(s,0,28.8,-3.5,22,10.4,4.4,'#6f6a62',noc=15,r=.8,lift=2.4,mid='nguyet')
        for sg in(-1,1): s.box('vuacu',sg*24,0,-3.5,16,9,2.6,'#b5afa0',sub=7); s.box('ngoiong',sg*24,9,-3.5,16,1,4.4,'#6f6a62'); s.box('vua',sg*32.4,0,-3.5,3.4,17,3.4,V,sub=8); s.lathe('vua',[(1.4,0),(2,1.4),(1.7,2.6),(.5,4),(0,5.6)],sg*32.4,17,-3.5,8,'#cfc8b7')
    zc=-27; s.box('da',0,y,zc,46,2.4,24,'#98917f',sub=9)
    with s.at(0,y+2.4,zc+8): s.wall('go',40,9.6,1,[dict(x=x,w=9,h=8,k='vuong',f=('at','#ffffff','cua'),t=1) for x in(-14,0,14)],'#5f3d28',sub=10,back=False)
    for sg in(-1,1): s.box('vuacu',sg*20.5,y+2.4,zc,1.4,9.6,17,'#b5afa0',sub=8)
    s.box('vuacu',0,y+2.4,zc-8,41,9.6,1,'#b5afa0',sub=10)
    for x in(-20,-7,7,20): s.col('go',x,y+2.4,zc+10.6,.8,9.6,'#6b4630',8,'#98917f')
    mainho(s,0,y+11.6,zc,52,27,10,'#77695c',noc=38,m='ngoi',r=1.,lift=2.8,mid='nguyet',sub=6)
    s.lathe('kim',[(1.6,0),(1.4,.4),(2.3,1.4),(2.4,2.4),(1.8,3.2),(2.1,3.7),(1.6,3.7),(0,3.2)],0,y+.2,-10,10,'#7d6a45')
    with s.env():
        r=s.r
        for i,(x,z,q) in enumerate(((-20,26,7),(-28,16,8),(20,22,7.4),(30,12,8.6),(-40,28,6),(42,28,6.4),(-14,34,4.4),(14,34,4.2),(-56,12,8),(56,8,7),(-34,36,4),(26,36,4.6))): s.rock(x,z,q,cao(x,z)-1.4,('#8d8d82','#7f8a68')[i%2],seed=i,sq=.75,sub=2)
        for i,(x,z,h) in enumerate(((-52,-10,38),(54,-14,40),(-62,26,28),(62,28,28),(-44,-48,36),(44,-50,36))): (s.pine if i%2 else s.tree)(x,z,h,11 if i%2 else 14,'#4a7540' if i%2 else '#567f38',seed=i,y=cao(x,z)-.5)
        for i in range(14): x,z=r.uniform(-72,72),r.uniform(-20,36); (abs(x)>13 and z>4 or abs(x)>38) and s.bush(x,z,r.uniform(2.6,4.4),'#5f8d3e',seed=i,y=cao(x,z)-.6)
