from mau import *
def ha_noi_l1(s):
    """Chua Mot Cot: dai vuong bang go dat tren mot cot da giua ho sen, he dam chong do, cau thang gach, lan can ho o men xanh"""
    M='#8d5238'; s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8); s.cell('bien1',10,2.4,bien('LIÊN HOA ĐÀI','#8a1f18','#f3cf72'),13); s.cell('men',4,3,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c9bfae'),d.rectangle((W*.12,H*.14,W*.88,H*.86),fill='#3f7f62')]+[d.rectangle((W*(.18+i*.17),H*.24,W*(.26+i*.17),H*.76),fill='#1f4a3a') for i in range(4)],10)
    g=s.ground('co','#5f8f3f'); g.paint(('r',-50,-50,50,46),'gach','#b98a70',11,edge='#9a8f80'); g.paint(('r',-9,44,9,62),'lat','#c9bda8',10); s.sc=1.
    # ho vuong
    q=33.; X=np.linspace(-q,q,9); s.grid('nuoc',np.stack([np.stack([X,X*0+.7,X*0+z-4],1) for z in(q,q/3,-q/3,-q)],1),'#4f7f5a',ao=.8)
    for a,b,w,d in((0,q-3,68,2.4),(0,-q-5,68,2.4),(-q-1,-4,2.4,68),(q+1,-4,2.4,68)): s.box('da',a,0,b,w,2.2,d,'#b5ab9b',sub=9)
    for z,r in((q-3,0),(-q-5,180)):
        with s.at(0,2.2,z,r):
            for i in range(-4,5):
                if r==0 and abs(i)<2: continue
                s.box('vua',i*7.4,0,0,7.4,4.6,1.4,'#d9cfbd',sub=9); s.pic('men',i*7.4,.8,.76,5.8,3); s.box('vua',i*7.4+3.7,0,0,1.5,5.8,2.,'#cfc4b0',sub=12)
            s.box('vua',-33.4,0,0,1.8,5.8,2.,'#cfc4b0')
    for x,r in((q+1,90),(-q-1,-90)):
        with s.at(x,2.2,-4,r):
            for i in range(-4,5): s.box('vua',i*7.4,0,0,7.4,4.6,1.4,'#d9cfbd',sub=9); s.pic('men',i*7.4,.8,.76,5.8,3); s.box('vua',i*7.4+3.7,0,0,1.5,5.8,2.,'#cfc4b0',sub=12)
    # cot da + he dam
    with s.at(0,0,-6):
        s.lathe('datho',[(6.2,.4),(5.6,2),(5.2,10),(5.4,22)],0,0,0,18,'#a8a296'); G='#5a3522'; y=22.
        for a in range(4):
            with s.at(0,0,0,a*90):
                for u in(-6,6): s.box('go',u,y+3,0,1.5,1.7,34,G,sub=9,bot=True)
                for u in(-6,6): t=np.linspace(0,1,6); s.tube('go',np.stack([t*0+u,y-10+13*t**.8,5.+11.6*np.sin(t*pi/2)],1),[1.3,1.25,1.2,1.1,1.,.95],G,seg=5)
                s.box('go',0,y-6,4.9,13.4,1.4,1.4,G,sub=12,bot=True)
        s.box('go',0,y+4.6,0,35,1.2,35,'#6d4228',sub=9,bot=True); y+=5.8
        s.rail([(-16.6,16.6),(-5,16.6)],y,3.6,'#6d4228',cell='contien',knob=False,pm='go',post='#6d4228'); s.rail([(5,16.6),(16.6,16.6),(16.6,-16.6),(-16.6,-16.6),(-16.6,16.6)],y,3.6,'#6d4228',cell='contien',knob=False,pm='go',post='#6d4228')
        s.box('go',0,y,0,22,11,22,'#7a4a30',sub=9,top=False)
        for a in range(4):
            with s.at(0,y,0,a*90): [s.pic('cua',x,0,11.1,6.6,10) for x in(-7.2,0,7.2)]
        [s.col('go',a*11.4,y,b*11.4,.95,12,'#7a3a24',8) for a in(-1,1) for b in(-1,1)]; [s.col('go',a*15.8,y,b*15.8,.8,12.4,'#7a3a24',7) for a in(-1,1) for b in(-1,1)]; s.box('go',0,y+11,0,33.6,1.4,33.6,'#6a3a24',sub=11,bot=True); s.pic('bien1',0,y+8.4,17.2,11,2.8); s.box('go',0,y+8,16.8,12.4,3.6,.6,'#5a1a14')
        mainho(s,0,y+12,0,45,45,17,M,noc=13,r=1.2,lift=5.6,mid='nguyet',m='ngoi',bo='#cfc4b0',sub=5,nv=6)
    # cau thang
    s.stairs('gach',0,2,27.6,46,12,8.6,18,'#b98a70',cheek=2,cc='#c9bfae',cm='vuacu',ch=4)
    with s.env():
        r=s.r
        for i in range(22): x=r.uniform(-30,30); z=r.uniform(-34,26); (s.poly('la',[(x+a,z+b) for a,b in s.ngon(r.uniform(1.6,2.8),8)],.85,'#5f9a48',ao=.2),s.crown(x+1,2.4,z+.6,1.2,('#f29ab6','#f7e3ea')[i%2],'lanho',5,seed=i,sq=1.,core=.6) if i%4==0 else 0) if math.hypot(x,z+6)>9 and not(abs(x)<7 and z>8) else 0
        canh(s,[(-62,-42,1.1),(62,-44,1.15),(-64,-4,.9),(64,2,.9),(-60,42,.8),(62,44,.75),(0,-56,1.)],30,13); [s.pot(sg*x,52,1.1,0,seed=int(x)) for sg in(-1,1) for x in(16,34)]
def ha_noi_l2(s):
    """Khue Van Cac: gac vuong bon tru gach vuong, tang go do co cua tron toa tia, hai tang mai; duong lat, bai co, tuong gach co, gieng Thien Quang phia sau"""
    M='#8a5038'; R_='#9e2f22'; s.cell('song',20,3,song,6); s.cell('bien1',8,2.4,bien('KHUÊ VĂN CÁC','#8a1f18','#f3cf72'),13)
    def sao(d,W,H):
        d.rectangle((0,0,W,H),fill='#8e2a1e'); d.rectangle((W*.03,H*.04,W*.97,H*.96),outline='#d9a23a',width=int(W*.012)); cx,cy=W/2,H*.52; R=H*.40; d.ellipse((cx-R,cy-R,cx+R,cy+R),fill='#d9a23a'); d.ellipse((cx-R*.9,cy-R*.9,cx+R*.9,cy+R*.9),fill='#2a1712')
        for i in range(16): a=i*pi/8; d.line((cx+R*.42*math.cos(a),cy+R*.42*math.sin(a),cx+R*.92*math.cos(a),cy+R*.92*math.sin(a)),fill='#c8452f',width=int(R*.10))
        d.ellipse((cx-R*.44,cy-R*.44,cx+R*.44,cy+R*.44),fill='#c8452f'); d.ellipse((cx-R*.34,cy-R*.34,cx+R*.34,cy+R*.34),fill='#2a1712')
        for sg in(-1,1): x=cx+sg*W*.38; [d.rectangle((x-W*.075+k*W*.03,H*.14,x-W*.062+k*W*.03,H*.88),fill='#5a1a12') for k in range(6)]
    s.cell('sao',22,13,sao,9); s.cell('chu',2,12,cau_doi('#ddd3c0','#5a4a3a',9,4,'#b5a68c'),8)
    g=s.ground('co','#659a42'); g.paint(('r',-8,-20,8,62),'gach','#c08d70',9,edge='#a59a88'); g.paint(('r',-26,-30,26,2),'gach','#b98468',11,edge='#a59a88'); g.paint(('r',-62,16,-16,54),'co','#78ad4c',edge='#5a7d3a',ew=.6); g.paint(('r',16,16,62,54),'co','#78ad4c',edge='#5a7d3a',ew=.6)
    Z=-14.
    with s.at(0,0,Z):
        s.loft('da',s.rect(38,30),[(.8,0),(.8,.8),(0,1.2),(0,3)],'#aea595',sub=8,cap=True,capm='gach',capc='#c08d70'); [s.stairs('da',0,0,3,19.6*sg,15*sg,16,3,'#cfc4b2') if sg>0 else 0 for sg in(1,)]
        for a in(-1,1):
            for b in(-1,1):
                s.box('vua',a*11.6,3,b*8.4,5.6,20,5.6,'#ddd3c0',sub=7); s.box('da',a*11.6,3,b*8.4,6.6,1.6,6.6,'#b5ab9b'); s.box('vua',a*11.6,21.4,b*8.4,6.6,1.6,6.6,'#c9bea9')
                [s.pic('chu',a*11.6+5.7/2*math.sin(k*pi/2)*1.02,6,b*8.4+5.7/2*math.cos(k*pi/2)*1.02,2.6,14,r=k*90) for k in range(4)]
        y=23.; s.box('go',0,y,0,33,1.6,26,'#6d2a1c',sub=9,bot=True); y+=1.6; s.rail([(-15.6,12.2),(15.6,12.2),(15.6,-12.2),(-15.6,-12.2)],y,3.2,R_,closed=True,cell='contien',post=R_,every=11,knob=False,pw=1.1,pm='go')
        s.box('go',0,y,0,25,13,18,R_,sub=9,top=False); [s.pic('sao',a,y+.4,b,w,12,r=r) for a,b,w,r in((0,9.1,23,0),(0,-9.1,23,180),(12.6,0,17,90),(-12.6,0,17,-90))]; [s.col('go',a*12.4,y,b*9,1.,13,'#7a2418',7) for a in(-1,1) for b in(-1,1)]; [s.col('go',a*15,y,b*11.6,.7,13,'#7a2418',7) for a in(-1,1) for b in(-1,1)]
        s.pic('bien1',0,y+13.8,13.3,9,2.4) if 0 else 0; s.box('go',0,y+12.4,0,31,1.2,24.6,'#6d2a1c',sub=12,bot=True)
        s.roof(s.rect(43,35),s.rect(22,14.4),y+13,5.4,M,lift=3.6,cong=1.35,sub=6,nv=4,hip='#cfc4b0',hipr=.8); s.box('go',0,y+17.6,0,21,3.6,13.4,R_,sub=12,top=False); [s.pic('song',a,y+18.4,b,w,2.6,r=r) for a,b,w,r in((0,6.8,20,0),(0,-6.8,20,180),(10.6,0,12.4,90),(-10.6,0,12.4,-90))]; s.pic('bien1',0,y+18.2,6.95,8.4,2.7)
        mainho(s,0,y+20.8,0,34,26,9.4,M,noc=14,r=1.,lift=3.4,mid='nguyet',m='ngoi',bo='#cfc4b0',sub=5.5,nv=4)
    # tuong gach hai ben co cua vom
    for sg in(-1,1):
        with s.at(sg*48,0,Z): s.wall('gach',58,11,2.4,[dict(x=-sg*20,w=6,h=5,k='vom',t=2.4,trim=(.9,.5,'#c9bea9'))],'#b07a5e',sub=7); s.box('ngoi',0,11,-1.2,58.6,1,4.2,'#8a5038',sub=8); s.box('ngoi',0,12,-1.2,58.6,.8,2.4,'#8a5038',sub=8)
    # gieng Thien Quang
    X=np.linspace(-44,44,8); s.grid('nuoc',np.stack([np.stack([X,X*0+.7,X*0+z],1) for z in(-37,-47,-57.4)],1),'#4f8a62',ao=.6); [s.box('da',a,0,b,w,1.8,d,'#b9af9f',sub=10) for a,b,w,d in((0,-36,91,1.8),(0,-58.4,91,1.8),(-45,-47.2,1.8,24),(45,-47.2,1.8,24))]; s.rail([(-45,-36),(45,-36)],1.8,2.6,'#cfc6b6',cell='contien',post='#cfc6b6',every=15,knob=False,pw=1.2)
    with s.env():
        for sg in(-1,1):
            s.hedge(sg*10.6,14,sg*10.6,58,2.4,2.6); s.crown(sg*38,4.6,36,6.4,'#5b8f3d','lanho',14,seed=sg+3,sq=.8,core=.8); s.lathe('go',[(1,0),(.8,2)],sg*38,0,36,6,'#6b4c33'); s.pot(sg*22,8,1.2,0,seed=sg+7); s.lathe('da',[(1.6,0),(1,.8),(.8,3),(1.8,3.6),(1.8,5.2),(2.6,5.8),(.6,7.2),(0,8)],sg*13.6,0,50,8,'#a8a194')
        canh(s,[(-62,44,1.),(62,46,1.),(-64,4,1.15),(64,2,1.2),(-66,-34,1.),(66,-36,1.05),(-34,-2,.8),(34,-3,.8)],36,14,tr=1.5)
def ha_noi_l3(s):
    """Thap Rua va cau The Huc: thap ba tang cua vom reu phong giua ho, cau go do cong dan sang dao co den Ngoc Son"""
    V='#cfc8b8'; R_='#c23628'; M='#8a5038'; s.cell('song',20,3,song,6); s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8)
    bo=lambda X,Z:np.clip(1.1-np.hypot((X+52)/34,(Z+34)/28),-1,1); da=lambda X,Z:1.12-np.hypot((X-34)/27,(Z-14)/22)+.06*np.sin(X*.4)*np.cos(Z*.5)
    s.sea('#4f8060','#8fae7c',lambda X,Z:np.clip(np.maximum(bo(X,Z),da(X,Z))*2.6+.5,0,1)*.8,'#3a6350',nx=22,nz=18)
    s.terrain(lambda X,Z:np.where(da(X,Z)<=0,-1.2,np.clip(da(X,Z)*7,0,1)*2.2),lambda X,Z,Y,sl:hx('#6fa045')*np.ones(X.shape+(1,))*(1-np.clip(sl-.3,0,1)[...,None]*.5),20,18,x0=4,x1=64,z0=-12,z1=40,sides='',m='co')
    s.terrain(lambda X,Z:np.where(bo(X,Z)<=0,-1.2,np.clip(bo(X,Z)*7,0,1)*3.6),lambda X,Z,Y,sl:hx('#659a42')*np.ones(X.shape+(1,))*(1-np.clip(sl-.3,0,1)[...,None]*.5),18,16,x0=-HX,x1=-14,z0=-HZ,z1=0,sides='lb',base=0,m='co',skirt='#84765c')
    # bo ho phia Dinh Tien Hoang: cau The Huc noi vao day, co Thap But
    be_=lambda X,Z:1.16-np.hypot((X-14)/38,(Z-68)/25)+.05*np.sin(X*.33)
    s.terrain(lambda X,Z:np.where(be_(X,Z)<=0,-1.2,np.clip(be_(X,Z)*7,0,1)*3.4),lambda X,Z,Y,sl:hx('#6b9c43')*np.ones(X.shape+(1,))*(1-np.clip(sl-.3,0,1)[...,None]*.5),24,12,x0=-34,x1=62,z0=40,z1=HZ,sides='f',base=0,m='co',skirt='#84765c')
    s.box('lat',13,3.1,57,26,.7,9.8,'#cbbfa8',sub=9)
    with s.at(38,3.2,56):
        s.loft('datho',s.rect(11,9.6),[(.8,0),(0,2.2),(-1.,2.6)],'#8f897c',sub=8,cap=True); y=2.6
        for w_ in(6.2,5.4,4.6,3.8,3.1): s.loft('vuacu',s.rect(w_,w_),[(0,0),(-.2,3.2),(.7,3.7),(.7,4.2),(-.3,4.6)],'#c4bca9',0,y,0,sub=9,cap=True); y+=4.4
        s.lathe('datho',[(.9,0),(1.3,1.6),(1.0,3.2),(0,5.6)],0,y,0,8,'#7f796d')
    # thap Rua
    with s.at(34,1.8,14):
        s.loft('da',s.rect(31,24),[(.8,0),(.8,1),(0,1.6),(0,3)],'#a7a193',sub=8,cap=True); y=3.
        for t,(w,d,h,na,nb) in enumerate(((25,18,14,3,2),(20,14,11.6,3,2),(14.6,10.4,9.,1,1))):
            for a,(W_,dd,n) in enumerate(((w,d,na),(d,w,nb),(w,d,na),(d,w,nb))):
                with s.at((dd/2)*math.sin(a*pi/2),y,(dd/2)*math.cos(a*pi/2),a*90): b=W_/(n+.25); s.wall('vuacu',W_,h,1.6,[dict(x=(i-(n-1)/2)*b,w=b*.52 if n>1 else b*.34,h=h*.42,y=h*.10,k='nhon',t=1.6,trim=(.6,.4,'#e0d9ca'),f=('tron','#2f2c28')) for i in range(n)],hx(V)*(1-.03*t),sub=5,back=False,dau=False)
            s.loft('vuacu',s.rect(w,d),[(0,0),(.7,.5),(.7,1.1),(1.7,1.7),(1.7,2.6),(.6,3.2),(-1.4,3.2)],'#bdb5a3',0,y+h-.6,0,sub=7,cap=True); y+=h+2.4
            if t<2: [s.lathe('vuacu',[(.8,0),(1,.8),(.4,2),(0,2.8)],a*(w/2-.6),y,b*(d/2-.6),6,'#bdb5a3') for a in(-1,1) for b in(-1,1)]
        s.box('vuacu',0,y,0,8.6,6,7,V,sub=6); s.pic('song',0,y+1,3.6,4,3) if 0 else s.lathe_x('tron',0,y+3,3.4,1.5,.3,'#2f2c28',12); s.roof(s.rect(14,12.4),s.rect(5,.2),y+6,4.4,'#7d7466',m='ngoiong',lift=2.4,cong=1.4,sub=4,nv=3,hip='#c9c2b2',hipr=.5,soffit='#8f8778',sofm='vua'); [s.dragon if 0 else s.tube('vuacu',[(sg*2.6,y+10.2,0),(sg*3.6,y+11.4,0),(sg*3.,y+13,0),(sg*1.8,y+13,0)],[.6,.6,.4,.15],'#c9c2b2',5) for sg in(-1,1)]; s.lathe('vuacu',[(.8,0),(.9,1),(.3,2.4),(0,3.4)],0,y+10,0,7,'#c9c2b2')
        for i in range(9): a=i*2.4; s.crown(10*math.cos(a),(i%3)*13+8,8*math.sin(a),1.5,'#6a9440','lanho',5,seed=i,sq=.7,core=.5)
    # den Ngoc Son tren dao nho
    with s.at(-54,3.6,-38,18): den(s,34,15,8.4,8.4,M,n=5,noc=21,lift=2.2,r=.8,hien=3.4)
    # cau The Huc
    n=17; t=np.linspace(0,1,n); a=A([-34.,-20]); b=A([10.,52.5]); P=np.stack([a[0]+(b[0]-a[0])*t,3.6+7.4*np.sin(t*pi)**.9,a[1]+(b[1]-a[1])*t],1); D=nrm(P[-1]-P[0]); Nn=np.cross([0,1,0],D); w=3.6
    s.grid('go',np.stack([P-Nn*w,P+Nn*w],1),'#b5432f',np.stack([np.stack([t*90,t*0],1),np.stack([t*90,t*0+7],1)],1)); lo=np.stack([P+Nn*w,P-Nn*w],1); lo[...,1]-=.8; s.grid('go',lo,'#7a2a1e')
    for sg in(-1,1):
        e=P+Nn*w*sg; d_=e.copy(); d_[:,1]-=.8; s.grid('son',np.stack([d_,e],1),R_,flip=sg>0); [s.tube('son',e+A([0,h,0]),.26,R_,seg=4) for h in(1.6,3.2)]; [s.bar('son',e[i],e[i]+A([0,3.8,0]),.5,'#d84a34') for i in range(0,n,2)]; [s.lathe('den',[(.3,0),(.6,.4),(.6,1),(0,1.4)],e[i][0],e[i][1]+3.8,e[i][2],6,'#ffe0a0',ao=0) for i in range(2,n,4)]
    for i in range(1,n-1,2): [s.box('son',P[i][0]+Nn[0]*w*.8*sg,-1.4,P[i][2]+Nn[2]*w*.8*sg,.9,P[i][1]+.6,.9,'#a8301f',sub=9) for sg in(-1,1)]; s.bar('son',P[i]+Nn*w-A([0,2.6,0]),P[i]-Nn*w-A([0,2.6,0]),.6,'#a8301f')
    s.box('da',12,-1,51,12,3.4,9,'#b5ab9b',sub=9,topm='gach',topc='#c08d70') if 0 else None
    with s.env():
        canh(s,[(-70,-20,.9),(-70,-54,1.1),(-34,-54,1.),(-30,-34,.7)],30,13,y=3.2); s.tree(54,20,17,8,'#5f8f3d',seed=4,k=2,y=1.8); s.tree(16,8,13,6,'#6d9c42',seed=5,k=2,y=1.8)
        [s.poly('la',[(x+a,z+b) for a,b in s.ngon(2.2,8)],.14,'#5f9a48',ao=.2) for x,z in((62,-30),(56,-36),(66,-42),(-60,30),(-66,38),(-60,46),(40,-48))]; s.boat(-44,24,15,30,.1,'#7a4a2c',None); s.boat(40,-34,14,-20,.1,'#7a4a2c')
def ha_tinh_l1(s):
    """Khu luu niem Nguyen Du: nha tho ngoi nau thap, nha bia, cong tam quan nho, vuon cay co thu, ao sen, sach da"""
    M='#96543a'; s.cell('cua',5,8,cua_ban(4,'#5f3a26','#452818','#7d5236'),8); s.cell('bien1',14,2.6,bien('NGUYỄN DU','#6a2418','#f0d28a'),12); s.cell('trang',7,8,bien('Trăm năm\ntrong cõi\nngười ta','#efe9da','#5a4632','#c9b98f',lh=.26),16)
    g=s.ground('co','#6a9a44'); g.paint(('r',-36,-44,36,18),'gach','#c08d70',12,edge='#a59a88'); g.paint(('r',-6,18,6,62),'gach','#cba083',9); g.paint(('r',-30,28,-14,52),'co','#79ad4c'); g.flowers(('r',12,24,34,54),['#e8c84a','#e0607a','#f4f0e4'],.03)
    with s.at(0,0,-28): den(s,56,20,10.5,10.4,M,n=5,noc=40,lift=2.4,r=.9,ye=2.4,hien=5); s.pic('bien1',0,11.2,10.5,13,2.4); s.stairs('da',0,0,2.4,15.5,11.8,12,3,'#cfc4b2')
    with s.at(-44,0,-4,90): den(s,26,13,8,8,M,n=3,noc=17,r=.7,lift=1.6,mid=0,ov=3)
    # nha bia
    with s.at(28,0,4): s.box('da',0,0,0,15,2.4,15,'#b0a899',sub=9,topm='gach',topc='#c08d70'); [s.col('go',a*5.4,2.4,b*5.4,.75,9.4,'#7a4a30',7,'#b9b0a2') for a in(-1,1) for b in(-1,1)]; s.box('da',0,2.4,0,6,1.8,3,'#8f897d'); s.box('da',0,4.2,0,4.4,6.6,1,'#6d6a66',sub=9); mainho(s,0,11.4,0,20,20,7,M,noc=3,r=.7,lift=2.2,mid=0,sub=6,nv=4,m='ngoi',bo='#d8cdb8')
    # trang sach da khac tho
    with s.at(-18,0,22,24): s.box('da',0,0,0,17,2,6,'#a59c8c',sub=9); [s.box('vua',sg*4.1,2,0,8,9,1.4,'#e6dfcf',sub=9) for sg in(-1,1)]; [s.pic('trang',sg*4.1,2.6,.76,7,7.8) for sg in(-1,1)]
    # cong
    for sg in(-1,1): s.box('vua',sg*9.6,0,50,3.2,13,3.2,'#d9cfba',sub=8); s.loft('vua',s.rect(3.2,3.2),[(0,0),(.9,.5),(.9,1.2),(0,1.8)],'#c9bea6',sg*9.6,13,50,cap=True); s.lathe('vua',[(1,0),(1.6,1.2),(1.2,2.6),(.3,3.6),(0,4.6)],sg*9.6,14.8,50,8,'#c9bea6'); tuongbao(s,*( (-74,50,-11.4,50) if sg<0 else (11.4,50,74,50)),5,'#d3c8b0',n=5)
    mainho(s,0,11.4,50,24,8,3.6,M,noc=13,r=.6,lift=1.4,mid=0,sub=6,nv=3,m='ngoi',bo='#d8cdb8')
    X=np.linspace(40,72,5); s.grid('nuoc',np.stack([np.stack([X,X*0+.7,X*0+z],1) for z in(40,30,18.6)],1),'#5a8f6a',ao=.7); [s.box('da',a,0,b,w,1.7,d,'#b5ab9b',sub=10) for a,b,w,d in((56,40.6,34,1.6),(56,18,34,1.6),(39.4,29.4,1.6,24),(72.6,29.4,1.6,24))]
    with s.env():
        canh(s,[(-62,-36,1.4),(60,-38,1.3),(-60,26,1.),(-66,-8,1.05),(64,-6,1.05),(-34,-54,.95),(36,-55,.95),(24,44,.7)],33,14,tr=1.6); [s.cau(x,z,30,i) for i,(x,z) in enumerate(((-26,12),(14,-8),(48,-20)))]; r=s.r
        [(s.poly('la',[(x+a,z+b) for a,b in s.ngon(2,8)],.85,'#5f9a48',ao=.2),s.crown(x+1,2.3,z,1.2,'#f29ab6','lanho',5,seed=i,sq=1.,core=.6) if i%2 else 0) for i,(x,z) in enumerate([(r.uniform(43,69),r.uniform(21,38)) for _ in range(8)])]
def hue_l3(s):
    """Ngo Mon: nen dai da gach hinh chu U nam cua, lau Ngu Phung chin bo mai ngoi vang va xanh, cau bac qua hao"""
    V='#d9a02c'; X_='#3f7f58'; G='#a8745a'; s.cell('song',20,3,song,6); s.cell('cua',5,8,cua_ban(4,'#8a2a1c','#661c12','#b8482c'),8); s.cell('bien1',10,2.6,bien('NGỌ MÔN','#7c1a16','#ffd86a','#ffd86a'),13); s.cell('hd',10,3,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c9b98f')]+[d.rectangle((W*(i+.1)/5,H*.14,W*(i+.9)/5,H*.86),fill=('#3f7f58','#d9a02c')[i%2]) for i in range(5)]+[d.ellipse((W*(i+.35)/5,H*.32,W*(i+.65)/5,H*.68),fill='#f2e6c2') for i in range(5)],9)
    g=s.ground('co','#6b9846'); g.paint(('r',-78,-62,78,14),'lat','#c9bda8',13); g.paint(('r',-78,46,78,62),'lat','#c5b9a5',12); g.paint(('r',-12,14,12,62),'lat','#d6cab6',11)
    # hao nuoc + ba cau
    for x0,x1 in((-78,-33),(-23,-9),(9,23),(33,78)): X=np.linspace(x0,x1,5); s.grid('nuoc',np.stack([np.stack([X,X*0+.4,X*0+z],1) for z in(43,36,28,20)],1),'#4a8a78',ao=.7)
    [s.box('da',0,0,z,156,1.4,1.6,'#b0a696',sub=12) for z in(19.4,43.6)]
    for x,w in((-28,8),(0,16),(28,8)): s.box('da',x,0,31.5,w,1.9,26,'#c5baa6',sub=10,topm='lat',topc='#d6cab6'); [s.rail([(x+sg*(w/2-.6),44),(x+sg*(w/2-.6),19)] if sg>0 else [(x-w/2+.6,19),(x-w/2+.6,44)],1.9,3,'#d3c8b2',cell='contien',post='#d3c8b2',every=13,pw=1.2,knob=False) for sg in(-1,1)]
    # nen dai chu U
    H=17.
    def dai(x,z,w,d,ops=(),r=0):
        with s.at(x,0,z,r): s.wall('gach',w,H,d,[dict(x=a,w=ww,h=hh,k=k,t=d*.9,trim=(1.,.6,'#cfc4ae'),rc='#6d5a4a',f=('tron','#2a211c')) for a,ww,hh,k in ops],G,sub=7,back=True)
    dai(0,-6,78,28,[(-11,5.6,7.4,'vuong'),(0,7.4,9.4,'vuong'),(11,5.6,7.4,'vuong')]); s.box('lat',0,H-.1,-20,78,.3,28,'#cbb9a0',sub=11)
    for sg in(-1,1):
        s.box('gach',sg*50,0,-9,23,H,46,G,sub=8,topm='lat',topc='#cbb9a0'); s.pic('cuan',0,0,0,1,1) if 0 else 0
        with s.at(sg*38.5,0,4,-90*sg): s.box('tron',0,0,.1,5,9,.3,'#2a211c'); s.box('vua',0,9,.2,7,1,.8,'#cfc4ae'); [s.box('vua',a,0,.2,1,9,.8,'#cfc4ae') for a in(-3,3)]
    # vien lan can hoa men tren nen dai
    for q in([(-61.5,14),(-38.5,14),(-38.5,-6),(38.5,-6),(38.5,14),(61.5,14),(61.5,-32),(39,-32),(39,-34),(-39,-34),(-39,-32),(-61.5,-32)],):
        for a,b in zip(q,q[1:]+q[:1]):
            a,b=A(a),A(b); L=np.linalg.norm(b-a); m=(a+b)/2; rr=math.degrees(math.atan2(-(b-a)[1],(b-a)[0]))
            if L<3: continue
            with s.at(m[0],H,m[1],rr): 
                k=max(1,round(L/11)); s.box('vua',0,0,0,L,3.2,1.2,'#d3c5a6',sub=14); [s.pic('hd',-L/2+(i+.5)*L/k,.4,z,L/k*.94,2.4,r=rz) for i in range(k) for z,rz in((.64,0),)]
    # lau Ngu Phung: giua hai tang mai vang, hai canh va bon lau mai xanh
    y=H+.2; C='#8e2a1e'
    def lau(x,z,w,d,h,hm,M,n,h2=None,q=.7,lift=2.2,noc=None,hm2=None):
        with s.at(x,y,z):
            s.box('go',0,0,0,w-5,h,d-5,'#a5442c',sub=11,top=False); [s.pic('cua',-(w-5)/2+(i+.5)*(w-5)/n,0,(d-5)/2+.1,(w-5)/n*.94,h*.94) for i in range(n)]; [s.col('go',-w/2+.7+i*(w-1.4)/n,0,b*(d/2-.7),.62,h,C,5) for i in range(n+1) for b in(-1,1)]; s.box('go',0,h-1,0,w,1.2,d,C,sub=14,bot=True)
            if h2: s.roof(s.rect(w+5,d+5),s.rect(w*q,d*q*.8),h,hm,M,m='ngoiong',lift=lift,cong=1.3,sub=8,nv=2,nu0=4 if w>30 else 2,hip='#e8dcc0',hipr=.6,day=.6); yy=h+hm; s.box('go',0,yy-.8,0,w*q-1,h2+1,d*q*.8-1,C,sub=12,top=False); s.pic('song',0,yy+.2,d*q*.4-.4,w*q*.94,h2-.4); s.pic('song',0,yy+.2,-d*q*.4+.4,w*q*.94,h2-.4,r=180); mainho(s,0,yy+h2,0,w*q+6,d*q*.8+6,hm2 or hm*1.25,M,noc=noc or w*q-3,r=.8,lift=lift,mid='nguyet' if w>30 else 0,m='ngoiong',bo='#e8dcc0',sub=8,nv=3,nu0=2)
            else: mainho(s,0,h-.1,0,w+5,d+5,hm,M,noc=noc or w-6,r=.65,lift=lift,mid=0,m='ngoiong',bo='#e8dcc0',sub=8,nv=3,nu0=2)
    lau(0,-20,40,18,9,4.4,V,5,3.6,.72,2.6); s.pic('bien1',0,y+13.4+.4,-20+18*.29+3.2 if 0 else -13.6,8,2.6) if 0 else 0
    for sg in(-1,1): lau(sg*29.4,-21,17,13,8,5,X_,3,lift=1.6); lau(sg*50,-21,18,17,8,3.6,X_,3,3.,.66,2.,noc=6); lau(sg*50,-8,11,11,7.2,4,X_,2,lift=1.2,noc=5); lau(sg*50,4.6,18,15,8,3.6,X_,3,3.,.66,2.,noc=6)
    with s.env():
        canh(s,[(-70,-48,.9),(70,-48,.9),(-24,-54,.8),(24,-54,.8),(-70,54,.6),(70,54,.6)],27,12); [s.pot(sg*x,54,1.,0,seed=int(x)) for sg in(-1,1) for x in(20,38)]; s.flag(0,H,-31,14,8) if 0 else 0
        r=s.r; [s.poly('la',[(x+a,z+b) for a,b in s.ngon(2,8)],.52,'#5f9a48',ao=.2) for x,z in[(sg*r.uniform(38,72),r.uniform(23,40)) for sg in(-1,1) for _ in range(6)]]
def hung_yen_l2(s):
    """Den Da Hoa: bon tru bieu nghi mon, hai nha bia nho mai cong, san gach, dai te ngoi nau, song Hong phia truoc"""
    M='#98543c'; V='#c9ccc6'; s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8); s.cell('song',20,3,song,6); s.cell('doi',2,14,cau_doi('#dcdcd2','#3a4a52',9,4,'#9aa5a8'),8); s.cell('bien1',12,2.6,bien('ĐỀN ĐA HÒA','#7c1a16','#f0cf7a'),12)
    g=s.ground('co','#6b9846'); g.paint(('r',-44,-50,44,30),'gach','#c08d70',12,edge='#a59a88'); g.paint(('r',-10,28,10,44),'gach','#cba083',10); s.box('datho',0,0,44.6,156,1.6,1.8,'#a59c8c',sub=12); X=np.linspace(-78,78,12); s.grid('nuoc',np.stack([np.stack([X,X*0+.5,X*0+z],1) for z in(62,54,45.6)],1),'#a8835a',ao=.6)
    with s.at(0,0,-34): den(s,62,22,11,11,M,n=7,noc=44,lift=2.8,r=1.,ye=3.4,hien=5); s.pic('bien1',0,13,12.2 if 0 else 11.4,13,2.6); s.stairs('da',0,0,3.4,18.4,13,18,4,'#cfc4b2',cheek=1.6,cc='#b9b0a2')
    for sg in(-1,1): # nha chuong / nha bia vom
        with s.at(sg*34,0,2):
            s.box('da',0,0,0,17,2.4,17,'#a9a294',sub=8); 
            for a in range(4):
                with s.at(6.4*math.sin(a*pi/2),2.4,6.4*math.cos(a*pi/2),a*90): s.wall('vua',12.8,12,2.4,[dict(x=0,w=5.4,h=6,k='vom',t=2.4,trim=(.7,.4,'#e8e8e0'))],V,sub=8,back=False,dau=False); [s.box('vua',b*5.6,0,.2,1.8,12,.8,'#e0e0d8',sub=9) for b in(-1,1)]
            s.lathe('kim',[(2.4,0),(2.2,.6),(1.8,3),(1.5,4.4),(0,5)],0,6,0,10,'#6f7a5a'); s.loft('vua',s.rect(12.8,12.8),[(0,0),(1,.6),(1,1.4)],'#e0e0d8',0,14.2,0); s.roof(s.rect(19,19),s.rect(9,9),15.4,3.6,'#8f8a7d',m='ngoiong',lift=2.4,cong=1.3,sub=5,nv=3,hip='#dcdcd2',hipr=.55); s.box('vua',0,18.4,0,8,3.4,8,V,sub=10); mainho(s,0,21.2,0,14.4,14.4,5.4,'#8f8a7d',noc=3,r=.6,lift=2.2,mid=0,m='ngoiong',bo='#dcdcd2',sub=5,nv=3)
    for x,h in((-19,21),(-8.6,26),(8.6,26),(19,21)):
        s.loft('da',s.rect(5,5),[(.4,0),(.4,1),(0,1.4),(0,3)],'#a9a294',x,0,30,cap=True); s.box('vua',x,3,30,3.6,h-8,3.6,V,sub=8); s.pic('doi',x,4,31.86,2.6,h-10); s.loft('vua',s.rect(3.6,3.6),[(0,0),(1,.6),(1,1.6),(0,2.2),(0,4.4),(1.1,5),(1.1,5.8),(0,6.4)],'#dcdcd2',x,h-5,30,cap=True); s.lathe('vua',[(1,0),(1.8,1.2),(1.5,2.6),(.4,3.6),(0,5)],x,h+1.4,30,8,'#c9c6ba')
    for sg in(-1,1): tuongbao(s,*((-74,30,-22,30) if sg<0 else (22,30,74,30)),6,'#c9ccc6',n=4)
    with s.env():
        canh(s,[(-22,10,1.25),(22,12,1.2),(-58,-30,1.2),(60,-32,1.2),(-60,14,.95),(60,12,.95),(-30,-56,.9),(32,-57,.9)],34,14,tr=1.7); s.boat(-30,54,20,8,.4); s.boat(36,55,16,-10,.4,'#7a4a2c','cho'); [s.pot(sg*13,-8,1.1,0,seed=sg+4) for sg in(-1,1)]; [s.flag(sg*28,0,36,17,6.4,ph=sg) for sg in(-1,1)]
def hung_yen_l3(s):
    """Gac chuong chua Keo: khung go ba tang muoi hai mai cong, he dau cung con son day dac, tang tret mo cua, nen da"""
    M='#86503a'; G='#6d4229'; s.cell('dc',12,3.4,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#3f2618')]+[d.polygon([(W*(i+.05)/6,H*.04),(W*(i+.95)/6,H*.04),(W*(i+.62)/6,H*.9),(W*(i+.38)/6,H*.9)],fill='#8a5836') for i in range(6)]+[d.rectangle((W*(i+.16)/6,H*(.18+j*.24),W*(i+.84)/6,H*(.27+j*.24)),fill='#a87048') for i in range(6) for j in range(3)],10); s.cell('cua',5,8,cua_ban(4,'#5f3a26','#452818','#7d5236'),8)
    g=s.ground('co','#5f9040'); g.paint(('r',-52,-46,52,40),'gach','#b98a6e',12,edge='#8f8676'); g.paint(('r',-8,38,8,62),'gach','#c79a7e',10); g.paint(('r',-78,-62,78,-50),'co','#52803a')
    Z=-4.
    with s.at(0,0,Z):
        s.loft('da',s.rect(56,48),[(.8,0),(.8,.8),(0,1.2),(0,3.6)],'#a8a092',sub=8,cap=True,capm='gach',capc='#c08d70'); s.stairs('da',0,0,3.6,31,24,14,5,'#cfc4b2',cheek=1.6,cc='#b0a798'); y=3.6; W,D=40.,32.
        for t,(h,hm) in enumerate(((13,7.),(9.,6.2),(8.,10.))):
            w,d=W-8,D-8; s.box('go',0,y,0,w-1.4,h,d-1.4,'#5f3a26',sub=10,top=False)
            if t==0: [s.pic('cua',x,y,d/2-.5,5.6,h*.86) for x in(-11.6,-5.8,0,5.8,11.6)]; [s.pic('cua',x,y,-d/2+.5,5.6,h*.86,r=180) for x in(-11.6,-5.8,0,5.8,11.6)]; [s.pic('cua',sg*(w/2-.5),y,z,5.6,h*.86,r=90*sg) for sg in(-1,1) for z in(-6.4,0,6.4)]
            for a in range(5):
                for b in(-1,1): s.col('go',-w/2+a*w/4,y,b*d/2,.95 if t==0 else .7,h,G,7,'#b0a798' if t==0 else None)
            for b in(-1,0,1)[::2] if t else(-.33,.33): [s.col('go',sg*w/2,y,b*d/2*(1 if t==0 else .4),.95 if t==0 else .7,h,G,7) for sg in(-1,1)]
            if t: s.box('go',0,y-.4,0,w+5,.8,d+5,'#7a4a30',sub=12,bot=True); s.rail([(-w/2-2,d/2+2),(w/2+2,d/2+2),(w/2+2,-d/2-2),(-w/2-2,-d/2-2)],y+.4,3,'#7a4a30',closed=True,cell='contien',post='#7a4a30',every=12,knob=False,pw=1.,pm='go')
            [s.pic('dc',a,y+h-3.4,b,ww,3.8,r=r) for a,b,ww,r in((0,d/2+1.,w+2,0),(0,-d/2-1.,w+2,180),(w/2+1.,0,d+2,90),(-w/2-1.,0,d+2,-90))]; s.box('go',0,y+h-.2,0,w+3.6,1.,d+3.6,G,sub=12,bot=True); [s.tube('go',[(a*w/2,y+h-3.6,b*d/2),(a*(w/2+3),y+h-1,b*(d/2+3)),(a*(w/2+5.4),y+h+1.8,b*(d/2+5.4))],[.7,.6,.4],G,4) for a in(-1,1) for b in(-1,1)]
            if t<2: s.roof(s.rect(W+9,D+9),s.rect(w-1,d-1),y+h+.6,hm,M,lift=5.,cong=1.4,sub=6,nv=4,hip='#c9bda8',hipr=.85); y+=h+hm-.4; W-=5; D-=5
            else: mainho(s,0,y+h+.6,0,W+9,D+9,hm,M,noc=17,r=1.1,lift=5.,mid='nguyet',m='ngoi',bo='#c9bda8',sub=6,nv=5)
        s.lathe('kim',[(2.8,0),(2.6,.6),(2.1,3.4),(1.8,5),(0,5.8)],0,16,D/2-3,12,'#8a7a3a') if 0 else 0
    with s.env():
        [s.pine(x,z,h,8,'#4a7a45',seed=i,tiers=5) for i,(x,z,h) in enumerate(((-44,24,34),(44,24,34),(-62,-40,40),(62,-40,40)))]; canh(s,[(-66,6,.95),(66,8,.95),(-30,-56,.9),(30,-56,.9)],28,12); [s.pot(sg*x,46 if x<20 else 34,1.1,0,seed=int(x)) for sg in(-1,1) for x in(13,28)]
        for sg in(-1,1): tuongbao(s,*((-74,56,-11,56) if sg<0 else (11,56,74,56)),5,'#c5bba6',n=5)
