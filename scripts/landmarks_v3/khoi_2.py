from kit import *
def tuongbao(s,x0,z0,x1,z1,h,col,cap='#c9bfae',t=2.,m='vuacu',n=4,post=None):
    """tuong bao co mu va tru"""
    a,b=A([x0,z0],float),A([x1,z1],float); L=np.linalg.norm(b-a); r=math.degrees(math.atan2(-(b-a)[1],(b-a)[0]))
    with s.at((a+b)[0]/2,0,(a+b)[1]/2,r):
        s.box(m,0,0,0,L,h,t,col,sub=9); s.box('vua',0,h,0,L,.9,t+1.2,cap,sub=16)
        for i in range(n+1): s.box('vua',-L/2+L*i/n,0,0,t+1.4,h+2.2,t+1.4,post or cap,sub=20)
def ninh_binh_l1(s):
    """Thap Pho Minh: be da vuong co cua vom + 13 tang gach, mai hien mong xoe ra, chop nhon; quanh co tuong lung"""
    s.cell('vom',4,6,lambda d,W,H:d.rectangle((0,0,W,H),fill='#1d1a18'),4)
    g=s.ground('co','#6b9546'); g.paint(('r',-36,-42,36,30),'gach','#b9977c',12,edge='#8e8678'); g.paint(('r',-7,30,7,62),'lat','#bdb3a2',11); g.paint(('r',-52,-55,52,-42),'dat','#b79a70',rough=.8)
    Z=-6; D='#aaa59c'
    s.loft('da',s.rect(44,44),[(0,0),(0,2.4),(-1,3)],'#a7a197',0,0,Z,cap=True,capm='lat',capc='#b7ae9f',sub=8)
    # tuong lung thap quanh thap, mo cua truoc
    H0=3.
    for a,b in(((-21,15),(-6,15)),((6,15),(21,15)),((21,15),(21,-27)),((21,-27),(-21,-27)),((-21,-27),(-21,15))):
        a=A(a,float);b=A(b,float); L=np.linalg.norm(b-a); r=math.degrees(math.atan2(-(b-a)[1],(b-a)[0]))
        with s.at((a+b)[0]/2,H0,(a+b)[1]/2,r):
            s.box('vuacu',0,0,0,L,5.,1.6,'#b1aca2',sub=8); s.box('vua',0,5,0,L,.8,2.6,'#c5c0b5',sub=14)
            for sg in(-1,1): s.box('vua',sg*L/2,0,0,2.8,7.2,2.8,'#bdb7ab',sub=20); s.lathe('vua',[(1.3,0),(1.4,.4),(.6,.8),(1.2,1.8),(.8,2.7),(0,3.4)],sg*L/2,7.2,0,8,'#c5c0b5')
    s.stairs('da',0,0,3,24,16,10,3,'#b3aca0')
    # be da: than vuong thu nho, dai sen
    y=3.; w=25.
    s.loft('datho',s.rect(w,w),[(1.6,0),(1.6,1.4),(.6,2.2),(.6,3.0)],D,0,y,Z,sub=8)
    for i in range(4):
        with s.at(0,y+3,Z,i*90):
            with s.at(0,0,w/2): s.wall('datho',w,12.5,2.4,[dict(x=0,w=5.6,h=6.2,f=('at','#ffffff','vom'),trim=(1.1,.8,'#a29d95'),t=2.2)],D,sub=6,back=False,rev='#5a5550')
            for x in(-10.6,10.6): s.box('datho',x,0,w/2+.3,2.6,12.5,1.2,'#9a958d',sub=7)
            for x in(-7,7): s.silh('datho',[(x-1.6,4),(x+1.6,4),(x+1.6,9.4),(x-1.6,9.4)],'#a5a098',.5) if 0 else s.box('datho',x,3.6,w/2+.1,3.4,5.6,.5,'#a5a098',sub=9)
    y+=15.5; s.loft('datho',s.rect(w,w),[(0,0),(1.2,.7),(1.2,1.5),(2.6,2.6),(2.6,3.4),(3.4,4.0)],'#9b968e',0,y,Z,sub=8)
    s.roof(s.rect(w+9.5,w+9.5),s.rect(18,18),y+4.0,2.6,'#8f897f',m='datho',lift=2.6,cong=1.3,sub=4,nv=3,z=Z,hip='#a7a197',hipr=.8,soffit='#7c7770',sofm='datho',day=1.0)
    y+=6.; w=17.6; n=13
    for t in range(n):
        h=6.05-t*.235; hb=h-2.3; c=hx('#c4ad98')*(1+.05*(t%2)); s.loft('gach',s.rect(w,w),[(0,0),(0,hb)],c,0,y,Z,sub=6)
        for i in range(4):
            with s.at(0,y,Z,i*90): s.pic('vom',0,.6,w/2+.12,1.7*(1-t*.03),hb*.62); s.box('vua',0,.6+hb*.62,w/2+.05,2.6*(1-t*.03),.5,.5,'#c9c2b4',sub=20)
        s.loft('vua',s.rect(w,w),[(.25,hb),(.9,hb+.5),(.9,hb+.8),(1.7,hb+1.3)],'#c4bdb0',0,y,Z,sub=8); w2=w*.945
        s.roof(s.rect(w+4.4,w+4.4),s.rect(w2+.3,w2+.3),y+hb+1.3,1.3,'#8a8378',m='ngoi',lift=.9,cong=1.15,sub=5,nv=2,z=Z,hip=None,soffit=None,day=.55); y+=h; w=w2
    s.roof(s.rect(w+2,w+2),s.rect(.6,.6),y-.6,4.6,'#8f897f',m='datho',lift=.5,cong=1.4,sub=4,nv=3,z=Z,soffit=None,day=.4)
    s.lathe('datho',[(1.7,0),(2.2,.9),(1.2,1.9),(2.0,3.4),(1.7,5),(.9,6.4),(1.1,7.2),(.4,9.4),(0,12)],0,y+3.6,Z,10,'#a49e94')
    s.lathe('kim',[(2.0,0),(2.6,.5),(3.0,2.0),(2.4,3.2),(2.7,3.8),(2.2,3.8),(0,3.4)],0,3,22,12,'#8a6a3c')
    with s.env():
        s.tree(-52,-24,46,22,'#4f7f36',seed=2,k=4,tr=2.2); s.tree(54,-28,42,20,'#578a3a',seed=3,k=4,tr=2.); s.tree(-56,30,26,11,'#6a9c42',seed=4); s.cau(-40,-44,46,1); s.cau(40,38,34,2); s.tree(56,28,27,11,'#5e9140',seed=6)
        for i,(x,z) in enumerate(((-28,44),(28,44),(-14,40),(14,40))): s.pot(x,z,1.05,0,seed=i,col='#8f8a80')
        tuongbao(s,-76,58,-12,58,6,'#c3bba9',n=4); tuongbao(s,12,58,76,58,6,'#c3bba9',n=4)
def ninh_binh_l2(s):
    """Bao thap Bai Dinh: bat giac 13 tang, than op da nau do, moi tang mot mai cong, be hai cap co bac len bon phia"""
    s.use=('hoachanh','coto'); s.cell('cua',3,5,cua_kinh('#caa04e','#33241a',2,3,'#5a3d22'),9)
    g=s.ground('co','#6b9a45'); g.paint(('c',0,-2,46),'lat','#cbbfa9',13,edge='#a3978a'); g.paint(('r',-10,40,10,62),'lat','#d2c7b2',12); g.paint(('ring',0,-2,45,47),'bt','#9a8f80')
    Z=-2; da='#c9bfae'; g_='#bd7a58'; mai='#8a6450'
    s.loft('da',s.ngon(37),[(0,0),(0,3.4),(-1,4)],'#b7ac9a',0,0,Z,cap=True,capm='lat',capc='#d0c5b1',sub=9); P=s.ngon(35.2)
    s.loft('da',s.ngon(26),[(0,0),(0,3.2),(-1,3.8)],'#b7ac9a',0,4,Z,cap=True,capm='lat',capc='#d0c5b1',sub=9)
    for i in range(8):
        a,b=A(P[i]),A(P[(i+1)%8]); a=a+A([0,Z]);b=b+A([0,Z]); f=i%2==1
        if i%2==0: s.rail([a,b],4,4.4,da,cell='hoachanh',post='#d8cfbd',pw=1.6,knob=False)
        else:
            m=(a+b)/2; e=nrm(b-a)*5.4; s.rail([a,m-e],4,4.4,da,cell='hoachanh',post='#d8cfbd',pw=1.6,knob=False); s.rail([m+e,b],4,4.4,da,cell='hoachanh',post='#d8cfbd',pw=1.6,knob=False)
    for i in range(4):
        with s.at(0,0,Z,i*90): s.stairs('da',0,0,4,41,33.6,9.6,4,'#c4b9a6',cheek=1.6,cc=da,cm='vua'); s.stairs('da',0,4,7.8,30,23.4,8,4,'#c4b9a6',cheek=1.4,cc=da,cm='vua')
    y=7.8; r=14.4
    for t in range(13):
        h=(10.4 if t==0 else 8.3-t*.22); hb=h-2.0; ap=r*math.cos(pi/8); sd=2*r*math.sin(pi/8)
        s.loft('gach' if t else 'vua',s.ngon(r),[(0,0),(0,hb)],g_ if t else '#b98a6a',0,y,Z,sub=12)
        for i in range(8):
            with s.at(ap*math.sin(i*pi/4),y,Z+ap*math.cos(i*pi/4),i*45):
                s.pic('cua',0,hb*.14 if t else 0,.12,sd*.42,hb*.60); yl=hb*.76 if t else hb*.62; s.quad('vua',(-sd*.28,yl,.16),(sd*.28,yl,.16),(sd*.28,yl+.7,.16),(-sd*.28,yl+.7,.16),da,30); [s.quad('vua',(sg*(sd/2-.35)-.5,0,.14),(sg*(sd/2-.35)+.5,0,.14),(sg*(sd/2-.35)+.5,hb,.14),(sg*(sd/2-.35)-.5,hb,.14),da,30) for sg in(-1,1)]
        V_=s.ngon(r+.1)
        s.loft('vua',s.ngon(r),[(.2,0),(1.0,.5),(1.0,1.0),(2.0,1.7)],da,0,y+hb,Z,sub=14); r2=r*.948
        s.roof(s.ngon(r+(5.0 if t==0 else 3.4)),s.ngon(r2+.2),y+hb+1.5,2.0,mai,m='ngoiong',lift=1.4,cong=1.3,sub=5.5,nv=2,nu0=2,dao=False,z=Z,hip='#cbbfa6',hipr=.42,soffit=None,day=.6,lipc='#8d6a48'); y+=h; r=r2
    s.roof(s.ngon(r+1.4),s.ngon(.4),y-.4,5.4,mai,m='ngoiong',lift=.8,cong=1.5,sub=4,nv=3,z=Z,hip='#cbbfa6',hipr=.4,soffit=None,day=.5)
    s.lathe('kim',[(1.7,0),(1.9,.7),(.9,1.4),(1.5,2.6),(1.5,3.4),(.8,4.4),(1.1,5.4),(.6,6.6),(.8,7.4),(.25,8.8),(0,12)],0,y+4.6,Z,10,'#d9ae4a')
    with s.env():
        for i,(x,z,h) in enumerate(((-62,-42,34),(60,-44,36),(-66,12,28),(66,10,28),(-40,-54,30),(40,-55,30),(-60,44,25),(60,44,25))): s.tree(x,z,h,12.5,('#56893a','#649b40')[i%2],seed=i+3,k=2)
        for i,x in enumerate((-34,-22,22,34)): s.flag(x,54,0,24,8,r=0,ph=i) if 0 else s.flag(x,0,54,24,8,ph=i)
        for x in(-13,13): s.lamp(x,50,13)
        for i,(x,z) in enumerate(((-50,-20),(50,-20),(-30,46),(30,46))): s.bush(x,z,4.4,'#6fa043',seed=i)
def phu_tho_l1(s):
    """Thap Binh Son: dat nung, vuong 4 mat, be giat cap dai sen, 11 tang, tang duoi cham o rong la de, mai xep gach giat cap"""
    D='#c98350'; D2='#b56f40'
    def cham(d,W,H):
        d.rectangle((0,0,W,H),fill='#c4804c'); r=np.random.default_rng(2); a=W/4
        for i in range(4):
            x=(i+.5)*a; d.rectangle((x-a*.44,H*.06,x+a*.44,H*.94),outline='#8d512c',width=int(a*.05)); c=(x,H*.5)
            for k,rr in enumerate((.36,.27,.17,.08)): q=a*rr; d.ellipse((c[0]-q,c[1]-q,c[0]+q,c[1]+q),fill=('#8d512c','#dc9c66','#a5623a','#e0a874')[k])
            for k in range(8): an=k*pi/4; q=a*.22; e=a*.05; X,Y=c[0]+q*math.cos(an),c[1]+q*math.sin(an); d.ellipse((X-e,Y-e,X+e,Y+e),fill='#8d512c')
            for sx in(-1,1):
                for sy in(-1,1): X,Y=c[0]+sx*a*.34,c[1]+sy*H*.36; e=a*.07; d.ellipse((X-e,Y-e,X+e,Y+e),fill='#e0a874')
    s.cell('cham',16,4.4,cham,12)
    def sen(d,W,H):
        d.rectangle((0,0,W,H),fill='#a5623a'); n=8
        for i in range(-1,n+1):
            for off,c in((0,'#d8935c'),(.5,'#c37c4a')):
                x=(i+off+.5)*W/n; q=W/n*.48; d.pieslice((x-q,H*.05,x+q,H*1.9),180,360,fill=c,outline='#8d512c',width=int(q*.12))
    s.cell('sen',16,2.4,sen,12)
    g=s.ground('co','#7ba04c'); g.paint(('c',0,-2,44,.86),'dat','#c79a66',rough=1.2,soft=4); g.paint(('r',-22,-24,22,20),'gach','#c98f66',12,edge='#a88058'); g.paint(('path',[(0,18),(4,40),(-4,62)],13),'dat','#d3a873',rough=.6,soft=1.2)
    Z=-2; y=0.; w=33.
    pr=[(0,0),(0,2.2),(-1.4,2.2),(-1.4,4.0),(-2.8,4.0),(-2.8,5.6),(-4.0,5.6),(-4.0,7.0),(-5.2,7.0),(-5.2,8.2)]; s.loft('gach',s.rect(w,w),pr,D2,0,0,Z,sub=6,cap=True)
    w=21.; y=8.2
    for i in range(4):
        with s.at(0,y,Z,i*90): s.pic('sen',0,0,w/2+1.3,w+2.4,2.6)
    s.loft('vua',s.rect(w,w),[(1.25,0),(1.25,2.6),(0,3.2)],D,0,y,Z,sub=6); y+=3.2
    H=[13.,8.6]+[6.9-.26*i for i in range(10)]
    for t in range(12):
        h=H[t]; big=t<2; ev=2.9 if t<2 else 2.35; hb=h-ev; m='gach' if t>1 else 'vua'; s.loft(m,s.rect(w,w),[(0,0),(0,hb)],hx(D)*(1.04-.02*(t%2)),0,y,Z,sub=5.5)
        for i in range(4):
            with s.at(0,y,Z,i*90):
                if big:
                    k=3 if t==0 else 2
                    for j in range(k): s.pic('cham',0,.5+j*(hb-.6)/k,w/2+.15,w*.84,(hb-.6)/k*.9)
                    for sg in(-1,1): s.box('vua',sg*w*.46,0,w/2+.1,w*.07,hb,.5,D2,sub=7)
                if t>=1:
                    ww=w*.20; hh=hb*.52; s.box('tron',0,hb*.2,w/2-.35,ww,hh,1.,'#2e1a10',sub=9); s.box('vua',0,hb*.2+hh,w/2+.1,ww*1.5,.55,.8,D2,sub=20)
                    for sg in(-1,1): s.box('vua',sg*ww*.62,hb*.2,w/2+.1,ww*.22,hh,.7,D2,sub=20)
        # mai giat cap ra roi vao
        k=5; o=[]; 
        for j in range(k): o+= [(j*.62,j*ev*.11),(j*.62,(j+1)*ev*.11)]
        top=k*ev*.11; o+=[(k*.62,top),(k*.62,top+ev*.13)]; w2=w*(.965 if t>1 else .93)
        for j in range(1,3): o+=[(k*.62*(1-j/3),top+ev*(.13+.12*(j-1))),(k*.62*(1-j/3),top+ev*(.13+.12*j))]
        o+=[(-(w-w2)/2,ev)]; s.loft('vua',s.rect(w,w),o,D2,0,y+hb,Z,sub=9); y+=h; w=w2
    s.loft('vua',s.rect(w,w),[(0,0),(-1.4,1.0),(-1.4,1.9),(-3,2.6)],D2,0,y-.2,Z,sub=9,cap=True)
    with s.env():
        s.tree(-52,-18,54,20,'#6d983c',seed=1,k=4,tr=1.9); s.tree(48,-30,40,20,'#5f8f38',seed=2,k=4,tr=1.9); s.tree(56,24,30,13,'#7aa544',seed=3); s.tree(-56,36,24,11,'#6f9d40',seed=4); s.tree(20,-52,28,12,'#648f3c',seed=5,k=2); s.tree(-26,-52,26,12,'#6c9a40',seed=6,k=2)
        s.box('da',28,0,34,9,1,4,'#a39c90'); s.box('da',28,1,34,7.4,8.4,1.4,'#c3bcae',sub=5); s.rock(-34,28,3,seed=1); s.rock(-38,24,2,seed=2)
        for i,(x,z) in enumerate(((36,48),(-20,48),(-66,2),(66,-6))): s.bush(x,z,3.6,'#7da646',seed=i)
