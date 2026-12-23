from mau import *
def _xr(s,x,z,h=7,seed=0,y=0,col='#4f7f4a'):
    """xuong rong nen Phan Rang"""
    q=np.random.default_rng(seed); s.lathe('tron',[(.9,0),(1.1,h*.3),(1,h*.8),(.5,h),(0,h*1.04)],x,y,z,7,col)
    for i in range(3): a=q.uniform(0,6.28); hh=h*q.uniform(.3,.55); s.tube('tron',[(x,y+hh,z),(x+2*math.cos(a),y+hh+.6,z+2*math.sin(a)),(x+2.4*math.cos(a),y+hh+3.4,z+2.4*math.sin(a))],[.7,.75,.45],col,5)
def _doi(s,cx,cz,rx,rz,h,co='#7a9a48',dat='#b89668',pow_=1.,m='co'):
    """go dat thoai: tra ve ham cao do; mat bang phia tren"""
    f=lambda X,Z:np.sin(X*.13+Z*.09)*.5+np.sin(X*.31-Z*.23+1)*.3
    def H(X,Z): d=np.hypot((X-cx)/rx,(Z-cz)/rz); return h*np.clip((1.18-d)/.42,0,1)**pow_*(1+.04*f(X,Z)*(d>.8))
    def mau(X,Z,Y,sl): k=np.clip(.35+f(X,Z)*.5+np.clip(sl-.4,0,1)*.6,0,1)[...,None]; return hx(co)*(1-k)+hx(dat)*k
    return s.terrain(H,mau,28,22,base=0,m=m,skirt='#a07a52')
def dak_lak_l1(s):
    """Thap Nhan Tuy Hoa: thap Cham gach do tren dinh nui Nhan, san gach va bac thang, cay xanh, song Da Rang phia truoc"""
    g=s.ground('co','#6d9a45'); cao=_doi(s,0,-10,52,40,15,'#5f9040','#8f8a62')
    s.box('gach',0,13.6,-12,58,1.6,42,'#c08d70',sub=8); s.box('da',0,15.2,-12,36,2,34,'#a89c8a',sub=9,topm='gach',topc='#b98468'); s.stairs('da',0,0,15.2,47,9,15,17,'#cbbfac',cheek=2.4,cc='#b5a994'); s.stairs('da',0,15.2,17.2,7,4.6,10,2,'#cbbfac')
    cham(s,0,-13,23,62,'#c0633c',1,3,y=17.2); [s.rail([(sg*9.4,9),(sg*29,9)] if sg>0 else [(-29,9),(-9.4,9)],15.2,3.4,'#cfc3ae',cell='contien',post='#cfc3ae',every=10,knob=False,pw=1.4) for sg in(-1,1)]
    X=np.linspace(-78,78,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.4,X*0+z],1) for z in(62,57,52)],1),'#4a9aa8',ao=.5); s.box('da',0,0,51.4,156,1.2,1.2,'#b0a594',sub=14)
    with s.env():
        for i,(x,z,h) in enumerate(((-58,-34,28),(58,-36,30),(-44,-50,28),(42,-52,27),(-60,6,24),(62,4,25),(-34,26,20),(36,24,20),(-66,34,22),(66,34,22))): s.tree(x,z,h,11,('#4f8035','#649a40','#578a3a')[i%3],seed=i,k=2,y=max(0,cao(x,z)-1))
        for i in range(8): x=(-1 if i%2 else 1)*(18+i*3.4); z=34-abs(x)*.2; s.bush(x,z,3.,('#d9507a','#6a9c42','#e8a23a')[i%3],seed=i,y=max(0,cao(x,z)-.6))
        [s.lamp(sg*22,6,10,15.2) for sg in(-1,1)]; s.boat(-34,57,15,6,.3)
def gia_lai_l1(s):
    """Thap Doi Quy Nhon: hai thap gach canh nhau, than cao vuong, mai vom thon nhieu lop kieu Khmer; dua, bai co, loi gach"""
    G='#b0573a'; D='#1f1512'; g=s.ground('co','#6fa045'); g.paint(('r',-52,-40,52,22),'gach','#c08d70',12,edge='#a08a74',rough=.2); g.paint(('r',-6,22,6,62),'gach','#cba083',10); g.paint(('r',-60,30,-14,54),'co','#7db04f'); g.flowers(('r',16,30,58,54),['#e8c84a','#e0607a','#f4f0e4'],.03)
    def thap(x,z,w,h):
        with s.at(x,0,z):
            s.loft('da',s.rect(w,w),[(w*.18,0),(w*.18,2),(w*.12,2.6),(w*.12,4)],'#a99e8c',sub=8,cap=True); s.loft('gach',s.rect(w,w),[(w*.07,4),(w*.07,6.4),(0,8)],hx(G)*1.08,sub=6); hb=h*.52
            s.loft('gach',s.rect(w,w),[(0,7.6),(-w*.02,hb)],G,sub=6)
            for a in range(4):
                with s.at(w/2*math.sin(a*pi/2),4,w/2*math.cos(a*pi/2),a*90):
                    for u in(-.43,-.26,.26,.43): s.box('gach',u*w,2,-w*.005,w*.10,hb-5,w*.05,hx(G)*1.12,sub=6,top=False)
                    pw=w*.40; hh=hb*.52; pd=w*(.16 if a==0 else .08)
                    with s.at(0,0,pd): s.wall('gach',pw,hh,pd+.4,[dict(x=0,w=pw*.42,h=hh*.70,k='nhon',t=pd*.8,trim=(pw*.07,.4,hx(G)*1.15),f=('tron',D if a==0 else hx(G)*.55))],G,sub=6,back=False); [s.silh('gach',[(-pw*(.62-.12*k),0),(-pw*(.44-.12*k),pw*.42),(0,pw*(.86-.1*k)),(pw*(.44-.12*k),pw*.42),(pw*(.62-.12*k),0)],hx(G)*(1.1+.05*k),pd+.3+k*.0) if k==0 else 0 for k in(0,)] if 0 else None
                    with s.at(0,hh,pd): s.silh('gach',[(-pw*.62,0),(-pw*.5,pw*.34),(-pw*.2,pw*.66),(0,pw*1.02),(pw*.2,pw*.66),(pw*.5,pw*.34),(pw*.62,0)],hx(G)*1.12,pd+.3)
            s.loft('gach',s.rect(w,w),[(0,hb-.4),(w*.05,hb+w*.03),(w*.05,hb+w*.08),(w*.10,hb+w*.12),(w*.10,hb+w*.17),(0,hb+w*.21)],hx(G)*1.1,sub=6,cap=True); y=hb+w*.2
            n=6; R=w*.53
            for k in range(n): # mai vom: cac lop tron vuong thu dan
                t=k/n; r0=R*(1-t**2.0)**.62; r1=R*(1-((k+1)/n)**2.0)**.62 if k<n-1 else R*.22; hk=(h-y)/n*(1.12-.05*k); P=s.rect(r0*1.86,r0*1.86,r0*(.18+.07*k)); s.loft('gach',P,[(0,0),(.0,hk*.62),(w*.035,hk*.72),(w*.035,hk*.92),(-(r0-r1)*.86,hk*1.0)],hx(G)*(1.+.04*(k%2)),0,y,0,sub=6,cap=True)
                [s.silh('gach',[(-w*.09,0),(-w*.05,hk*.6),(0,hk*1.0),(w*.05,hk*.6),(w*.09,0)],hx(G)*1.16,w*.05) if 0 else None for _ in()]
                for a in range(4):
                    with s.at((r0*.93+.3)*math.sin(a*pi/2),y,(r0*.93+.3)*math.cos(a*pi/2),a*90): s.silh('gach',[(-w*.10*(1-t*.6),0),(-w*.07*(1-t*.6),hk*.6),(0,hk*1.02),(w*.07*(1-t*.6),hk*.6),(w*.10*(1-t*.6),0)],hx(G)*1.16,w*.05)
                y+=hk
            s.lathe('da',[(w*.12,0),(w*.13,w*.04),(w*.07,w*.10),(0,w*.2)],0,y-.2,0,8,'#a59a8a')
    thap(-19,-14,25,66); thap(17,-8,21,54)
    for sg in(-1,1): tuongbao(s,*((-74,58,-10,58) if sg<0 else (10,58,74,58)),4,'#c9a58c',cap='#d8c8b0',n=5)
    with s.env():
        [s.palm(x,z,h,9.6,seed=i,lean=3+i%3) for i,(x,z,h) in enumerate(((-46,-22,46),(42,-20,44),(-44,12,34),(46,14,36),(-6,-46,42),(66,-44,38),(-66,40,28)))]; canh(s,[(-64,-44,1.1),(-68,4,.9),(68,-8,1.),(34,-52,.9)],28,12); [s.crown(sg*x,3.,z,4.2,'#4f8038','lanho',11,seed=int(x)+sg,sq=.85,core=.8) for sg in(-1,1) for x,z in((13,28),(28,20))]; [s.cau(x,z,18,i) for i,(x,z) in enumerate(((34,40),(-36,42)))]
def khanh_hoa_l1(s):
    """Po Klong Garai: thap chinh, thap cong, thap Lua mai hinh thuyen tren doi Trau nang gio, xuong rong, bac thang"""
    G='#cb7042'; g=s.ground('dat','#cfa877'); g.paint(('r',-78,-62,78,62),'dat','#cba473',rough=.5); cao=_doi(s,0,-12,62,42,14,'#a8a45a','#cfa36c',1.,'dat' if 0 else 'co')
    s.box('gach',0,12.6,-14,92,1.8,46,'#cf9a76',sub=8); s.stairs('gach',0,0,14.4,48,9,14,16,'#c98c68',cheek=2.2,cc='#b9805c')
    cham(s,-20,-18,22,54,G,2,3,y=14.4); cham(s,14,-14,12.6,31,G,3,2,y=14.4,goc=True)
    # thap Lua: mai cong hinh thuyen
    with s.at(36,14.4,-18): 
        s.loft('gach',s.rect(20,12),[(1,0),(1,1.4),(0,2),(0,14),(.8,14.8),(.8,16),(0,16.6)],G,sub=6,cap=True); [s.box('gach',a,2,b*6.1,1.8,12,.8,hx(G)*1.12,sub=6) for a in(-8.6,-3,3,8.6) for b in(-1,1)]; s.box('tron',0,2,6.3,3.4,8,.3,'#1f1512'); s.box('tron',10.1,4,0,.3,6,3,'#1f1512')
        t=np.linspace(-1,1,9); Yr=16.4+9+4.6*np.abs(t)**2.2; 
        for sg in(-1,1): X=np.stack([np.stack([t*(10.4+1.4),16.4+0*t+.8*np.abs(t)**3,t*0+sg*6.2],1),np.stack([t*(10.8),16.4+5.4+1.6*np.abs(t)**2.4,t*0+sg*5.2],1),np.stack([t*11.6,Yr,t*0],1)],1); s.grid('gach',X,hx(G)*1.06,X[...,[0,1]],flip=sg<0,smooth=True)
        for e in(-1,1): P=A([[(e*11.4,16.6,6.2),(e*11.4,16.6,-6.2),(e*11.6,30,0)]],float); P=P if e>0 else P[:,::-1]; s.add('gach',P,np.broadcast_to(A([e*1.,0,0]),P.shape),P[...,[2,1]],hx(G)*1.1)
    # tuong gach do nat
    r=s.r
    for i in range(9): s.box('gach',-44+i*3.1,14.4,4.6,3.2,1.6+r.uniform(0,2.4),1.8,hx(G)*r.uniform(.85,1.05),sub=6)
    for i in range(7): s.box('gach',26+i*3.1,14.4,4.6,3.2,1.4+r.uniform(0,2.2),1.8,hx(G)*r.uniform(.85,1.05),sub=6)
    with s.env():
        for i in range(12):
            x=r.uniform(-72,72); z=r.uniform(26,56)
            if abs(x)<13: x+=18*np.sign(x+.1)
            _xr(s,x,z,6+r.uniform(0,4),i,max(0,cao(x,z)-.4),('#5a8a4c','#6a9a50')[i%2]) if i%3 else s.rock(x,z,2.6,max(0,cao(x,z)),'#b5926a',seed=i)
        for i,(x,z,h) in enumerate(((-62,-44,22),(60,-46,22),(-68,-4,18),(68,-2,18),(-50,30,14),(54,28,15))): s.tree(x,z,h,9.5,('#8a9c45','#7d9440')[i%2],seed=i,k=2,y=max(0,cao(x,z)-.8))
def khanh_hoa_l3(s):
    """Thap Ba Ponagar: thap chinh cao, ba thap phu, hai hang cot gach Mandapa phia truoc, bac thang doc, cay xanh"""
    G='#b8754c'; g=s.ground('co','#6d9a45'); g.paint(('r',-48,10,48,62),'gach','#c79a7c',12,edge='#a08a74')
    s.box('datho',0,0,-24,120,14,62,'#a08a70',sub=9,topm='gach',topc='#c08d70'); s.box('da',0,14,6.4,120,1.2,1.6,'#c5b8a2',sub=14)
    cham(s,-6,-30,24,62,G,4,3,y=14); cham(s,24,-26,16,40,hx(G)*1.06,5,2,y=14,goc=False); cham(s,46,-32,12,27,hx(G)*.98,6,1,y=14,goc=False); cham(s,-38,-32,12.6,29,hx(G)*1.02,7,1,y=14,goc=False)
    s.stairs('gach',0,0,14,24,7,11,15,'#bd7c56',cheek=2.4,cc='#a96a48')
    # Mandapa
    s.box('gach',0,0,42,50,3,27,'#b8754c',sub=7,topm='gach',topc='#c9906c'); [s.lathe('gach',[(1.9,0),(1.9,1),(1.5,1.4),(1.4,13),(1.7,14),(1.7,15)],x,3,z,6,hx(G)*(1+.05*((i+j)%2)),crease=20) for i,x in enumerate((-20,-10,0,10,20)) for j,z in enumerate((34,50))]; [s.lathe('gach',[(1.2,0),(1.,8.4),(1.2,9)],x,3,z,7,hx(G)*.95,crease=20) for x in(-15,-5,5,15) for z in(31.4,52.6)]
    with s.env():
        canh(s,[(-64,-44,1.1),(66,-46,1.15),(-66,20,.95),(66,18,.95),(-56,46,.8),(58,46,.8),(12,-56,.9)][:6],29,12.5,k=2); [s.palm(x,z,h,8.6,seed=i,y=14 if z<6 else 0) for i,(x,z,h) in enumerate(((-54,-8,22),(54,-6,22),(-38,26,24),(38,26,24)))]; [s.bush(sg*(12+i*9),12,3,('#d9507a','#6a9c42','#e8a23a')[i%3],seed=i+sg) for sg in(-1,1) for i in range(3)]
        [s.flag(sg*30,0,58,16,5,col=c,star=False,ph=sg) for sg,c in((-1,'#e8c23a'),(1,'#d8404a'))]
def lam_dong_l1(s):
    """Po Sah Inu: nhom thap gach co tren doi Ba Nai, thap chinh ba tang va thap phu, tuong gach, phuong do, bien Phan Thiet xa"""
    G='#c9713f'; g=s.ground('co','#7a9c4a'); cao=_doi(s,0,-12,58,42,12,'#7da04a','#c49a66'); s.box('gach',-4,10.8,-14,76,1.4,40,'#c9906c',sub=8); s.stairs('gach',-4,0,12.2,46,8,13,13,'#c08a68',cheek=2,cc='#ad7450')
    cham(s,-14,-16,24,54,G,8,3,y=12.2,goc=False); cham(s,18,-20,15,32,hx(G)*1.05,9,2,y=12.2,goc=False); cham(s,30,2,9.6,17,hx(G)*.95,10,1,y=12.2,goc=False)
    r=s.r
    for i in range(10): s.box('gach',-42+i*2.9 if i<7 else 8+(i-7)*2.9,12.2,5.4,3,1.2+r.uniform(0,1.8),1.8,hx(G)*r.uniform(.85,1.05),sub=6)
    X=np.linspace(-78,78,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.4,X*0+z],1) for z in(-53,-57,-62)],1),'#3f9ab5',ao=.4)
    with s.env():
        for i,(x,z,h,c) in enumerate(((-50,10,30,'#e4502f'),(52,-26,31,'#e4502f'),(-56,-34,26,'#6a9c42'),(60,16,24,'#e4502f'),(-64,42,22,'#649a40'),(62,46,22,'#5c8f3a'),(-34,38,18,'#6a9c42'))): s.tree(x,z,h,12,c,seed=i,k=4,y=max(0,cao(x,z)-1),tr=1.4)
        for i in range(9): x=r.uniform(-70,70); z=r.uniform(30,56); s.bush(x+(16*np.sign(x+4) if abs(x+4)<14 else 0),z,2.6+i%3*.5,('#d9507a','#6a9c42','#f0a03a')[i%3],seed=i,y=max(0,cao(x,z)-.6))
def tay_ninh_l1(s):
    """Thap co Binh Thanh: thap gach nho mau hong nhat ba tang giua vuon cay, cua da, hoa van mat Kala, loi di lat, su dai"""
    G='#d49a72'; g=s.ground('co','#5f9040'); g.paint(('r',-34,-36,34,24),'gach','#c79a7c',12,edge='#a59a88'); g.paint(('path',[(0,62),(0,24)],11),'gach','#cfa587',10); g.paint(('r',-78,-62,78,-48),'co','#4f7f36'); g.flowers(('r',-60,28,-12,56),['#e8c84a','#e0607a','#f4f0e4'],.03); g.flowers(('r',12,28,60,56),['#e8c84a','#e0607a','#f4f0e4'],.03)
    s.loft('gach',s.rect(46,44),[(1,0),(1,1.4),(0,2),(0,4.6),(.6,5),(.6,5.8)],'#bf8a68',0,0,-10,sub=7,cap=True,capm='gach',capc='#cfa081'); s.stairs('da',0,0,5.8,22,11,12,5,'#cdbfa8',cheek=2,cc='#b9a88f')
    cham(s,0,-12,27,66,G,11,3,y=5.8,goc=False,sub=6)
    with s.at(0,5.8,8.6): [s.box('da',sg*3.6,0,0,1.6,12,1.8,'#a89c8c',sub=9) for sg in(-1,1)]; s.box('da',0,12,0,9.6,2.6,2,'#b0a493',sub=9)
    with s.env():
        canh(s,[(-52,-30,1.3),(52,-32,1.3),(-60,4,1.15),(60,2,1.15),(-34,-54,1.1),(34,-55,1.1),(-64,40,.85),(64,40,.85)],33,14,k=3,tr=1.6)
        for sg in(-1,1): # su dai hoa trang
            x,z=sg*28,26; s.tube('go',[(x,0,z),(x+1,5,z),(x-1,10,z+1)],[1.3,1,.6],'#9a8a78',6,cap=False); [s.crown(x+a,12+c,z+b,3.8,'#7daa58','lanho',8,seed=int(a*3+b)+sg,sq=.7,core=.45,cc='#f4ecd8') for a,b,c in((0,0,2),(-4,2,0),(4,-1,.6),(1,4,-.4))]; s.tuong if 0 else s.hedge(sg*8,28,sg*8,58,2.2,2.2); s.pot(sg*15,30,1.1,0,seed=sg+3)
        [s.box('da',sg*18,0,46,7,2.4,2.4,'#b5ab9b') for sg in(-1,1)]
def _thapcot(s,x,z,k,col='#ece4d0',v='#d9a83a',y=0):
    """thap cot Khmer nho: be vuong, chuong, chop nhieu vong"""
    s.loft('vua',s.rect(6*k,6*k),[(.6*k,0),(.6*k,1.4*k),(0,2*k),(0,5*k),(.8*k,5.6*k),(.8*k,6.4*k),(-1*k,7.2*k)],col,x,y,z,sub=9,cap=True); s.lathe('son',[(2.6*k,0),(2.8*k,1*k),(2.*k,3*k),(1.6*k,3.6*k),(1.7*k,4.2*k),(1.1*k,5*k),(1.2*k,5.6*k),(.7*k,7*k),(.75*k,7.5*k),(.3*k,10*k),(0,13*k)],x,y+7*k,z,9,v)
def ca_mau_l3(s):
    """Chua Xiem Can: chinh dien mai do ba lop, dau hoi cham vang, ngon thap giua noc, cong va cac thap nho, san rong"""
    V='#e2ae3a'; M='#c04a34'; s.cell('khoi',20,12,hoakhmer('#7a2a24',V,'#2f7f7a'),8); s.cell('kcua',5,9,kcua('#a5492a',V),9)
    g=s.ground('co','#6d9a45'); g.paint(('r',-62,-54,62,46),'lat','#d3c7b2',13,edge='#a59a88'); g.paint(('r',-8,44,8,62),'lat','#dccfbb',10)
    s.loft('vua',s.rect(58,72),[(1.4,0),(1.4,1),(0,1.6),(0,4),(1,4.6),(1,5.6)],'#e6d3a0',0,0,-12,sub=10,cap=True,capm='lat',capc='#d9c8ab'); s.rail([(-28,24),(-7,24)],5.6,3.6,'#ecd9a8',cell='hoachanh',post=V,every=10,knob=False); s.rail([(7,24),(28,24),(28,-47),(-28,-47),(-28,24)],5.6,3.6,'#ecd9a8',cell='hoachanh',post=V,every=18,knob=False); s.stairs('da',0,0,5.6,33,25.4,13,6,'#dccfbb',cheek=2,cc='#ecd9a8',cm='vua')
    with s.at(0,5.6,-12): H=khmer(s,28,58,12,M,'#efdcae',V,5,4.6,hm=20)
    with s.at(0,H+3,-12): s.loft('son',s.rect(7,7),[(0,0),(.6,.8),(.6,1.8),(-1,2.4),(-1,4),(-.4,4.6),(-1.8,5.6),(-1.8,7),(-2.6,8.6)],V,sub=9,cap=True); s.lathe('son',[(1.4,0),(1.5,1),(.8,2.4),(.9,3),(.4,6),(0,12)],0,8,0,8,V)
    # cong
    with s.at(0,0,50): 
        [s.box('vua',x,0,0,3,13,3.4,'#e8b95a',sub=8) for x in(-14,-6.5,6.5,14)]; s.box('vua',0,13,0,33,1.8,4.6,'#c04a34',sub=10); [_thapcot(s,x,0,k,V,V,14.8) for x,k in((0,.95),(-12,.62),(12,.62))]
    for sg in(-1,1): _thapcot(s,sg*44,14,1.25); _thapcot(s,sg*50,-26,1.5); tuongbao(s,*((-74,50,-16.4,50) if sg<0 else (16.4,50,74,50)),5,'#ecd9a8',cap=V,n=5)
    # sala nho
    with s.at(-48,0,-6) if 0 else s.at(46,0,-4): s.box('vua',0,0,0,18,1.6,20,'#e6d3a0',sub=10); [s.lathe('vua',[(.7,0),(.6,9)],a*7,1.6,b*8,6,'#efdcae') for a in(-1,1) for b in(-1,0,1)]; maihoi(s,21,24,10.4,9,M,bo=V,hoi='khoi',cong=1.3,n=5,bor=.45,nz=2)
    with s.env(): canh(s,[(-68,-46,1.1),(68,-46,1.1),(-69,0,.8),(70,20,.8),(-66,34,.7)],28,12,k=2); [s.palm(sg*24,40,20,8,seed=sg+4) for sg in(-1,1)]; [s.pot(sg*x,z,1.1,0,seed=int(x)) for sg in(-1,1) for x,z in((13,38),(35,34))]
def can_tho_l2(s):
    """Chua Doi (Ma Toc): chinh dien Khmer mai vang nau, tuong trang vien xanh, dau hoi cham tro; vuon sao dau co doi treo"""
    V='#d9a02c'; M='#c98a2e'; s.cell('khoi',20,12,hoakhmer('#4a4a55',V,'#7a5a3a'),8); s.cell('kcua',5,9,kcua('#5a7f94',V),9)
    g=s.ground('co','#5f8f3f'); g.paint(('r',-46,-50,46,40),'gach','#c79a7c',12,edge='#a59a88'); g.paint(('r',-8,38,8,62),'lat','#d3c7b2',10); g.paint(('r',-78,-62,78,-52),'co','#4f7f36')
    s.loft('vua',s.rect(60,68),[(1.4,0),(1.4,1),(0,1.6),(0,4.4),(1,5),(1,6)],'#8fb3c0',0,0,-10,sub=10,cap=True,capm='lat',capc='#d3c7b2'); s.rail([(-29,24),(-7,24)],6,3.6,'#e8c45a',cell='contien',post=V,every=10,knob=False); s.rail([(7,24),(29,24),(29,-43),(-29,-43),(-29,24)],6,3.6,'#e8c45a',cell='contien',post=V,every=18,knob=False); s.stairs('da',0,0,6,34,25.4,13,6,'#dccfbb',cheek=2,cc='#e8e4d8',cm='vua')
    with s.at(0,6,-10): H=khmer(s,29,56,13,M,'#eef0ea',V,5,4.8,hm=22)
    for sg in(-1,1): _thapcot(s,sg*40,34,1.2,'#eef0ea',V); s.lathe('kim',[(1.6,0),(1.2,1),(2.4,2.6),(2.6,4),(0,3.6)],sg*13,0,40,9,'#a8803a')
    # sala
    with s.at(-54,0,4,90): s.box('vua',0,0,0,26,1.6,15,'#e6d3a0',sub=10); [s.lathe('vua',[(.7,0),(.6,9)],a*11,1.6,b*6,6,'#eef0ea') for a in(-1,0,1) for b in(-1,1)]; 
    with s.at(-54,0,4): maihoi(s,18,30,10.4,8,M,bo=V,hoi='khoi',cong=1.3,n=5,bor=.45,nz=2)
    with s.env():
        T=((-60,-36,1.35),(60,-38,1.4),(62,-2,1.3),(-34,-56,1.2),(34,-57,1.2),(56,34,1.1),(-60,42,1.05)); canh(s,T,36,14,k=3,tr=1.7); r=s.r
        for i,(x,z,q) in enumerate(T): # doi treo duoi tan
            for j in range(5): a=r.uniform(0,6.28); R=r.uniform(3,9)*q; yy=36*q*.62+r.uniform(-2,2); px,pz=x+R*math.cos(a),z+R*math.sin(a); s.silh if 0 else s.lathe('tron',[(0,0),(.5,.7),(.7,1.6),(.3,2.4),(0,2.6)],px,yy-2.6,pz,5,'#3a2a24')
        for k,(x,y,z) in enumerate(((-20,52,20),(22,58,-4),(6,64,24))): # doi bay
            with s.at(x,y,z,40*k): t=1.6; P=A([[(0,0,.6),(3.4,1.2,.2),(2.2,.1,-.7)],[(0,0,.6),(-2.2,.1,-.7),(-3.4,1.2,.2)]],float); N=np.broadcast_to(A([0,1.,0]),P.shape); s.add('tron',P,N,None,'#3a2a24',0.); s.add('tron',P[:,::-1],-N,None,'#3a2a24',0.)
        [s.pot(sg*x,46,1.1,0,seed=int(x)) for sg in(-1,1) for x in(16,28)]
def vinh_long_l2(s):
    """Chua Ang Tra Vinh: chinh dien Khmer mai cam vien xanh, hao nuoc bao quanh, cau vao co lan can ran Naga, thap cot"""
    V='#e2ae3a'; M='#d0673a'; s.cell('khoi',20,12,hoakhmer('#2f6a4a',V,'#8a2a22'),8); s.cell('kcua',5,9,kcua('#8a3a24',V),9)
    g=s.ground('co','#6a9a44'); g.paint(('r',-50,-50,50,30),'lat','#d3c7b2',13,edge='#a59a88')
    X=np.linspace(-78,78,12); s.grid('nuoc',np.stack([np.stack([X,X*0+.4,X*0+z],1) for z in(56,46,35)],1),'#5a9a86',ao=.6); [s.box('da',0,0,z,156,1.4,1.4,'#b5a994',sub=14) for z in(34.4,56.6)]
    s.box('da',0,0,45.6,12,2.2,26,'#cfc2ab',sub=9,topm='lat',topc='#dccfbb')
    for sg in(-1,1): # ran Naga
        s.tube('son',[(sg*5.2,3.6,33),(sg*5.2,3.6,45),(sg*5.2,3.6,56),(sg*5.4,5.4,59),(sg*5.6,8,59.4)],[.7,.75,.8,.9,.7],V,6); s.silh if 0 else None
        with s.at(sg*5.6,7,59.6): s.silh('son',[(-2.6,0),(-3.2,2.4),(-1.9,4.4),(0,5.4),(1.9,4.4),(3.2,2.4),(2.6,0),(0,-1)],V,.9)
        [s.box('vua',sg*5.2,2.2,z,.9,1.4,.9,'#ecd9a8') for z in(35,41,47,53)]
    s.loft('vua',s.rect(58,64),[(1.4,0),(1.4,1),(0,1.6),(0,4),(1,4.6),(1,5.6)],'#ecd9a8',0,0,-14,sub=10,cap=True,capm='lat',capc='#d9c8ab'); s.rail([(-28,18),(-7,18)],5.6,3.6,'#ecd9a8',cell='contien',post=V,every=10,knob=False); s.rail([(7,18),(28,18),(28,-45),(-28,-45),(-28,18)],5.6,3.6,'#ecd9a8',cell='contien',post=V,every=18,knob=False); s.stairs('da',0,0,5.6,27,19.4,13,6,'#dccfbb',cheek=2,cc='#ecd9a8',cm='vua')
    with s.at(0,5.6,-14): H=khmer(s,28,54,12.4,M,'#efdcae',V,5,4.8,hm=21,xanh='#3f8f6a')
    for sg in(-1,1): _thapcot(s,sg*40,20,1.35,'#ecd9a8',V); _thapcot(s,sg*45,-34,1.1,'#ecd9a8',V)
    with s.env():
        canh(s,[(-64,-34,1.2),(64,-36,1.25),(-64,14,1.),(66,12,1.),(-40,-57,1.05),(38,-57,1.05)],33,13,k=3,tr=1.5); r=s.r; [(s.poly('la',[(x+a,z+b) for a,b in s.ngon(2,8)],.52,'#5f9a48',ao=.2),s.crown(x+1,2.,z,1.1,'#f29ab6','lanho',5,seed=i,sq=1.,core=.6) if i%3==0 else 0) for i,(x,z) in enumerate([((-1)**i*r.uniform(12,72),r.uniform(38,53)) for i in range(14)])]; [s.palm(sg*24,28,20,8,seed=sg+4) for sg in(-1,1)]
