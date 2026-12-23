from mau import *
from khoi_10 import xemay
from khoi_10 import phen
def oto(s,x,z,r=0,c='#e8e8e4',kieu='con'):
    """o to nho, dau huong +X"""
    with s.at(x,.1,z,r):
        L,W,H=(10.,4.4,2.) if kieu=='con' else (17.,5.2,6.4)
        [s.lathe_z(0,0) if 0 else s.tube('tron',[(u,.95,sg*(W/2-.1)),(u,.95,sg*(W/2-.8))],1.05,'#22252a',8) for u in(-L*.31,L*.31) for sg in(-1,1)]
        if kieu=='con': s.loft('son',s.rect(L,W,.8),[(-.3,.5),(0,1),(0,2.1),(-.4,2.6)],c,sub=9,cap=True); s.loft('bong',s.rect(L*.56,W*.88,.5),[(0,2.5),(-.9,4.1)],'#26323a',-.5,0,0); s.box('son',-.5,4.05,0,L*.56-1.7,.25,W*.88-1.7,c)
        else: s.box('son',0,.7,0,L,H-.7,W,c,sub=9); [s.box('bong',0,3,sg*(W/2+.02),L*.9,2,.1,'#26323a') for sg in(-1,1)]; s.box('bong',L/2+.02,2.6,0,.1,2.8,W*.9,'#26323a')
        [s.box('den',L/2-.1 if kieu=='con' else L/2+.05,1.5,sg*(W/2-.8),.3,.5,.8,'#fff2c8',ao=0) for sg in(-1,1)]
def dien_bien_l1(s):
    """Cau Muong Thanh: cau dan Bailey thep ma bac bac qua song Nam Rom, phu dieu da chien si, ke da, du mau, hang cay"""
    C='#c3cad0'
    s.cell('phud',9,10,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#8d8f8e')]+[(d.ellipse((W*(x-.055),H*(y-.06),W*(x+.055),H*(y+.05)),fill='#b5b7b5'),d.ellipse((W*(x-.08),H*(y-.075),W*(x+.08),H*(y-.02)),fill='#a5a7a5'),d.polygon([(W*(x-.12),H*(y+.34)),(W*(x-.08),H*(y+.06)),(W*(x+.08),H*(y+.06)),(W*(x+.13),H*(y+.34))],fill='#a9abaa'),d.line((W*(x-.14),H*(y+.26),W*(x+.18),H*(y+.10)),fill='#6d6f6e',width=int(W*.025))) for x,y in((.28,.36),(.52,.26),(.76,.38))]+[d.arc((W*(.05+i*.16),H*.74,W*(.25+i*.16),H*.94),0,300,fill='#b9bbb9',width=int(W*.02)) for i in range(5)],12)
    def H0(X,Z): d=np.abs(X-6-Z*.06); return -2.6+8.2*np.clip((d-20)/9,0,1)+.35*np.sin(Z*.12+X*.07)*np.clip((d-30)/10,0,1)
    cao=s.terrain(H0,lambda X,Z,Y,sl:hx('#6b9c43')*(1-np.clip(sl-.25,0,.75)[...,None])+hx('#a8926a')*np.clip(sl-.25,0,.75)[...,None],34,18,m='co',skirt='#84705a')
    Z=np.linspace(-62,62,8); s.grid('nuoc',np.stack([np.stack([6+Z*.06+k,Z*0+.1,Z],1) for k in(-27,-9,9,27)],1),'#8d8a5c',ao=.7)
    y=7.2; L=104.
    [s.box('datho',6+sg*37,2,0,22,y-2.2,26,'#a59c88',sub=8,topm='nhua',topc='#8f8f8c') for sg in(-1,1)]; [s.box('nhua',6+sg*62.5,5.3,0,31,.6,13,'#8f8f8c',sub=9) for sg in(-1,1)]
    s.box('go',6,y-.2,0,L*.72,.8,11,'#8f7a5c',sub=7,bot=True); [s.bar('son',(6-L*.36+i*L*.72/12,y-.6,-9),(6-L*.36+i*L*.72/12,y-.6,9),.7,hx(C)*.8) for i in range(13)]
    for sg in(-1,1): # dan Bailey: khung chu K, hai lop
        z=sg*6.6; n=12; w=L*.72/n; x0=6-L*.36
        [s.bar('son',(x0,yy,z),(x0+n*w,yy,z),.9,C) for yy in(y+.6,y+6.6)]; [s.bar('son',(x0,yy,z+sg*1.5),(x0+n*w,yy,z+sg*1.5),.6,hx(C)*.92) for yy in(y+.6,y+6.6)]
        for i in range(n): a=x0+i*w; s.bar('son',(a,y+.6,z),(a,y+6.6,z),.62,C); s.bar('son',(a+w/2,y+6.6,z),(a+.2,y+3.6,z),.46,C); s.bar('son',(a+w/2,y+6.6,z),(a+w-.2,y+3.6,z),.46,C); s.bar('son',(a+w/2,y+.6,z),(a+.2,y+3.6,z),.46,C); s.bar('son',(a+w/2,y+.6,z),(a+w-.2,y+3.6,z),.46,C); s.bar('son',(a,y+6.2,z),(a,y-.8,z+sg*3.6),.34,hx(C)*.9)
        s.bar('son',(x0+n*w,y+.6,z),(x0+n*w,y+6.6,z),.62,C)
    [s.loft('vua',s.rect(5,17,1.4),[(.8,-4),(0,-2),(0,5.4),(.6,6)],'#b0a994',x,0,0,sub=8,cap=True) for x in(-8,20)]
    # phu dieu
    with s.at(-50,5.6,24,38): s.loft('da',s.rect(20,7),[(.8,0),(0,.8),(0,2)],'#a5a39c',sub=9,cap=True); s.silh('da',[(-8,2),(-9,8),(-8,13),(-5,15.6),(-2,15),(1,17.6),(5,19),(7,17),(9,17.6),(8.6,10),(9.4,2)],'#9a9c9a',2.6); s.pic('phud',-.2,2.6,1.4,14,12.6)
    with s.at(0,y+.55,0): xemay(s,-16,-2.6,180,'#c0392b'); xemay(s,12,2.8,0,'#2f5f9a')
    with s.at(0,5.7,0): oto(s,-60,3,0,'#e8e8e4'); 
    for x,z,c in((56,-20,'#d8483a'),(64,-23,'#3f6fb5'),(52,20,'#e8b83a')): # du cho
        s.tube('kim',[(x,5,z),(x,13,z)],.22,'#d5d8da',5); s.lathe('tron',[(5.4,0),(3,1.7),(0,2.6)],x,11.6,z,8,c); s.lathe('tron',[(0,2.4),(3,1.5),(5.4,-.1)],x,11.6,z,8,hx(c)*.6); s.box('go',x,5.4,z+2,4,2,2.4,'#a07c50')
    with s.env():
        T=((-66,-44,1.2),(-42,-52,1.1),(44,-52,1.15),(68,-46,1.2),(-68,-14,.9),(68,44,1.1),(42,50,1.),(-40,54,.95),(-68,52,1.05))
        for i,(x,z,q) in enumerate(T): s.tree(x,z,32*q,13*q,('#4f8035','#649a40','#578a3a')[i%3],seed=i,k=2,y=max(0,float(cao(x,z))-.8),tr=1.5)
        [s.palm(x,z,28,9,seed=i,y=5) for i,(x,z) in enumerate(((46,-34),(-46,42),(60,30)))]; s.boat(6,46,17,80,.1,'#7a4a2c',None); s.flag(-30,5.4,-17,18,7)
def dien_bien_l2(s):
    """Ham chi huy Do Cat: vom ton nua ong, bao cat xep chong, giao thong hao, xe tang hong, mai che cong khung thep, hang rao day thep gai"""
    s.cell('bien1',10,6,bien('HẦM CHỈ HUY\nTẬP ĐOÀN CỨ ĐIỂM\nĐIỆN BIÊN PHỦ','#2f5fa0','#ffffff','#e8eef5',serif=False,lh=.24),14)
    g=s.ground('co','#6f9a48'); g.paint(('r',-54,-40,54,34),'dat','#c9a87a',rough=.6); g.paint(('r',-78,46,78,58),'nhua','#a9a49a',edge='#d5cfc2'); g.paint(('r',-10,32,10,46),'gach','#b98a6e',10)
    def bao(x,y,z,r=0,k=1.,c=None):
        with s.at(x,y,z,r): cc=c or hx('#b59c6e')*(.86+.22*((x*7.3+z*3.1+y*5.7)%1)); s.loft('vuacu',s.rect(5.2*k,2.7*k),[(-.35*k,0),(0,.7*k),(-.55*k,1.6*k)],cc,sub=9,cap=True)
    # vom ton
    with s.at(0,0,-6):
        L=66.; R=9.6; a=np.linspace(0,pi,13); n=34; X=[]
        for i in range(n+1): x=-L/2+i*L/n; rr=R+(.42 if i%2 else 0); X.append(np.stack([np.full_like(a,x),rr*np.sin(a)*.92,rr*np.cos(a)],1))
        X=A(X); c=np.stack([np.broadcast_to(hx('#8a6a52')*(.9+.2*((i*37)%7)/7)*(1.1 if i%2 else .82),(len(a),3)) for i in range(n+1)]); s.grid('son',X,c,flip=not True)
        for sg in(-1,1): s.quad('vuacu',(sg*L/2,0,-R),(sg*L/2,0,R),(sg*L/2,R*.9,R*.4),(sg*L/2,R*.9,-R*.4),'#6d5a42',both=True)
        for sg in(-1,1): # bao cat hai dau ham
            for k in range(6): m=4-k//2; [bao(sg*(L/2+2.4-k*.35),k*1.5,-R*.86+(j+.5*(k%2))*R*1.72/m+1.6,90) for j in range(m)]
        for i in range(12): bao(-L/2+4+i*5.4,R*.92-.2,0 if i%2 else 1.2)
        for i in range(12): [bao(-L/2+3+i*5.6,k*1.5,sg*(R+1.8-k*.4)) for k in range(2+(i*3)%2) for sg in(-1,1) if not(sg==1 and abs(i-5.5)<1.2)]
        # cua ham
        s.box('go',0,0,R+1.2,7,6.6,6,'#5f4a34',sub=9,topm='vuacu',topc='#a08a62'); s.box('tron',0,.1,R+4.3,4.4,5.4,.2,'#17130f'); [bao(sg*6,k*1.5,R+4.4-k*.2,sg*12) for sg in(-1,1) for k in range(5)]; bao(0,6.7,R+3.6); bao(-3.4,6.7,R+3.2,6); bao(3.4,6.7,R+3.2,-6)
    with s.at(18,0,16,-16): [s.box('kim',sg*4,0,0,.5,4.6,.5,'#8a8f94') for sg in(-1,1)]; s.box('son',0,4,0,10.8,6.6,.6,'#2f5fa0'); s.pic('bien1',0,4.2,.34,10.2,6.2)
    # giao thong hao
    for a,b in(((-52,20),(-30,26)),((-30,26),(-12,20))): 
        a,b=A(a,float),A(b,float); d=b-a; L_=np.linalg.norm(d); rr=math.degrees(math.atan2(-d[1],d[0])); m=(a+b)/2
        with s.at(m[0],0,m[1],rr): s.box('vuacu',0,-.1,0,L_,.24,4,'#5a4630',ao=.6); [bao(-L_/2+(i+.5)*5.2,0,sg*3.2) for i in range(int(L_/5.2)) for sg in(-1,1)]
    # xe tang hong
    with s.at(50,0,14,-52): xetang(s)
    # mai che cong
    a=np.linspace(.0,pi,9)
    for x in(-40,-20,0,20,40): s.tube('son',[(x,2+30*math.sin(t)**.8,-6+31*math.cos(t)) for t in a],.55,'#d5dade',5)
    for t in(pi*.25,pi*.5,pi*.75): s.tube('son',[(-41,2+30*math.sin(t)**.8,-6+31*math.cos(t)),(41,2+30*math.sin(t)**.8,-6+31*math.cos(t))],.38,'#d5dade',4)
    t=np.linspace(pi*.52,pi*.93,6); P=np.stack([np.stack([np.full_like(t,x),2.5+30*np.sin(t)**.8,-6+31*np.cos(t)],1) for x in(-41,-20,0,20,41)]); s.grid('son',P,'#e4e8e6',flip=True,smooth=True); s.grid('son',P,'#c9d0d0',smooth=True)
    # hang rao thep gai
    for x in range(-72,73,12):
        if abs(x)>10: s.box('go',x,0,40,.8,6,.8,'#8a7a62')
    [s.bar('kim',(sg*12,y,40),(sg*72,y,40),.16,'#8a8f94') for sg in(-1,1) for y in(2,3.6,5.2)]
    with s.env():
        T=((-68,-44,1.2),(-36,-54,1.1),(0,-56,1.),(36,-54,1.1),(68,-44,1.2),(-70,4,1.),(70,-10,1.),(-68,30,.8)); canh(s,T,30,13,tr=1.5); [s.palm(x,z,22,9,seed=i) for i,(x,z) in enumerate(((-56,-28),(58,-28),(70,30)))]; s.flag(-20,0,37,20,8); xemay(s,-40,52,0,'#c0392b'); oto(s,34,52,180,'#2f5f9a')
        [s.bush(sg*(16+i*7),43,1.8,('#6a9c42','#5c8f3a')[i%2],seed=i+sg) for sg in(-1,1) for i in range(5)]
def xetang(s,c='#6a6f4a'):
    """xe tang M24 hong, dau huong +X"""
    s.loft('son',s.rect(22,8.6,.6),[(-1.6,1.4),(0,3.4),(0,5),(-2.4,6.6)],c,sub=9,cap=True)
    for sg in(-1,1):
        t=np.linspace(0,2*pi,15)[:-1]; P=[(12.*np.sign(math.cos(v))*min(1,abs(math.cos(v))*1.5),2.6+2.3*math.sin(v)) for v in t]; Q=A([[(x,y,sg*4.6),(x,y,sg*6.6)] for x,y in P+[P[0]]]); s.grid('tron',Q,'#3f3c36',flip=sg<0); s.poly if 0 else s.add('tron',A([[(P[0][0],P[0][1],sg*6.6),(P[i][0],P[i][1],sg*6.6),(P[i+1][0],P[i+1][1],sg*6.6)][::sg] for i in range(1,len(P)-1)]),np.broadcast_to(A([0,0,1.*sg]),(len(P)-2,3,3)),None,'#4a463e'); [s.tube('tron',[(x,2.5,sg*6.5),(x,2.5,sg*7.1)],1.7,hx(c)*.8,8) for x in(-8,-4,0,4,8)]
    s.loft('son',s.ngon(4.6,10),[(.2,6.4),(0,7.4),(-.6,9.2),(-2,9.8)],c,-1,0,0,sub=9,cap=True); s.tube('son',[(3,8,0),(15,9,0)],[.7,.5],c,7); s.lathe('son',[(1.4,0),(1.3,.7),(0,.9)],-2,9.7,1.2,8,hx(c)*.85)
def gia_lai_l3(s):
    """Nha rong Tay Nguyen: mai tranh cao vut hinh luoi riu, san go tren cot, cau thang deo, cay neu; quang truong Dai Doan Ket o co ke o va phu dieu da phia sau"""
    M='#b0935e'; s.cell('hv',14,2.4,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#7a2a1c')]+[d.polygon([(W*(i/9),H*.5),(W*((i+.5)/9),H*.1),(W*((i+1)/9),H*.5),(W*((i+.5)/9),H*.9)],fill=('#e8d8a8','#1f1a16')[i%2]) for i in range(9)],9); s.cell('phen',6,7,phen('#b8935a','#7a5a34'),9); s.cell('cuatre',6,7,lambda d,W,H:[phen('#b8935a','#7a5a34')(d,W,H),d.rectangle((W*.2,H*.05,W*.8,H),fill='#241810')],9)
    g=s.ground('co','#6d9c44'); g.paint(('c',-14,4,44,.8),'dat','#cba274',rough=.5); g.paint(('path',[(-14,30),(-8,46),(0,62)],8),'dat','#cba274',rough=.3)
    g.paint(('r',22,-26,74,50),'gach','#c98a72',11,edge='#d9d0c0'); 
    for i in range(4):
        for j in range(6): g.paint(('r',24.6+i*12.2,-23.6+j*12.2,24.6+i*12.2+10,-23.6+j*12.2+10),'co','#79b04a',soft=.2)
    with s.at(-16,0,-6,-6):
        W,D=46.,22.; y=9.
        for x in(-19,-9.5,0,9.5,19):
            for z in(-8.4,8.4): s.lathe('go',[(1.2,0),(1.1,6),(1.5,8.4)],x,0,z,8,'#6d4c32')
        s.box('go',0,y-.7,0,W+8,1.4,D+3,'#7d5a3a',sub=8,bot=True); s.box('go',0,y-.4,D/2+5.4,W+2,1,9,'#8a6644',sub=8,bot=True); [s.lathe('go',[(.8,0),(.8,y)],x,0,D/2+8.6,7,'#6d4c32') for x in(-20,-7,7,20)]
        # vach
        s.box('go',0,y+.7,0,W-2,7.4,D-3,'#7a5a38',sub=9,top=False); n=7; [s.pic('cuatre' if i==3 else 'phen',-(W-2)/2+(i+.5)*(W-2)/n,y+.8,D/2-1.4,(W-2)/n*.96,7) for i in range(n)]; [s.pic('phen',-(W-2)/2+(i+.5)*(W-2)/n,y+.8,-D/2+1.4,(W-2)/n*.96,7,r=180) for i in range(n)]; [s.pic('phen',sg*(W/2-.9),y+.8,z,8.6,7,r=90*sg) for sg in(-1,1) for z in(-4.6,4.6)]; [s.pic('hv',-15+i*15,y+6.2,D/2-1.2,14.6,1.8) for i in range(3)]
        s.rail([(-W/2-3.4,D/2+9.4),(-6,D/2+9.4)],y+.6,3,'#8a6644',cell='contien',post='#6d4c32',every=9,knob=False,pw=.8,pm='go'); s.rail([(6,D/2+9.4),(W/2+3.4,D/2+9.4)],y+.6,3,'#8a6644',cell='contien',post='#6d4c32',every=9,knob=False,pw=.8,pm='go')
        # mai cao: hai mai lon hoi vong, dinh hep hon day, hai dau hoi doc
        H=50.; y0=y+6.4; nv=8; nu=8; v=np.linspace(0,1,nv+1)
        hw=lambda t:(W/2+5)*(1-t)+(W/2-5.6)*t+1.6*np.sin(t*pi)*-1; hd=lambda t:(D/2+4.4)*(1-t)**1.25+.5
        for sg in(-1,1):
            P=np.stack([np.stack([u*hw(v),y0+(H+3.4*u*u*v)*v**.92,sg*hd(v)*(1-.12*u*u*(1-v))],1) for u in np.linspace(-1,1,nu+1)]); U=np.stack([P[...,0],-np.broadcast_to(np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P[nu//2],axis=0),axis=1))]),P.shape[:2])],2); s.grid('tranh',P,M,U,smooth=True,flip=sg<0); Q=P.copy(); Q[...,1]-=1.4; Q[...,2]*=.94; s.grid('go',Q[:,:3],'#5a4228',flip=sg>0); s.grid('tranh',np.stack([Q[:,0],P[:,0]],1),hx(M)*.7,flip=sg<0)
        for sg in(-1,1):
            P=np.stack([np.stack([sg*(hw(v)+0*v),y0+(H+3.4*v)*v**.92,w*hd(v)*.88],1) for w in np.linspace(-1,1,5)]); U=np.stack([P[...,2],-P[...,1]],2); s.grid('tranh',P,hx(M)*.94,U,smooth=True,flip=sg>0)
        t=np.linspace(-1,1,9); s.tube('tranh',[(u*hw(1.),y0+H+3.4*u*u+.4,0) for u in t],1.2,hx(M)*.8,6); [s.bar('go',(u*hw(1.),y0+H+3.4*u*u+.6,0),(u*hw(1.)+.3,y0+H+3.4*u*u+4.4,0),.4,'#e4d8b8') for u in t]; [s.lathe('son',[(0,0),(.7,.6),(0,1.6)],u*hw(1.)+.3,y0+H+3.4*u*u+4,0,5,'#c0392b') for u in t[::2]]
        for x in(-10,10): # cau thang deo go nguyen khoi
            s.bar('go',(x,0,D/2+16),(x,y+.4,D/2+9.8),2.4,'#7a583a',h=1); [s.box('go',x,1+i*2,D/2+15.4-i*1.45,2.8,.5,1.2,'#a07a50') for i in range(5)]
        s.stairs('go',0,0,y+.6,D/2+17,D/2+9.6,7,6,'#8a6644')
    # cay neu
    with s.at(-52,0,28): s.tube('go',[(0,0,0),(0,22,0),(1,38,0),(4,44,0)],[.7,.5,.4,.2],'#d9c08a',6); [s.lathe('son',[(1.4,0),(1.6,.6),(1.4,1.4)],0,8+i*7,0,8,('#c0392b','#1f1a16','#e8d8a8','#c0392b')[i]) for i in range(4)]; [s.bar('son',(4,44,0),(4+dx,37,dz),.16,'#c0392b') for dx,dz in((0,0),(1.6,.8),(-1.4,.6))]; s.lathe('go',[(3.4,0),(3.2,1),(2.8,1.4)],0,0,0,10,'#8a6644')
    # phu dieu da + co
    with s.at(48,0,-42):
        x=np.linspace(-26,26,15); top=9+3.4*np.sin(x*.32)+np.abs(x)*.12; s.loft('da',s.rect(58,10),[(.6,0),(0,.6),(0,1.6)],'#b5b0a5',sub=9,cap=True); s.silh('datho',[(-27,1.6)]+[(a,1.6+b) for a,b in zip(x,top)]+[(27,1.6)],'#a3a19a',3.4); r=s.r
        for i in range(12): s.blob('datho',-24+i*4.4,3.4+r.uniform(0,3),1.7,1.9,'#aaa8a1',i,1.3,1,.2)
    s.flag(48,0,-30,44,15); 
    # chieng, che ruou can
    [s.lathe('datho',[(1.3,0),(2.2,1.6),(2.4,3.4),(1.3,4.8),(1.6,5.4),(1.1,5.2)],x,0,z,10,c) for x,z,c in((-34,24,'#5f4230'),(-29,27,'#6d4c36'),(-24,25,'#57402f'))]; [s.tube('go',[(x,4,z),(x+1,8,z+.6),(x+3,9,z+1.4)],.2,'#d9c08a',4) for x,z in((-34,24),(-29,27))]
    with s.env():
        canh(s,[(-66,-44,1.25),(-40,-54,1.1),(-8,-56,1.1),(14,-52,1.),(-70,2,1.),(72,-54,.8),(-66,48,.9),(16,50,.7)],33,13,tr=1.6); [s.pine(22+i*13,54,13,3.4,'#4a7a45',seed=i,tiers=3) for i in range(5)]
