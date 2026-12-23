from mau import *
from khoi_2 import tuongbao
from khoi_3 import mainho
def phen(c='#c9a566',c2='#8a6838',n=14):
    """vach phen tre dan nong mot"""
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=c2); m=max(4,round(n*H/W)); a,b=W/n,H/m
        for j in range(m):
            for i in range(n): q=(i+j)%2; g=hx(c)*(1.06 if q else .88); d.rectangle((i*a+(.5 if q else 1.4),j*b+(1.4 if q else .5),(i+1)*a-(.5 if q else 1.4),(j+1)*b-(1.4 if q else .5)),fill=tuple(int(min(1,x)*255) for x in g))
        for x in(.0,.32,.66,.97): d.rectangle((W*x,0,W*(x+.03),H),fill='#9a7842')
        for y in(0,.48,.95): d.rectangle((0,H*y,W,H*(y+.05)),fill='#9a7842')
    return f
def nhatranh(s,w,d,h,hm,col='#b59a68',vach='phen',n=5,ov=5,y0=1.2,nen='#c0a582',hien=0,thung=True,lift=.6,cot='#8a6a44'):
    """nha mai tranh bon mai, vach phen, cot tre; mai day va bu"""
    s.box('gach',0,0,0,w+3,y0,d+3+hien,nen,sub=9); dd=d-hien
    with s.at(0,y0,-hien/2):
        s.box('go',0,0,0,w,h,dd,'#8a6a44',sub=9,top=False)
        for a,b,ww,r,k in((0,dd/2+.08,w,0,n),(0,-dd/2-.08,w,180,n),(w/2+.08,0,dd,90,max(1,round(n*dd/w))),(-w/2-.08,0,dd,-90,max(1,round(n*dd/w)))):
            with s.at(a,0,b,r): [s.pic(vach if not(r==0 and i==k//2) else 'cuatre',(-ww/2+(i+.5)*ww/k),.1,0,ww/k*.95,h*.96) for i in range(k)]
        if hien: [s.col('go',-w/2+i*w/n,0,dd/2+hien-.6,.55,h,cot,6) for i in range(n+1)]
    s.roof(s.rect(w+2*ov,d+2*ov,2.4),s.rect(w*.62,.8,.2),y0+h-1.2,hm,col,m='tranh',lift=lift,cong=1.06,sub=6,nv=4,hip=hx(col)*.9,hipr=.9,day=1.9,soffit='#6d5232',dao=False,nu0=3); s.tube('tranh',[(-w*.33,y0+h-1.2+hm,0),(0,y0+h-1.4+hm,0),(w*.33,y0+h-1.2+hm,0)],[1.3,1.2,1.3],hx(col)*.85,6)
    for i in range(3): x=-w*.22+i*w*.22; [s.bar('go',(x,y0+h+hm+.2,0),(x+.6*sg,y0+h+hm*.55,sg*(d/2+ov)*.42),.35,'#a88a54') for sg in(-1,1)]
def chuoi(s,x,z,h=11,seed=0,y=0):
    q=np.random.default_rng(seed); s.lathe('tron',[(1.1,0),(.8,h*.55),(.4,h*.62)],x,y,z,6,'#9aa860')
    for i in range(6): s.frond(x,y+h*.6,z,i*1.05+q.uniform(0,.5),h*.72,.9,'#6f9f40',col,.5) if 0 else s.crown if 0 else None
    for i in range(6):
        a=i*1.05+q.uniform(-.2,.2); L=h*q.uniform(.55,.75); t=np.linspace(0,1,5); u=A([math.cos(a),0,math.sin(a)]); v=A([-math.sin(a),0,math.cos(a)]); C=np.stack([A([x,y+h*.58,z])+u*L*tt+A([0,h*.42*math.sin(tt*2.3),0]) for tt in t]); w=h*.13*np.sin(np.clip(t*.9+.12,0,1)*pi)[:,None]+.05; X=np.stack([C-v*w,C-A([0,h*.02,0]),C+v*w],1); cc=('#6f9f40','#7fae48','#5f8f38')[i%3]; s.grid('tron',X,cc,smooth=True); s.grid('tron',X,hx(cc)*.8,flip=True,smooth=True)
def nghe_an_l3(s):
    """Nha tranh Lang Sen que Bac: loi vao giua hai hang rao dam but xen, hai nep nha tranh vach phen vuong goc, cau, chuoi, cong tre"""
    s.cell('phen',6,7,phen(),9); s.cell('cuatre',6,7,lambda d,W,H:[phen('#b08a50','#6a4a28')(d,W,H),d.rectangle((W*.18,H*.05,W*.82,H),fill='#2a1d12'),d.rectangle((W*.50,H*.05,W*.82,H),fill='#8a6438')],9)
    g=s.ground('co','#6a9a42'); g.paint(('r',-50,-30,46,20),'dat','#cdb28c',rough=.35); g.paint(('r',-6,18,6,62),'dat','#d6bc98',edge='#a89272',rough=.1); g.paint(('r',-72,26,-22,56),'co','#7db04a'); g.flowers(('r',20,28,70,56),['#e8c84a','#e0607a','#f4f0e4'],.03)
    with s.at(-6,0,-18): nhatranh(s,60,21,11.5,13,n=8,hien=4)
    with s.at(42,0,2,-90): nhatranh(s,34,17,10,10.5,n=5,ov=4)
    for sg in(-1,1): s.hedge(sg*8.4,22,sg*8.4,60,4.6,5,'#4a7d33'); s.hedge(sg*(8.4+30),22.5,sg*10.6,22.5,3.6,4,'#548a38')
    # cong tre
    [s.tube('go',[(sg*6.4,0,58),(sg*6.2,15,58)],.6,'#9aa568',6) for sg in(-1,1)]; [s.bar('go',(-8,y,58),(8,y,58),.7,'#a8ad6c') for y in(12.6,15)]; [s.bar('go',(x,12.6,58),(x,15,58),.45,'#a8ad6c') for x in(-4,-1.4,1.4,4)]; s.box('tranh',0,10.2,55.4,11.4,.6,6,'#a98f62',sub=8,bot=True)
    # ang nuoc, chum, vong
    [s.lathe('datho',[(1.6,0),(2.6,1.6),(2.7,3),(2.,4.4),(2.2,4.9),(1.7,4.6)],x,0,z,10,c) for x,z,c in((28,-14,'#7a5a3c'),(31,-10,'#8a6444'),(26,-9.6,'#6f523a'))]; s.box('go',-24,0,6,9,2.6,3.4,'#a07c50',sub=9)
    with s.env():
        [s.cau(x,z,h,i) for i,(x,z,h) in enumerate(((-16,26,36),(16,27,38),(-20,42,33),(20,44,34),(-48,-2,36)))]; [chuoi(s,x,z,h,i) for i,(x,z,h) in enumerate(((-44,10,13),(-51,16,11),(22,34,11),(28,36,9.5),(-58,-16,13)))]
        canh(s,[(-64,-40,1.2),(66,-44,1.15),(-28,-52,1.1),(20,-53,1.05),(-68,18,.8),(70,34,.8)],31,13); r=s.r
        for i in range(12): x=-46+i*1.6+r.uniform(-1,1); z=-50+r.uniform(-4,4); s.tube('go',[(x-30*0,0,z),(x+1,14,z),(x+4,26,z+2)],[.4,.35,.15],'#8aa04c',4); s.crown(x+3,22,z+1,3.6,'#7aa845','lathong',4,seed=i,sq=1.1,core=0) if i%2 else None
def phu_tho_l3(s):
    """Den Hung: Den Thuong tuong da xam trang, bon tru bieu cao, cua vom, hai tuong vo si dap noi; Lang vua Hung ben phai; bac thang da tren nui Nghia Linh"""
    V='#d3cfc4'; M='#7d7a70'; s.cell('bien1',12,2.6,bien('NAM VIỆT TRIỆU TỔ','#d9d5ca','#2a2a2a','#8a867a'),12); s.cell('doi',2,14,cau_doi('#e2dfd5','#3a3a38',10,4,'#a5a196'),8); s.cell('cua',5,8,cua_ban(4,'#5f2a1a','#451c12','#7d4028'),8)
    def vosi(d,W,H):
        d.rectangle((0,0,W,H),fill='#cfcabd'); d.rectangle((W*.04,H*.02,W*.96,H*.98),outline='#a5a094',width=2); p=lambda P,c:d.polygon([(x*W,y*H) for x,y in P],fill=c)
        p([(.36,.92),(.30,.62),(.70,.62),(.64,.92),(.54,.92),(.5,.72),(.46,.92)],'#3a5f8a'); p([(.24,.34),(.76,.34),(.74,.66),(.26,.66)],'#b5862f'); p([(.30,.36),(.70,.36),(.62,.60),(.38,.60)],'#2f7f6a'); p([(.24,.34),(.10,.52),(.20,.60),(.32,.44)],'#b04030'); p([(.76,.34),(.90,.48),(.82,.58),(.68,.44)],'#b04030'); d.ellipse((W*.38,H*.12,W*.62,H*.33),fill='#c9825a'); p([(.34,.18),(.5,.03),(.66,.18)],'#c99a35'); d.rectangle((W*.86,H*.06,W*.90,H*.94),fill='#6a4a2a'); d.rectangle((W*.28,H*.90,W*.48,H*.96),fill='#2a2a2a'); d.rectangle((W*.52,H*.90,W*.72,H*.96),fill='#2a2a2a')
    s.cell('vosi',5,9,vosi,12)
    def H0(X,Z): return 11.*np.clip((26-Z)/22,0,1)+1.2*np.sin(X*.09+Z*.05)*np.clip((np.abs(X)-30)/30,0,1)*np.clip((26-Z)/22,0,1)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#5f8f3d')*(1-np.clip(sl-.2,0,1)[...,None]*.35)+hx('#8a7a58')*np.clip(sl-.2,0,1)[...,None]*.35,24,22,m='co',skirt='#8a7355')
    s.box('datho',0,8,-24,116,3.6,52,'#a39d90',sub=9,topm='gach',topc='#bd8d72'); y=11.6
    # bac thang
    s.stairs('da',0,0,11.6,28,4,20,15,'#c9c3b5',cheek=2.6,cc='#aaa496'); s.box('lat',0,-.4,46,22,1,33,'#cbc4b4',sub=10); [s.lathe('da',[(1.6,0),(1.1,1.4),(1,5),(1.8,5.8),(2.2,7.4),(1.8,8.4),(2.4,9),(.6,10.6),(0,11.4)],sg*13.6,0,32,8,'#b0aa9c') for sg in(-1,1)]
    with s.at(-14,y,-22): # Den Thuong
        s.box('da',0,0,0,60,1.6,30,'#b5afa2',sub=9); W=54.
        with s.at(0,1.6,10): s.wall('vua',W,17,3,[dict(x=0,w=9.4,h=11,k='vom',t=2.8,trim=(1.2,.5,'#e6e3da'),f=('at','#ffffff','cua')),dict(x=-21.4,w=5.4,h=8.4,k='vom',t=2.8,trim=(.8,.5,'#e6e3da'),f=('at','#ffffff','cua')),dict(x=21.4,w=5.4,h=8.4,k='vom',t=2.8,trim=(.8,.5,'#e6e3da'),f=('at','#ffffff','cua'))],V,sub=9,back=False); s.pic('bien1',0,12.8,.3,12.6,2.8); [s.pic('vosi',sg*9.6,1,.16,6.4,11) for sg in(-1,1)]; s.box('vua',0,17,-.8,W+2,1.4,5,'#e0ddd3',sub=10); s.dragon('vua','#d9d5ca',22,1.) if 0 else None
        with s.at(0,18.4+1.6,9): 
            for sg in(-1,1):
                with s.at(0,0,0,0 if sg>0 else 180): s.at; 
            s.silh('vua',[(-15,0),(-12,2.4),(-8.6,1.8),(-6.4,3.6),(-3.4,3),(0,6.4),(3.4,3),(6.4,3.6),(8.6,1.8),(12,2.4),(15,0)],'#d9d5ca',1.2)
        for x,h in((-14.6,30),(14.6,30),(-27.6,24),(27.6,24)):
            s.box('vua',x,1.6,11,3.6,h-8,3.6,V,sub=9); s.box('da',x,1.6,11,4.8,2.4,4.8,'#b5afa2'); s.pic('doi',x,4.6,12.86,2.6,h-13); s.loft('vua',s.rect(3.6,3.6),[(0,0),(1,.6),(1,1.6),(0,2.2),(0,4.4),(1.1,5),(1.1,5.8),(0,6.4)],'#e0ddd3',x,h-6.4,11,cap=True); s.lathe('vua',[(1,0),(1.7,1.2),(1.4,2.6),(.4,3.6),(0,5)],x,h,11,8,'#c9c5b9')
        s.box('vua',0,1.6,-2,52,13,22,hx(V)*.95,sub=9,top=False); mainho(s,0,14.2,-3,60,30,10,M,noc=42,r=1.,lift=2.4,mid='nguyet',m='ngoiong',bo='#d9d5ca',sub=6.5,nv=4)
    with s.at(38,y,-16,-14): # Lang vua Hung
        s.box('da',0,0,0,24,1.4,24,'#b5afa2',sub=9); s.rail([(-11,11),(-3,11)],1.4,3.4,'#cfcabd',cell='hoachanh',post='#cfcabd',every=8,knob=False,pw=1.4); s.rail([(3,11),(11,11),(11,-11),(-11,-11),(-11,11)],1.4,3.4,'#cfcabd',cell='hoachanh',post='#cfcabd',every=11,knob=False,pw=1.4)
        s.box('vua',0,1.4,0,9.6,12,9.6,'#d9d5ca',sub=9,top=False)
        for a in range(4):
            with s.at(4.86*math.sin(a*pi/2),1.4,4.86*math.cos(a*pi/2),a*90): s.box('tron',0,1,0,3,5.6,.14,'#2a2622'); s.pic('doi',-3.4,1.4,.1,1.5,9); s.pic('doi',3.4,1.4,.1,1.5,9)
        s.roof(s.rect(16,16),s.rect(7.4,7.4),12.8,3.2,M,m='ngoiong',lift=2.2,cong=1.3,sub=5,nv=3,hip='#d9d5ca',hipr=.55); s.box('vua',0,15.6,0,6.8,3.4,6.8,'#d9d5ca',sub=10); mainho(s,0,18.6,0,12.6,12.6,4.6,M,noc=3,r=.55,lift=2.,mid=0,m='ngoiong',bo='#d9d5ca',sub=5,nv=3)
    with s.env():
        T=((-68,-40,1.35),(66,-44,1.35),(-64,-6,1.2),(68,6,1.05),(-44,28,1.05),(46,30,1.05),(-66,46,.9),(68,48,.85),(-36,-55,1.1),(16,-56,1.1),(-26,46,.75),(28,48,.75))
        for i,(x,z,q) in enumerate(T): s.tree(x,z,34*q,14*q,('#4a7a33','#5f9040','#547f38','#6d9c42')[i%4],seed=i,k=2,y=max(0,float(cao(x,z))-1),tr=1.6)
        s.flag(8,y,-6,22,8); s.pot(-22,-4,1.2,y,seed=2); s.pot(-6,-4,1.2,y,seed=3); [s.lathe('kim',[(2.2,0),(1.6,1.2),(2.8,2.6),(3,4.4),(2.6,4.8),(0,4)],-14,y,-5,10,'#8a7a4a')]
def thai_nguyen_l2(s):
    """ATK Dinh Hoa: nha tuong niem mai ngoi do hai tang tren doi, lau chuong cot do, vuon hoa, lan tranh trong rung co"""
    M='#c25a3a'; s.cell('cua',5,8,cua_ban(4,'#8a3a24','#662818','#a8563a'),8); s.cell('bien1',16,2.4,bien('NHÀ TƯỞNG NIỆM CHỦ TỊCH HỒ CHÍ MINH','#8a1f18','#ffd86a',lh=.5),12); s.cell('phen',6,7,phen(),9); s.cell('cuatre',6,7,lambda d,W,H:[phen('#b08a50','#6a4a28')(d,W,H),d.rectangle((W*.2,H*.05,W*.8,H),fill='#2a1d12')],9)
    def H0(X,Z): return 12.*np.clip((14-Z)/20,0,1)**.9+16*np.clip((-34-Z)/26,0,1)**1.3*(1+.3*np.sin(X*.07))
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#6a9c42')*(1-np.clip(Y/30,0,.45)[...,None])+hx('#3f6f34')*np.clip(Y/30,0,.45)[...,None],26,22,m='co',skirt='#8a7355')
    s.box('datho',0,9,-13,84,3.4,34,'#a59c8c',sub=9,topm='gach',topc='#c5806a'); y=12.4; s.stairs('da',0,0,12.4,28,3.6,18,15,'#cfc6b6',cheek=2.4,cc='#c5806a',cm='gach'); s.box('gach',0,-.4,45.4,20,1,34,'#c98a72',sub=9)
    with s.at(0,y,-15): 
        s.box('da',0,0,0,52,2.4,24,'#c9bfae',sub=9,topm='gach',topc='#c5806a'); [s.stairs('da',0,0,2.4,15,12,14,3,'#cfc6b6')]
        s.box('vua',0,2.4,-1,40,11,15,'#ead9b4',sub=9,top=False); [s.pic('cua',x,2.4,6.6,6.4,9.4) for x in(-15,-7.5,0,7.5,15)]; [s.col('son',-22+i*44/5,2.4,b*10.4,.95,11,'#b8402c',9) for i in range(6) for b in(-1,1)]; s.pic('bien1',0,12.,7.2 if 0 else 11.6,19,2.7); s.box('son',0,12.8,0,46,1.2,22.6,'#b8402c',sub=12,bot=True)
        s.roof(s.rect(56,32),s.rect(32,12),14,5.6,M,lift=3.,cong=1.3,sub=7,nv=4,hip='#e8dcc4',hipr=.8); s.box('vua',0,18.8,0,31,4.4,11,'#ead9b4',sub=10,top=False); mainho(s,0,22.8,0,40,20,8,M,noc=25,r=.9,lift=3.,mid='nguyet',m='ngoi',bo='#e8dcc4',sub=7,nv=4)
    # lau chuong ben phai
    with s.at(54,cao(54,6)-1 if 0 else 4,14):
        s.box('da',0,-4,0,18,6,18,'#c9bfae',sub=9,topm='gach',topc='#c5806a'); [s.col('son',a*6,2,b*6,.8,10,'#b8402c',8) for a in(-1,1) for b in(-1,1)]; s.lathe('kim',[(3,0),(2.7,.6),(2.3,4),(2.,5.6),(0,6.4)],0,4.2,0,12,'#3a3a38'); s.box('go',0,11.2,0,13,1,13,'#a03a28',bot=True)
        s.roof(s.rect(21,21),s.rect(8,8),11.8,3.8,M,lift=2.6,cong=1.35,sub=5,nv=3,hip='#e8dcc4',hipr=.6); s.box('vua',0,15.2,0,7.4,2.6,7.4,'#ead9b4'); mainho(s,0,17.6,0,13.6,13.6,5,M,noc=3,r=.6,lift=2.2,mid=0,m='ngoi',bo='#e8dcc4',sub=5,nv=3)
    # lan tranh trong rung
    with s.at(-54,3.4,18,24): s.box('datho',0,-4,0,22,4.2,15,'#94836a',sub=8); nhatranh(s,17,10.5,7.4,8,n=3,ov=3,y0=.8)
    with s.env():
        T=((-70,-40,1.2),(-48,-50,1.2),(-20,-54,1.1),(14,-55,1.15),(44,-50,1.2),(70,-40,1.2),(-68,-10,1.05),(70,-12,1.),(-70,42,.9),(-34,2,.8),(36,34,.7))
        for i,(x,z,q) in enumerate(T): s.tree(x,z,32*q,13*q,('#41702f','#578a3a','#4c7a35','#649a40')[i%4],seed=i,k=2,y=max(0,float(cao(x,z))-1),tr=1.4)
        r=s.r; [s.bush(sg*r.uniform(16,66),r.uniform(34,57),2.6+r.uniform(0,1),('#ef8a2a','#e0502a','#f0b43a','#6a9c42')[i%4],seed=i+sg) for sg in(-1,1) for i in range(8)]; s.flag(-26,y,1,22,8)
def thanh_hoa_l2(s):
    """Chinh dien Lam Kinh: toa chinh dien go lim do ba nep mai lon tren them da co rong da, san rong gach, bia Vinh Lang voi rua, cay da co thu"""
    M='#a04a36'; R_='#8a2a1c'; s.cell('cua',5,8,cua_ban(4,'#8a2a1c','#661c12','#a8442c'),8); s.cell('song',20,3,song,6)
    g=s.ground('co','#659a42'); g.paint(('r',-56,-50,56,30),'gach','#b9866c',12,edge='#a09280'); g.paint(('r',-8,28,8,62),'gach','#c69478',10); g.paint(('r',-78,34,-14,56),'co','#7aae4a')
    with s.at(0,0,-19):
        s.loft('datho',s.rect(94,50),[(.8,0),(.8,1),(0,1.6),(0,6)],'#a59d90',sub=8,cap=True,capm='gach',capc='#c08d70'); [s.stairs('da',x,0,6,34,25,w,7,'#cfc6b6',cheek=1.6,cc='#b0a898') for x,w in((0,14),(-28,8),(28,8))]
        for sg in(-1,1): s.tube('da',[(sg*4.2,6.6,25),(sg*4.2,5.2,28),(sg*4.2,3.,31),(sg*4.2,1.8,33.6),(sg*4.2,3,35)],[1.1,1.,1.,1.1,.8],'#b8b0a2',6); s.silh if 0 else s.lathe('da',[(0,0),(1.4,.8),(1.5,2),(.8,3),(0,3.4)],sg*4.2,2.2,34.6,8,'#b8b0a2')
        for k,(z,hh) in enumerate(((12,0),(-12,0))): # hai nep truoc sau, noi bang nep giua: mat bang chu Cong
            with s.at(0,6,z):
                s.box('go',0,0,0,76,12,12,R_,sub=10,top=False); [s.col('son',-40+i*80/9,0,b*8.4,1.05,12.4,'#8f2c1e',9,'#b9b0a2') for i in range(10) for b in((1,) if k==0 else (-1,))]
                r=0 if k==0 else 180
                with s.at(0,0,0,r): [s.pic('cua',-38+(i+.5)*76/9,0,6.1,7.6,11.4) for i in range(9)]
                s.box('son',0,11.4,0,82,1.2,18,'#7a2418',sub=12,bot=True); mainho(s,0,12.2,0,90,27,14,M,noc=66,r=1.2,lift=3.6,mid='nguyet' if k==0 else 0,m='ngoi',bo='#cdbfa6',sub=7.5,nv=4,nu0=3)
        with s.at(0,6,0): s.box('go',0,0,0,40,12,14,R_,sub=10,top=False)
    # nha bia Vinh Lang
    with s.at(54,0,40): s.box('da',0,0,0,15,1.6,15,'#b0a898',sub=9,topm='gach',topc='#c08d70'); [s.col('go',a*5.6,1.6,b*5.6,.7,10,'#7a3a24',7) for a in(-1,1) for b in(-1,1)]; s.blob('da',0,3.,.4,3.6,'#8f8a80',2,.5,2,.06); s.blob('da',0,3.6,4.2,1.1,'#8f8a80',3,.8,1,.05); s.box('da',0,4,-.2,5,6.6,1.2,'#6f6d68',sub=9); s.lathe_x if 0 else s.silh('da',[(-2.5,0),(-2.3,1.2),(0,2),(2.3,1.2),(2.5,0)],'#6f6d68',1.2) if 0 else None; mainho(s,0,11.6,0,20,20,8,M,noc=3,r=.7,lift=2.4,mid=0,m='ngoi',bo='#cdbfa6',sub=6,nv=3)
    for sg in(-1,1): s.hedge(sg*12,34,sg*12,58,2.4,2.4)
    with s.env():
        with s.at(-44,0,42): # cay da co thu nhieu re
            [s.tube('go',[(2.6*math.cos(a),0,2.6*math.sin(a)),(1.8*math.cos(a+.3),8,1.8*math.sin(a+.3)),(4*math.cos(a),19,4*math.sin(a))],[.9,.7,.5],'#8a7a66',5,cap=False) for a in np.arange(0,6.28,.9)]; s.lathe('go',[(2.6,0),(1.8,6),(1.8,16)],0,0,0,8,'#7a6a58')
            [s.crown(x,y,z,R,c,'la',18,seed=i,sq=.75,core=.72) for i,(x,y,z,R,c) in enumerate(((0,28,0,13,'#4a7a33'),(-10,23,3,9,'#578a3a'),(10,24,-3,9.6,'#649a40'),(2,23,9,8.4,'#4f8035')))]
        canh(s,[(-66,-44,1.25),(-30,-55,1.1),(30,-55,1.1),(66,-46,1.25),(-68,4,1.1),(68,6,1.1),(26,48,.8)],35,14,tr=1.7); [s.pot(sg*22,28,1.2,0,seed=sg+3) for sg in(-1,1)]; s.flag(-20,0,26,24,8)
def tuyen_quang_l1(s):
    """Thanh nha Mac: cong thanh da ong va gach vo vom ban nguyet giua vong xoay, day leo va cay moc tren tuong, hang rao sat, xe may"""
    G='#a5764e'; g=s.ground('nhua','#8d8f92'); g.lines([[(-78,57),(78,57)],[(-78,-56),(78,-56)]],.7,'#e8e4d4'); g.paint(('c',0,0,64,.64),'co','#6fa045',edge='#d9d4c8',ew=1.6); g.paint(('r',-9,-41,9,41),'gach','#b98a6e',11)
    g.paint(('e',0,0,66,43),'lat','#d5cfc2') if 0 else None
    with s.at(0,.2,0):
        s.wall('datho',34,25,14,[dict(x=0,w=13,h=17,k='vom',t=12,trim=(1.6,.45,'#9a5f42'),rc='#7a563c')],G,sub=7); s.box('gach',0,25,0,35,1.6,15,'#a8694a',sub=8); [s.box('gach',-16+i*4,26.6,b*6.6,2.2,1.6+(i*7%3)*.4,1.8,'#a0654a',sub=8) for i in range(9) if i not in(3,6) for b in(-1,1)]; [s.box('vua',0,20.6,z,8,2.8,.4,'#d9cdb6',sub=10) for z in(7.2,-7.2)]
        for sg in(-1,1):
            r=np.random.default_rng(3+sg); x=sg*17
            for k in range(4): w=7.4; h=(18,16.4,14.6,11)[k]; s.box('datho' if k%2 else 'gach',x+sg*(w/2),0,0,w,h+r.uniform(-.8,.8),10-k*.4,hx(G)*r.uniform(.88,1.06),sub=7,topc='#7d8a50',topm='co'); x+=sg*w
            s.box('datho',x+sg*3,0,1,6,5,8,hx(G)*.9,sub=7,topm='co',topc='#7d8a50'); [s.rock(x+sg*(5+i*3),(-1)**i*3,1.8-i*.3,0,'#9a7552',seed=i) for i in range(3)]
    # hang rao sat thap quanh vong xoay
    a=np.linspace(0,2*pi,49)[:-1]; [s.box('son',61*math.cos(t),0,39*math.sin(t),.7,3.4,.7,'#3d6a9a') for t in a if abs(61*math.cos(t))>10]; 
    for sg in(-1,1):
        t=np.linspace(-pi/2+.17,pi/2-.17,19); P=np.stack([sg*61*np.cos(t),t*0+3,39*np.sin(t)],1); s.tube('son',P,.28,'#4f82b5',4)
    with s.env():
        r=s.r
        for i in range(26): sg=(-1)**i; x=sg*r.uniform(18,46); h=18-abs(x)*.12+1; z=r.choice([-5.6,5.6]); s.crown(x,h-r.uniform(0,9),z,3.2,('#4f8035','#649a40','#578a3a')[i%3],'lanho',8,seed=i,sq=.9,core=.6)
        [s.crown(x,h,z,R,c,'la',12,seed=i,sq=.8,core=.7) for i,(x,h,z,R,c) in enumerate(((-26,24,0,8,'#4f8035'),(24,23,1,7.4,'#578a3a'),(-38,20,0,6.4,'#649a40'),(37,19,0,6,'#4f8035')))]; [s.tube('go',[(x,h-10,0),(x+1,h-2,0)],[.7,.5],'#6b4c33',5) for x,h in((-26,24),(24,23),(-38,20),(37,19))]
        [s.lamp(sg*70,z,22,two=False) for sg,z in((-1,50),(1,-50))]
        for x,z,rr,c in((-50,50,0,'#c0392b'),(-36,50,0,'#2f5f9a'),(44,-49,180,'#e8e4da'),(56,50,0,'#2f7f6a')): xemay(s,x,z,rr,c)
        canh(s,[(-70,-54,.8),(70,54,.8),(-72,-34,.7) if 0 else (-70,-40,.7),(71,38,.7)],27,11)
def xemay(s,x,z,r=0,c='#c0392b',nguoi=True):
    """xe may nho, dau xe huong +X"""
    with s.at(x,.1,z,r):
        for u in(-2.1,2.1):
            with s.at(u,1.1,0): s.lathe_z(1.1,.5) if hasattr(s,'lathe_z') else [s.tube('tron',[(1.05*math.cos(t),1.05*math.sin(t),0) for t in np.linspace(0,2*pi,11)],.28,'#22252a',4,cap=False)]
        s.box('son',-.6,1.5,0,3,1,1,c,sub=9); s.box('son',1.6,1.2,0,.8,2.4,.9,c); s.bar('son',(1.7,3.6,-.9),(1.7,3.6,.9),.25,'#3a3d42'); s.box('tron',-.7,2.5,0,2.4,.4,.9,'#22252a')
        if nguoi: s.box('tron',-.5,2.9,0,1.1,2.2,1.4,'#3f6f9a',taper=.1); s.lathe('tron',[(0,0),(.6,.3),(.7,.9),(.4,1.5),(0,1.7)],-.5,5.1,0,8,'#e8e4da'); [s.bar('tron',(-.2,4.6,b*.7),(1.6,3.8,b*.7),.35,'#3f6f9a') for b in(-1,1)]; [s.bar('tron',(-.4,3,b*.6),(.9,1.6,b*.7),.45,'#2f3540') for b in(-1,1)]
def tuyen_quang_l2(s):
    """Dinh vua Meo ho Vuong: ba day nha go hai tang mai ngoi mang xam quanh san da, tuong da bao, nui da tai meo va cay sa moc"""
    M='#5f5d5a'; G='#7a4a30'; s.cell('vach',12,8,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#4a2a1a')]+[d.rectangle((W*(i+.06)/6,H*.04,W*(i+.94)/6,H*.96),fill=('#8a5436','#7a4a2e','#935c3c')[i%3]) for i in range(6)]+[d.rectangle((W*(i+.2)/6,H*.12,W*(i+.8)/6,H*.42),fill='#3a2216') for i in(1,4)]+[d.line((W*(i+.2)/6,H*(.16+.06*j),W*(i+.8)/6,H*(.16+.06*j)),fill='#a87048',width=2) for i in(1,4) for j in range(5)],9)
    s.cell('vachcua',12,8,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#4a2a1a')]+[d.rectangle((W*(i+.06)/6,H*.04,W*(i+.94)/6,H*.96),fill=('#8a5436','#7a4a2e','#935c3c')[i%3]) for i in range(6)]+[d.rectangle((W*2.1/6,H*.08,W*3.9/6,H),fill='#1d120c'),d.rectangle((W*2.1/6,H*.08,W*2.6/6,H),fill='#8f5a3a')],9)
    def H0(X,Z): return 7.*np.clip((20-Z)/14,0,1)+3*np.clip((-46-Z)/14,0,1)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#7a9a48')*(1-np.clip(sl-.15,0,.8)[...,None])+hx('#9a9482')*np.clip(sl-.15,0,.8)[...,None],24,20,m='co',skirt='#84765c')
    y=7.; s.box('datho',0,3,-10,102,4.4,60,'#a29c8e',sub=8,topm='lat',topc='#b9b2a2'); y=7.4
    def day(L,d,h1=8.6,h2=7.2,hm=6.,cau=False,mt=1,lancan=True):
        n=max(2,round(L/12)); s.box('datho',0,0,0,L+2,2.2,d+4,'#8f897c',sub=8); s.box('go',0,2.2,0,L,h1+h2,d,'#5f3a26',sub=10,top=False)
        for sg,r in((1,0),(-1,180)):
            with s.at(0,2.2,0,r):
                for i in range(n): x=-L/2+(i+.5)*L/n; s.pic('vachcua' if (i==n//2 and sg==mt) else 'vach',x,.1,d/2+.1,L/n*.98,h1-1.4); s.pic('vach',x,h1+.3,d/2+.1,L/n*.98,h2-1)
        for sg in(-1,1):
            with s.at(sg*(L/2+.1),2.2,0,90*sg): s.pic('vach',0,.1,0,d*.97,h1-1.4); s.pic('vach',0,h1+.3,0,d*.97,h2-1)
        # mai hien giua hai tang + mai chinh hai doc
        for sg in(-1,1) if lancan else (mt,):
            z0=sg*d/2; z1=sg*(d/2+4.2); q=[(-L/2-1,2.2+h1+.6,z0),(L/2+1,2.2+h1+.6,z0),(L/2+1,2.2+h1-1.8,z1),(-L/2-1,2.2+h1-1.8,z1)]; a,b,c_,e=[A(v) for v in q]; s.grid('ngoiong',np.stack([np.stack([e,c_]),np.stack([a,b])]),M,A([[[0,0],[L,0]],[[0,-4.8],[L,-4.8]]]),flip=sg<0); s.grid('go',np.stack([np.stack([e,c_]),np.stack([a,b])])-A([0,.5,0]),'#3f281a',flip=sg>0); s.box('ngoiong',0,2.2+h1-2.4,z1,L+2,.7,.5,'#4a4846')
            [s.col('go',-L/2+i*L/n,2.2,sg*(d/2+3.4),.42,h1-1.8,G,5) for i in range(n+1)]
        with s.at(0,0,0,90): maihoi(s,d+8,L+7,2.2+h1+h2-.8,hm,M,m='ngoiong',bo='#8a867c',cong=1.12,n=5,hoi='#6a4229',bor=.55,nz=3,vuon=.9,ht='go')
        s.ridge(L+6,2.2+h1+h2-.8+hm+.2,0,'#8a867c',r=.7,cong=1.,ends=None,mid=None) if 0 else s.box('vuacu',0,2.2+h1+h2-1+hm,0,L+6,1,1.2,'#8a867c')
    with s.at(0,y,-28): day(64,14)
    with s.at(-36,y,-3,90): day(30,12,7.6,6.4,5.4)
    with s.at(36,y,-3,-90): day(30,12,7.6,6.4,5.4)
    with s.at(0,y,14): s.box('datho',0,0,0,58,2,11,'#8f897c',sub=8); s.box('go',0,2,0,48,7.4,8,'#5f3a26',top=False); [s.pic('vachcua' if i==2 else 'vach',-19.2+i*9.6,2.1,4.1,9.4,7) for i in range(5)]; [s.pic('vach',-19.2+i*9.6,2.1,-4.1,9.4,7,r=180) for i in range(5)]
    with s.at(0,y,14,90): maihoi(s,15,56,8.6,5.4,M,m='ngoiong',bo='#8a867c',cong=1.12,n=4,hoi='#6a4229',bor=.5,nz=3,vuon=.8,ht='go')
    s.stairs('da',0,0,9.4,34,20,11,12,'#b0a998',cheek=2,cc='#8f897c',cm='datho')
    # tuong da bao
    q=[(-52,20),(-12,20)]; [s.box('datho',sg*31,0,21.4,40,9.6,3,'#98917f',sub=7) for sg in(-1,1)]
    with s.env():
        for i,(x,z,R,h) in enumerate(((-56,-52,16,46),(-22,-56,13,34),(18,-55,14,40),(54,-52,17,50))): s.karst(x,z,R,h,seed=i+3,y=3,k=.55,xanh='#5f8a45',da='#a5a396',tufts=4)
        for i,(x,z,h) in enumerate(((-64,-14,34),(-62,8,32),(64,-14,34),(63,10,30),(-46,36,28),(46,38,28),(-66,34,26),(66,40,26))): s.pine(x,z,h,6.6,'#3f6f45',seed=i,y=max(0,float(cao(x,z))-1),tiers=5)
        r=s.r; [s.bush(sg*r.uniform(10,70),r.uniform(42,57),2.4,('#d58ab5','#c46aa0','#e8b8d0','#7a9a48')[i%4],seed=i+sg) for sg in(-1,1) for i in range(7)]; [s.rock(sg*r.uniform(12,70),r.uniform(36,58),r.uniform(1.6,3),0,'#8d8a80',seed=i+20) for sg in(-1,1) for i in range(3)]
def tuyen_quang_l3(s):
    """Dinh Tan Trao va lan Na Nua: dinh nha san go mai la co doc xoe rong, loi da buoc; lan nho mai la giua rung tre nua, suoi"""
    s.cell('phen',6,7,phen(),9); s.cell('cuatre',6,7,lambda d,W,H:[phen('#b08a50','#6a4a28')(d,W,H),d.rectangle((W*.2,H*.05,W*.8,H),fill='#2a1d12')],9); s.cell('song',20,3,song,6)
    def H0(X,Z): return 9.*np.clip((X-26)/18,0,1)*np.clip((12-Z)/18,0,1)+5*np.clip((-44-Z)/16,0,1)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#6fa540')*(1-np.clip(Y/22,0,.4)[...,None])+hx('#4a7a35')*np.clip(Y/22,0,.4)[...,None],26,20,m='co',skirt='#8a7355'); C='#6d4a30'; M='#9a7f55'
    with s.at(-24,0,-14): # dinh
        s.loft('datho',s.rect(66,44,6),[(.6,0),(.6,.8),(0,1.4)],'#b0a184',sub=8,cap=True,capm='dat' if 0 else 'gach',capc='#b89a78')
        [s.col('go',x,1.4,z,1.1,14 if abs(z)<9 else 9.4,C,8,'#a39a8a') for x in(-24,-12,0,12,24) for z in(-14,-6,6,14)]; s.box('go',0,5.4,0,52,1.2,32,'#8a6440',sub=9,bot=True); s.rail([(-25,15),(-5,15)],6.6,3,'#8a6440',cell='contien',post='#7a5636',every=10,knob=False,pw=.9,pm='go'); s.rail([(5,15),(25,15),(25,-15),(-25,-15),(-25,15)],6.6,3,'#8a6440',cell='contien',post='#7a5636',every=13,knob=False,pw=.9,pm='go'); s.stairs('go',0,1.4,6.6,21,16,8,4,'#8a6440')
        s.box('go',0,6.6,-6,24,7,10,'#7a4a30',sub=9,top=False); s.roof(s.rect(74,52,7),s.rect(30,.9,.2),9.6,20,M,m='tranh',lift=.8,cong=1.12,sub=6,nv=5,hip=hx(M)*.92,hipr=1.1,day=2.2,soffit='#5f4a30',dao=False,nu0=3); s.tube('tranh',[(-16.6,30.4,0),(0,29.6,0),(16.6,30.4,0)],[1.7,1.5,1.7],hx(M)*.85,6); [s.bar('go',(x,30.8,0),(x+1,22,sg*10.4),.45,'#a88a54') for x in(-12,-4,4,12) for sg in(-1,1)]
    # loi da buoc uon cong
    P=A([(-24,12),(-22,20),(-16,28),(-6,34),(6,40),(16,48),(20,58)],float)
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); n=max(1,round(L/5.4)); rr=math.degrees(math.atan2((b-a)[0],(b-a)[1]))
        for i in range(n):
            c=a+(b-a)*(i+.5)/n
            with s.at(c[0],0,c[1],rr): s.box('da',0,0,0,8.4,.7,3.4,'#cdc4b2',sub=10)
    # lan Na Nua
    with s.at(50,8.6,-20,-28):
        y=4.6; [s.col('go',x,-2,z,.45,y+2.6,'#8a8a50',6) for x in(-9,-3,3,9) for z in(-5,5)]; s.box('go',0,y-.4,0,21,.8,12.6,'#a88a5a',sub=9,bot=True); s.box('go',-2,y,-1,16,7.4,9,'#8a6a44',top=False,sub=9)
        [s.pic('cuatre' if i==2 else 'phen',-10+(i+.5)*5.33,y+.1,3.6,5.2,7) for i in range(3)]; [s.pic('phen',-10+(i+.5)*5.33,y+.1,-5.6,5.2,7,r=180) for i in range(3)]; [s.pic('phen',-2+sg*8.1,y+.1,-1,8.8,7,r=90*sg) for sg in(-1,1)]
        with s.at(0,0,0,90): maihoi(s,20,27,y+5.4,8.4,M,m='tranh',bo=hx(M)*.85,cong=1.05,n=4,hoi='#8a6a44',bor=.8,day=1.6,nz=3,ht='go')
        for i in range(4): s.box('go',5,(i+.4)*1.1,10-i*1.1,4,.5,1,'#9a7a4a')
        [s.bar('go',(5+u,0,10.6),(5+u,y,6.2),.4,'#8a6a40') for u in(-2,2)]
    s.rock(34,12,4,0,'#8f8b82',seed=3); s.rock(40,16,2.6,0,'#9a958a',seed=4); s.rock(66,0,3.6,4,'#8f8b82',seed=5)
    with s.env():
        r=s.r
        for i in range(16): # khom tre nua
            a,b=((34,-50),(64,-46),(70,-14),(28,-30))[i%4]; x=a+r.uniform(-5,5); z=b+r.uniform(-4,4); y=max(0,float(cao(x,z))-1); hh=r.uniform(24,32); dx=r.uniform(-4,4); s.tube('go',[(x,y,z),(x+dx*.3,y+hh*.6,z),(x+dx,y+hh,z+1)],[.45,.4,.12],'#8aa04c',4,cap=False); s.crown(x+dx*.6,y+hh*.8,z,4,('#7aa845','#8db858')[i%2],'lathong',6,seed=i,sq=1.15,core=0)
        canh(s,[(-66,-44,1.35),(-68,6,1.2),(-34,-54,1.1),(4,-54,1.1),(-60,42,1.),(62,38,1.),(40,50,.7)],35,15,tr=1.7); [s.bush(-50+i*8,50,2.6,('#d9507a','#6a9c42','#f0b43a')[i%3],seed=i) for i in range(6)]; s.flag(-2,0,18,20,7.6)
def lang_son_l1(s):
    """Den Ky Cung va cau Ky Cung: den vang nhat hai lau chuong trong ben bo song, cau gian thep xam bac qua song Ky Cung, ke da bac thang"""
    V='#ecd6a0'; M='#7a5a48'; s.cell('hoa',10,8,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#ecd6a0'),d.rectangle((W*.03,H*.04,W*.97,H*.96),outline='#b8402c',width=int(W*.02)),d.line((W*.1,H*.85,W*.45,H*.55,W*.85,H*.25),fill='#6a3a24',width=int(W*.03)),d.line((W*.45,H*.55,W*.3,H*.25),fill='#6a3a24',width=int(W*.02))]+[d.ellipse((W*x-W*.05,H*y-H*.06,W*x+W*.05,H*y+H*.06),fill='#c8402f') for x,y in((.3,.25),(.52,.42),(.66,.5),(.85,.25),(.7,.28),(.22,.66),(.4,.38))],9)
    s.cell('bien1',16,2.6,bien('ĐỀN KỲ CÙNG','#a01c18','#ffd86a'),12); s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8); s.cell('doi',2,12,cau_doi('#f2ead2','#a02a20',8,4,'#b8402c'),8)
    def H0(X,Z): d=np.abs(Z-24+X*.05); return -2.4+6.6*np.clip((d-13)/6,0,1)+.4*np.sin(X*.1)*np.clip((d-20)/10,0,1)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#6fa045')*(1-np.clip(sl-.3,0,.8)[...,None])+hx('#a59c86')*np.clip(sl-.3,0,.8)[...,None],22,30,m='co',skirt='#84765c')
    X=np.linspace(-78,78,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.2,24-X*.05+k],1) for k in(18,6,-6,-18)],1),'#a88a5c',ao=.8); s.quad('tron',(-78,-2.4,44),(-78,-2.4,12),(-78,.2,12),(-78,.2,44),'#8a7048',ao=.4) if 0 else None
    # san den + den
    s.box('datho',-26,1,-24,92,4,46,'#b0a794',sub=8,topm='gach',topc='#c08d70'); y=5.
    with s.at(-30,y,-34):
        s.box('vua',0,0,0,58,12,22,V,sub=9,top=False); s.wall('vua',30,12,2,[],V) if 0 else None
        with s.at(0,0,13.4): s.wall('vua',30,12.4,2.6,[dict(x=(i-1)*9.4,w=6.8,h=8,k='vom',t=2.4,trim=(.7,.4,'#b8402c'),f=('at','#ffffff','cua')) for i in range(3)],V,sub=9,back=False); [s.pic('doi',(i-1.5)*9.4,.8,.12,1.7,9) for i in range(4)]; s.pic('bien1',0,9.4,.5,15,2.4)
        s.silh('vua',[(-15,0),(-13,2),(-9,1.4),(-6,3.4),(-3,2.6),(0,6),(3,2.6),(6,3.4),(9,1.4),(13,2),(15,0)],'#cbb98a',1.2) if 0 else None
        with s.at(0,12.4,12.6): s.silh('vua',[(-15,0),(-13,2),(-9,1.4),(-6,3.4),(-3,2.6),(0,6),(3,2.6),(6,3.4),(9,1.4),(13,2),(15,0)],'#b9ab88',1.2)
        for sg in(-1,1): # hai lau chuong trong
            with s.at(sg*21.4,0,9.6):
                s.box('vua',0,0,0,12.6,24,11,V,sub=9,top=False); s.pic('hoa',0,11.6,5.6,11.4,6.4); s.box('son',0,2,5.56,4.4,5.4,.3,'#8a2a1c'); s.box('vua',0,10.4,0,13.6,.9,12,'#c9a868'); s.box('vua',0,18.6,0,13.6,.9,12,'#c9a868')
                for a,b,r in((0,5.6,0),(6.4*sg,0,90*sg)): 
                    with s.at(a,21,b,r): s.lathe_x if 0 else s.tube('vua',[(1.7*math.cos(t),1.7*math.sin(t),0) for t in np.linspace(0,2*pi,13)],.3,'#b8402c',4,cap=False); s.poly if 0 else s.box('tron',0,-1.3,-.12,2.5,2.6,.2,'#2a221c')
                mainho(s,0,24,0,19,17,5,M,noc=7,r=.6,lift=2.6,mid=0,m='ngoiong',bo='#cbb98a',sub=5,nv=3)
        mainho(s,0,11.8,-3,64,24,8.4,M,noc=44,r=.9,lift=2.2,mid=0,m='ngoi',bo='#cbb98a',sub=8,nv=3)
    with s.at(-30,y,-10): s.lathe('datho',[(1.4,0),(1.2,1),(3.2,2.2),(3.8,4.4),(3.6,5.4),(3.,5)],0,0,0,12,'#a59d8f'); [s.tube('datho',[(sg*3.4,4,0),(sg*5.2,5,0),(sg*5.4,7,0),(sg*4.2,7.8,0)],[.8,.8,.7,.4],'#a59d8f',5) for sg in(-1,1)]
    s.stairs('datho',-30,.2,5,9,-1.4,12,6,'#a89f8c',cheek=1.6,cc='#9a917f') 
    # cau gian thep
    with s.at(42,0,16,90):
        L=92.; yb=9.; s.box('nhua',0,yb,0,L,1.4,13,'#8f9194',sub=12,topm='nhua',topc='#6f7276',bot=True); [s.box('vua',x,yb+1.4,z,L,1.,1.6,'#cfc9bb') for x in(0,) for z in(-5.6,5.6)]
        for z in(-7,7):
            s.bar('son',(-L/2,yb+.8,z),(L/2,yb+.8,z),1.3,'#7f8a90'); n=8; w=6.4
            for i in range(n): 
                x0=-n*w/2+i*w; s.bar('son',(x0,yb+1.4,z),(x0+w/2,yb+8,z),.62,'#8f9aa0'); s.bar('son',(x0+w/2,yb+8,z),(x0+w,yb+1.4,z),.62,'#8f9aa0'); s.bar('son',(x0+w/2,yb+1.4,z),(x0+w/2,yb+8,z),.42,'#7f8a90')
            s.bar('son',(-n*w/2+w/2,yb+8,z),(n*w/2-w/2,yb+8,z),1.1,'#8f9aa0'); [s.bar('son',(sg*n*w/2,yb+3.4,z),(sg*L/2,yb+3.4,z),.35,'#8f9aa0') for sg in(-1,1)]
        for x in(-22,4): s.loft('vua',s.rect(3,12,1),[(1.2,-4),(1.2,-1),(0,0),(0,6.4),(.9,7.4),(.9,yb)],'#b5afa2',x,0,0,sub=8)
        [s.box('datho',sg*(L/2-3),-1,0,8,yb+.9,16,'#a39b8a',sub=8) for sg in(-1,1)]; [s.flag(x,yb+8,7,7,4.6) for x in(-16,0,16)]; [xemay(s,x,z,r,c) if 0 else None for x,z,r,c in()]
        for x,z,rr,c in((-26,2.4,0,'#c0392b'),(12,-2.4,180,'#2f5f9a')):
            with s.at(0,yb+1.3,0): xemay(s,x,z,rr,c)
    with s.env():
        T=((-68,-50,1.15),(10,-50,1.05),(68,-40,1.05),(-68,54,1.),(-30,55,.95),(8,55,.95),(70,52,.85),(66,-14,.8),(-72,-8,.8))
        for i,(x,z,q) in enumerate(T): s.tree(x,z,32*q,13*q,('#4f8035','#649a40','#578a3a')[i%3],seed=i,k=2,y=max(0,float(cao(x,z))-.8),tr=1.5)
        [s.pot(-30+sg*x,-12,1.3,y,seed=int(x)+sg) for sg in(-1,1) for x in(10,19)]; s.boat(-18,27,22,6,.1,'#8a5a34',None); s.boat(-52,22,16,-6,.1); s.flag(-30,y,-14,30,9)
def lai_chau_l1(s):
    """Den Vua Le Thai To: den mai do tren dinh doi rung ram ben song Da, bac thang dai, bia, ke bo song, co hoi ngu sac"""
    M='#c4583a'; s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8); s.cell('bien1',15,2.6,bien('ĐỀN VUA LÊ THÁI TỔ','#8a1f18','#ffd86a'),12)
    def H0(X,Z):
        d=np.hypot((X+4)/64,(Z+20)/40); doi=27*np.clip((1.12-d)/.72,0,1)**1.05; nui=30*np.clip((-44-Z+8*np.sin(X*.05+1))/20,0,1)**1.2; bo=np.where(Z>39,-2.4,4.*np.clip((39-Z)/3.,0,1)); H=bo+np.maximum(doi,nui); st=np.interp(Z,[-4,10,16,29,31],[27.5,15,13,3.4,3.4]); k=np.clip((9.5-np.abs(X+4))/3.,0,1)*(Z>-5); H=np.where(k>0,H*(1-k)+np.minimum(H,st)*k,H); return np.where(Z>39,-2.4,H)+np.sin(X*.21+Z*.17)*.4*(Z<36)*(1-k)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#5f9040')*(1-np.clip(sl-1.1,0,.6)[...,None])+hx('#8a8a50')*np.clip(sl-1.1,0,.6)[...,None],38,30,m='co',skirt='#84705a')
    X=np.linspace(-78,78,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.1,X*0+z],1) for z in(62,54,46,38)],1),'#4a9a78',ao=.7); s.box('datho',0,-2,38.4,156,6.2,1.6,'#a39c8a',sub=8); s.box('nhua',0,3.7,33,156,.8,7.6,'#8a8d90',sub=12); [s.box('vua',-72+i*12,4.5,37.6,.9,2.,.9,'#e8e4da') for i in range(13)]
    s.box('datho',-4,24,-20,56,5.2,36,'#a89f8c',sub=8,topm='gach',topc='#c08d70'); y=29.2
    s.rail([(-31,-3),(-12,-3)],y,3.2,'#d8d2c2',cell='contien',post='#d8d2c2',every=9,knob=False,pw=1.3); s.rail([(4,-3),(23,-3)],y,3.2,'#d8d2c2',cell='contien',post='#d8d2c2',every=9,knob=False,pw=1.3)
    with s.at(-4,y,-25): den(s,40,17,9.4,10,M,n=5,noc=25,lift=2.8,r=.9,ye=1.8,hien=4,tw='#ead9b4'); s.pic('bien1',0,9.8,9.2,14,2.5)
    # bac thang dai qua ba chieu nghi
    s.stairs('da',-4,16.,y,10,-3.4,9,13,'#cfc7b6',cheek=1.8,cc='#b0a794'); s.box('da',-4,14,13,13,2.2,7,'#c0b7a4',sub=9); s.stairs('da',-4,4.4,16.,29,16,9,12,'#cfc7b6',cheek=1.8,cc='#b0a794')
    # cong duoi chan
    for sg in(-1,1): s.box('vua',-4+sg*7.6,4,28.6,2.4,11,2.4,'#ead9b4',sub=8); s.lathe('vua',[(1,0),(1.6,1.2),(1.2,2.6),(.3,3.6),(0,4.6)],-4+sg*7.6,15,28.6,8,'#d8c8a0')
    mainho(s,-4,14,28.6,21,7,3.4,M,noc=11,r=.6,lift=1.4,mid=0,sub=6,nv=3,m='ngoi',bo='#cfc4b0')
    with s.env():
        r=s.r; k=0
        for i in range(90):
            x=r.uniform(-72,72); z=r.uniform(-58,27)
            if abs(x+4)<9 and z>-6 or(abs(x+4)<32 and -42<z<2) or k>=34: continue
            k+=1; y0=float(cao(x,z)); s.crown(x,y0+3.4,z,r.uniform(5,7.4),('#3f7030','#4f8035','#5f9040','#6d9c42')[k%4],'la',10,seed=i,sq=.8,core=.8)
        for i,x in enumerate((-60,-46,-32,24,38,52,66)): s.tube('go',[(x,4.4,29),(x+1.2,20,29)],[.35,.25],'#c9a868',5); co_ngu(s,x+1,14,29)
        xemay(s,40,33.6,0,'#c0392b') if 0 else None
        with s.at(0,4.4,0): xemay(s,-52,34,0,'#c0392b'); xemay(s,30,32,180,'#2f5f9a')
        s.boat(-34,51,22,5,.1); s.boat(36,54,18,-8,.1,'#7a4a2c',None)
def co_ngu(s,x,y,z,w=5.4,h=5.4):
    """co hoi vuong ngu sac nhieu vien"""
    for k,c in enumerate(('#c0302a','#e8c23a','#2f8f5a','#2f5f9a','#c0302a')): q=1-k*.2; s.box('nhua',x+w/2,y+h/2-h*q/2,z,w*q,h*q,.3+k*.06,c)
