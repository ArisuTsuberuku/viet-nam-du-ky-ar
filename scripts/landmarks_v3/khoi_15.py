from mau import *
from khoi_11 import oto,xemay
from khoi_14 import _doicay
def son_la_l3(s):
    """Thuy dien Son La: dap be tong trong luc chan ngang thung lung, muoi hai khoang xa tran co cua van, cau truc dam cam tren dinh, sau ong ap luc va nha may mai xanh duoi chan dap, ho nuoc phia sau"""
    B='#c9c5ba'; zd=-14.; H=44.; y0=2.
    s.cell('van',7,9,lambda d,W,H_:[d.rectangle((0,0,W,H_),fill='#5a6a72')]+[d.rectangle((W*.06,H_*(i+.1)/6,W*.94,H_*(i+.8)/6),fill='#7d8f98') for i in range(6)],7); s.cell('nha',12,5,lambda d,W,H_:[d.rectangle((0,0,W,H_),fill='#e9e4d6')]+[d.rectangle((W*(i+.14)/6,H_*(j*.46+.12),W*(i+.86)/6,H_*(j*.46+.42)),fill='#6f8f9c') for i in range(6) for j in(0,1)],8); s.cell('chu',30,2.8,bien('THỦY ĐIỆN SƠN LA','#e9e4d6','#1f5a8a','#e9e4d6',serif=False),12)
    def h_(X,Z): 
        k=np.clip((np.abs(X)-40)/34,0,1); n=2.2*np.sin(X*.19+Z*.11)+1.8*np.sin(Z*.23-X*.07); back=np.clip((-Z-0)/30,0,1); return k**1.25*(46+16*back+n*2.2)*(1-.30*np.clip((Z-10)/52,0,1))+np.clip(k*8,0,1)*2-1.5*(k<=0)
    def mau_(X,Z,Y,sl):
        y=Y[...,None]; g=hx('#6f9a48'); f=hx('#4f7f3a'); d=hx('#b58a5a'); da=hx('#a59a86'); t=np.clip((y-14)/26,0,1); c=g*(1-t)+f*t; r=(np.sin(X*.31+Z*.17)+np.sin(Z*.29-X*.13))[...,None]; c=np.where(r>1.15,d,c); k=np.clip((sl[...,None]-1.5)/.6,0,1); return c*(1-k)+da*k
    s.terrain(h_,mau_,nx=34,nz=26,m='co',skirt='#8a7456',base=-4.5)
    # nuoc ho va song ha luu
    X=np.linspace(-78,78,16); yh=y0+H*.80; Z=np.linspace(zd-6,-62,6); s.grid('nuoc',np.stack([np.stack([X,X*0+yh,X*0+z],1) for z in Z],1),'#4f8f86',ao=.3); Xs=np.linspace(78,-78,34); dy=np.minimum(h_(Xs,Xs*0-62.),yh); s.grid('nuoc',np.stack([np.stack([Xs,dy,Xs*0-62],1),np.stack([Xs,Xs*0+yh,Xs*0-62],1)],1),'#3f7a74',np.stack([np.stack([Xs,-dy],1),np.stack([Xs,Xs*0-yh],1)],1)); [s.grid('nuoc',np.stack([np.stack([Zs*0+sg*78,np.minimum(h_(Zs*0+sg*78,Zs),yh),Zs],1),np.stack([Zs*0+sg*78,Zs*0+yh,Zs],1)],1),'#3f7a74',flip=sg<0) for sg in(-1,1) for Zs in(np.linspace(zd-6,-62,8),) if (h_(Zs*0+sg*78,Zs)<yh).any()] 
    X=np.linspace(-46,46,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.35,X*0+z],1) for z in np.linspace(61.8,14,7)],1),'#8fa88a',ao=.3); s.quad('nuoc',(-44,-2,62),(44,-2,62),(44,.35,62),(-44,.35,62),'#7a957a',12)
    # than dap: mat cat hinh thang, moi don nguyen mot khoi
    W=132.; n=22; b=W/n; ov=range(3,11)      # khoang xa tran o ben trai
    prof=[(17,0),(12.5,H*.25),(7.4,H*.55),(3.4,H*.80),(3.0,H)]
    for i in range(n):
        x=-W/2+(i+.5)*b; c=hx(B)*(1.0 if i%2 else .95); tr=i in ov; pf=prof if not tr else [(20,0),(13.5,3.),(11.5,H*.22),(7.0,H*.52),(3.6,H*.70),(.6,H*.78)]
        for (d0,a0),(d1,a1) in zip(pf,pf[1:]): s.quad('da' if not tr else 'vua',(x-b/2,y0+a0,zd+d0),(x+b/2,y0+a0,zd+d0),(x+b/2,y0+a1,zd+d1),(x-b/2,y0+a1,zd+d1),c,13)
        if tr:
            s.box('vua',x-b/2,y0+H*.60,zd+1.,1.5,H*.40,10.,B,sub=12); s.pic('van',x+.2,y0+H*.76,zd+.4,b-1.4,H*.20) 
            if i in(4,5,8,9): Q=np.stack([np.stack([[x+u,y0+a+.35,zd+d+.45] for d,a in pf[::-1]]) for u in(b/2-.9,-b/2+.9)]); s.grid('nhua',Q,'#e4efee',None,smooth=True,flip=False); s.blob('nhua',x,1,zd+22,2.6,'#f4f8f6',i,.7,1,.2)
    s.box('vua',-W/2+7*b,y0+H*.60,zd+1.,1.5,H*.40,10.,B) if 0 else s.box('vua',-W/2+11*b,y0+H*.60,zd+1.,1.5,H*.40,10.,B,sub=12)
    s.quad('vua',(W/2,y0,zd-3),(-W/2,y0,zd-3),(-W/2,y0+H,zd-3),(W/2,y0+H,zd-3),B,13); s.box('vua',0,y0+H,zd+.6,W,1.4,9.4,'#dcd7ca',sub=12,bot=True); s.box('nhua',0,y0+H+1.4,zd+.6,W,.1,5.6,'#8d8f92'); [s.rail([(-W/2,zd+z),(W/2,zd+z)],y0+H+1.4,1.6,'#e4e0d4',cell='songsat',post='#e4e0d4',every=12,knob=False,pw=.6) for z in(-3.6,4.8)]
    # tuong ngan giua tran va nha may
    s.silh('vua',[],B) if 0 else None
    with s.at(-W/2+11*b+1,0,0): 
        P=[(zd+4,y0),(38,y0),(38,8),(22,10),(zd+8,y0+H*.55),(zd+4,y0+H*.6)]; 
        with s.at(0,0,0,-90): s.silh('vua',[(z,y) for z,y in P],B,1.8)
    # ong ap luc
    for i in range(6):
        x=6+i*9.4; t=np.linspace(0,1,8); Y=y0+H*.68*(1-t)+4*t; Zq=zd+np.interp(Y-y0,[q[1] for q in prof],[q[0] for q in prof])+1.4; s.tube('tron',np.stack([x+0*t,Y,Zq+1.2],1),2.8,'#f0ece0',10,ao=.35)
    # nha may
    s.box('vua',30,0,26,66,3,24,'#c4bfb2',sub=11); s.box('vua',30,3,24,62,11,15,'#e9e4d6',sub=11,top=False); [s.pic('nha',30+(i-2)*12.2,4,31.6,11.6,8.4) for i in range(5)]; s.pic('nha',61.1,4,24,12,8.4,r=90)
    s.loft('kim',s.rect(65,18),[(0,14),(0,15)],'#3f7fb0',30,0,24,sub=99); [s.quad('kim',(-2.5,15,24+sg*9) if sg>0 else (62.5,15,15),(62.5,15,24+sg*9) if sg>0 else (-2.5,15,15),(62.5,18,24) if sg>0 else (-2.5,18,24),(-2.5,18,24) if sg>0 else (62.5,18,24),'#4f93c4',99) for sg in(-1,1)]; [s.bar('kim',(x,15.3,24+sg*9),(x,18.3,24),.4,'#3a78a8') for x in range(0,62,6) for sg in(-1,1)]; [s.quad('vua',(x,14,24+sg*9),(x,14,24-sg*9),(x,17.9,24+.1*sg),(x,17.9,24-.1*sg),'#e9e4d6',99,both=True) for x,sg in((-2.4,-1),(62.4,1))]; s.pic('chu',30,14.4,33.2,34,2.9) if 0 else s.pic('chu',30,.4,38.1,30,2.4)
    for i in range(5): s.box('son',6+i*12,3,35.4,3,4.4,3,'#8a9aa2'); [s.tube('kim',[(5+i*12+k,7.4,35.4),(5+i*12+k,9.4,35.4)],.22,'#c98a4a',5) for k in(0,1,2)]
    # hai cau truc chan de mau cam tren dinh dap
    for x,c in((-24,'#e07a24'),(38,'#d8542a')):
        with s.at(x,y0+H+1.4,zd+.6):
            [s.bar('son',(a*4.6,0,q*4),(a*3.4,12,q*3.4),1.2,c) for a in(-1,1) for q in(-1,1)]; [s.bar('son',(-4,y,q*3.7),(4,y,q*3.7),.8,c) for y in(5.4,) for q in(-1,1)]; [s.bar('son',(a*4,5.4,-3.7),(a*4,5.4,3.7),.8,c) for a in(-1,1)]; s.box('son',0,12,0,9.4,1.8,9,c,bot=True); s.box('son',0,13.8,0,6.4,4,6,'#d9d5c9'); s.box('son',0,17.8,0,7,.6,6.6,'#6a7a82'); [s.bar('kim',(u,12,0),(u,4,0),.2,'#3a3f44') for u in(-.8,.8)]
    with s.env():
        r=np.random.default_rng(8); k=0
        while k<26:
            x,z=r.uniform(-75,75),r.uniform(-58,58); 
            if abs(x)<56 or (zd-7<z<zd+20 and abs(x)<66): continue
            y=float(h_(A([x]),A([z]))[0])
            if y<5: continue
            s.crown(x,y+2.4,z,r.uniform(3.4,5),('#4f8038','#5f9440','#457534','#d8b83a')[k%4 if k%7 else 3],'lanho',8,k*7,.8,core=.8); k+=1
        s.boat(-10,48,12,4,.4,'#2f5f9a',None); s.flag(66,16,40,20,11) if 0 else None; oto(s,-44+0,-14+.6,0,'#e8e8e4') if 0 else None
        with s.at(0,y0+H+1.5,zd+.6): oto(s,8,0,0,'#e8e8e4'); oto(s,-46,1,180,'#c0392b')
def ca_mau_l2(s):
    """Dien gio Bac Lieu: tua bin trang dung giua bien, canh vut xoan, cau dan be tong dai co coc, dai chan tru, bai boi rung ngap man"""
    W_='#f4f3ee'
    def y(X,Z): return .5*np.sin(X*.16+Z*.07)+.4*np.sin(Z*.21-X*.05)
    s.sea('#4f98a0','#a5c9b0',fn=lambda X,Z:1.2+y(X,Z)*.9 if 0 else (Z-38+4*np.sin(X*.07))/26,side='#2f6b74',y=2.) if 0 else None
    X=np.linspace(-78,78,16); Z=np.linspace(62,-62,13); P=np.stack([np.stack([X,2+y(X,X*0+z),X*0+z],1) for z in Z],1); d=np.clip((P[...,2]-30+5*np.sin(P[...,0]*.07))/26,0,1)[...,None]; C=hx('#3f8d99')*(1-d)+hx('#8fb89a')*d; s.grid('nuoc',P,C,P[...,[0,2]],smooth=True)
    for a,b in(((-78,62),(78,62)),((78,62),(78,-62)),((78,-62),(-78,-62)),((-78,-62),(-78,62))): t=np.linspace(0,1,14); xx=a[0]+(b[0]-a[0])*t; zz=a[1]+(b[1]-a[1])*t; yy=2+y(xx,zz); s.grid('nuoc',np.stack([np.stack([xx,xx*0-4.5,zz],1),np.stack([xx,yy,zz],1)],1),'#2f7480',None,smooth=False)
    def canh_quat(L,seed=0):
        """mot canh: goc tron, mat canh khi dong hoc xoan, mui nhon"""
        t=np.linspace(0,1,9); ch=np.interp(t,[0,.08,.2,.5,1],[1.3,1.6,3.4,2.1,.35]); th=np.interp(t,[0,.12,.3,1],[1.2,1.0,.55,.10]); tw=np.radians(np.interp(t,[0,.2,1],[24,16,1])); q=[(-.32,0),(-.1,.5),(.25,.42),(.68,0),(.25,-.36),(-.1,-.46),(-.32,0)]
        return np.stack([np.stack([[ch[i]*u*math.cos(tw[i])-th[i]*v*math.sin(tw[i]),1.6+L*t[i],ch[i]*u*math.sin(tw[i])+th[i]*v*math.cos(tw[i])] for i in range(9)]) for u,v in q])
    def tuabin(x,z,h,L,r,k=1.,ph=20):
        with s.at(x,0,z):
            [s.tube('vua',[(3.4*k*math.sin(a),-3.6,3.4*k*math.cos(a)),(3.4*k*math.sin(a),5.4,3.4*k*math.cos(a))],.7*k,'#b5ada0',6) for a in np.arange(6)*pi/3]; s.lathe('vua',[(5*k,0),(5*k,1.6),(4.6*k,2),(0,2)],0,4.6,0,14,'#cfc9bb'); t=np.linspace(0,1,7); s.lathe('son',[((2.3-1.0*u)*k,h*u) for u in t],0,6.6,0,14,W_); [s.lathe('son',[((2.32-1.0*u)*k,0),((2.32-1.0*u)*k,.5)],0,6.6+h*u,0,14,'#d9d8d2') for u in(.34,.67)]; s.box('son',0,6.8,2.2*k,1.3*k,2.6*k,.5,'#7d8a90')
            with s.at(0,6.6+h+1.1*k,0,r,k):
                P=[(0,0,z_) for z_ in(-5.4,-4.8,-1,2.2,2.9)]; s.tube('son',P,[.9,1.5,1.7,1.6,1.2],W_,10,k=1.05); s.box('son',0,1.5,-3.4,1.2,.9,1.6,'#d9d8d2'); s.tube('den',[(0,1.9,-4.6),(0,2.9,-4.6)],.24,'#ff6a4a',5)
                s.lathe('son',[(1.5,0),(1.45,.8),(1.0,1.8),(0,2.5)],0,0,0,12,W_) if 0 else s.tube('son',[(0,0,2.8),(0,0,3.8),(0,0,4.8),(0,0,5.5)],[1.55,1.5,1.05,.2],W_,12)
                B=canh_quat(L/k)
                for j in range(3):
                    R=rz(ph+120*j); Q=(B@R.T)+A([0,0,3.9]); s.grid('son',Q,np.broadcast_to(np.where((np.arange(9)==7)[None,:,None],hx('#d8483a'),hx(W_)),Q.shape),None,smooth=True,flip=False); s.grid('son',Q[:,-1:].repeat(2,1)*1.0,W_,None) if 0 else None
    T=((0,14,78,34,0,1.15,14),(-50,-6,64,27,8,.95,42),(48,-10,66,28,-6,.98,78),(-22,-42,52,22,4,.8,5),(26,-46,54,22,-4,.8,60),(66,-48,44,18,0,.68,30),(-66,-50,42,17,0,.66,95))
    for t in T: tuabin(*t)
    # cau dan
    def cau(a,b,w=3.6,n=10):
        a,b=A(a,float),A(b,float); d=nrm(b-a); q=A([-d[1],d[0]]); s.bar('vua',(a[0],5.4,a[1]),(b[0],5.4,b[1]),w,'#d5cfc0',h=.9,sub=14); L=np.linalg.norm(b-a); m=max(2,int(L/11))
        for i in range(m+1): p=a+(b-a)*i/m; [s.tube('vua',[(p[0]+q[0]*k,-3.6,p[1]+q[1]*k),(p[0]+q[0]*k,5,p[1]+q[1]*k)],.42,'#b5ada0',5,cap=False) for k in(-1.2,1.2)]
        for k in(-1,1): e=q*w*.47*k; s.rail([(a[0]+e[0],a[1]+e[1]),(b[0]+e[0],b[1]+e[1])],5.8,1.5,'#eef0ee',cell='songsat',post='#eef0ee',every=11,knob=False,pw=.35)
    cau((2,60),(2,19)); cau((-74,8),(74,8)) if 0 else None; cau((-5,14),(-46,-4)); cau((5,14),(44,-8)); cau((-48,-10),(-24,-38)); cau((48,-14),(28,-42))
    s.box('vua',2,4.9,58,18,1,8,'#cfc9bb',bot=True); s.box('vua',7,5.9,58,5,4,5,'#f4efe0'); s.roof(s.rect(7,7),s.rect(1,1),9.9,2.6,'#b5482f',x=7,z=58,lift=0,cong=1.05,nv=2,dao=False,nu0=2)
    with s.env():
        # bai boi va rung ngap man o hai goc truoc
        for sg in(-1,1):
            a=np.linspace(0,1,9); P=[(sg*78,34)]+[(sg*(78-(46+6*math.sin(q*5))*q),34+22*q**.8+2*math.sin(q*9)) for q in a[1:]]+[(sg*32,62),(sg*78,62)]; s.poly('co',P,3.1,'#8a9a58',sub=16); s.loft('datho',P,[(0,-2),(0,3.1)],'#8a7456',sub=99) 
            r=np.random.default_rng(3+sg)
            for i in range(9): x=sg*r.uniform(44,74); z=r.uniform(44,59); s.crown(x,7.6,z,r.uniform(4,5.6),('#5a8a45','#4a7a3c','#6a9a4a')[i%3],'lanho',9,i+20*sg+30,.8,core=.8); [s.tube('go',[(x+1.6*math.cos(q),2.6,z+1.6*math.sin(q)),(x,6,z)],.22,'#6b4c33',3,cap=False) for q in(0,2.1,4.2)]
        s.boat(-24,38,16,20,2.2,'#2f6f9a',None); s.boat(28,30,13,-24,2.2,'#c0452f',None); s.boat(58,14,12,8,2.2,'#7a4a2c')
def can_tho_l3(s):
    """Cho noi Cai Rang: ghe lon cho trai cay cam cay beo, xuong nho, song nau phu sa, ben Ninh Kieu lat gach co hang dua va nha mai ngoi, cau vom di bo"""
    s.cell('mat',9,8,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#efe2c0'),d.rectangle((0,0,W,H*.12),fill='#b5482f'),d.rectangle((W*.08,H*.42,W*.92,H),fill='#6a4a34'),d.rectangle((W*.14,H*.48,W*.48,H*.98),fill='#8fa8a0'),d.rectangle((W*.54,H*.48,W*.86,H*.98),fill='#a5744a')]+[d.rectangle((W*(.1+i*.2),H*.17,W*(.24+i*.2),H*.35),fill='#5a7a70') for i in range(4)],8); s.cell('chu',20,2.6,bien('CHỢ NỔI CÁI RĂNG','#b5321f','#f8e4a0','#f0c84a'),12); s.cell('soc',10,3,lambda d,W,H:[d.rectangle((W*i/10,0,W*(i+1)/10,H),fill='#d8483a' if i%2 else '#f4efe0') for i in range(10)],6)
    N_='#a58f62'
    def y(X,Z): return .35*np.sin(X*.2+Z*.1)+.3*np.sin(Z*.27-X*.08)
    X=np.linspace(-78,78,16); Z=np.linspace(62,-30,9); P=np.stack([np.stack([X,.8+y(X,X*0+z),X*0+z],1) for z in Z],1); s.grid('nuoc',P,N_,P[...,[0,2]],smooth=True)
    for a,b in(((-78,62),(78,62)),((78,62),(78,-30)),((-78,-30),(-78,62))): t=np.linspace(0,1,14); xx=a[0]+(b[0]-a[0])*t; zz=a[1]+(b[1]-a[1])*t; s.grid('nuoc',np.stack([np.stack([xx,xx*0-4.5,zz],1),np.stack([xx,.8+y(xx,zz),zz],1)],1),'#8a754c',None)
    # bo ke
    s.box('da',0,-4.5,-46,156,9.5,32,'#b5ab9b',sub=12,topm='gach',topc='#cf9a7c'); s.box('vua',0,5,-30.8,156,.8,1.6,'#e4dcc8',sub=14); s.rail([(-77,-31),(77,-31)],5.8,2.8,'#e9e2d0',cell='contien',post='#e9e2d0',every=13,pw=1.2,knob=True)
    # day nha ben cho
    for x,w,h,c in((-58,26,9,'#f0dfb0'),(-28,28,11,'#d8e4d4'),(30,30,10,'#f0c8a8'),(62,24,9,'#d4e0ea')):
        with s.at(x,5,-51): s.box('vua',0,0,0,w,h,15,c,sub=10,top=False); n=int(w/9); [s.pic('mat',(i-(n-1)/2)*w/n,0,7.6,w/n*.94,h*.94) for i in range(n)]; s.roof(s.rect(w+4,20),s.rect(w-6,.8),h-.2,6.4,('#b5482f','#a85038')[int(w)%2],lift=0,cong=1.08,sub=7,nv=2,hip='#c98a62',hipr=.5,dao=False,nu0=2); s.quad('at',(-w/2,h*.62,11.4),(w/2,h*.62,11.4),(w/2,h*.86,7.6),(-w/2,h*.86,7.6),'#ffffff',99,uv=s.uv('soc'),both=True)
    with s.at(1,5,-38): s.box('go',0,8,0,24,3.4,.9,'#8a2a1c'); s.pic('chu',0,8.3,.5,22,2.8); [s.col('go',sg*11,0,0,.8,11.4,'#8a2a1c',7,'#c9c0ae') for sg in(-1,1)]; mainho(s,0,11.4,0,27,5,3,'#b5482f',bo='#e0c27a',lift=1.2,noc=22)
    # cau tau go
    s.box('go',0,2.4,-22,8,.7,18,'#8a6240',sub=10,bot=True); [s.tube('go',[(x,-3,z),(x,4.4,z)],.45,'#6b4c33',5) for x in(-4,4) for z in(-28,-21,-14)]; s.stairs('da',0,0,3,-30+0,-31,8,3,'#cfc6b4') if 0 else None
    def ghe(x,z,L,r,c,hang,mui=True,beo=True,c2='#c98a4a'):
        """ghe cho hang mui go: than cong hai dau, vach son, khoang trai cay, mui, cay beo"""
        with s.at(x,.8,z,r,1.22):
            t=np.linspace(-1,1,11); wd=L*.155*np.clip(1-np.abs(t)**3.2,0,1)**.7+.25; top=2.6+2.4*np.abs(t)**2.6; bot=-.7+1.6*np.abs(t)**3
            for sg in(-1,1): Q=np.stack([np.stack([[t[i]*L/2,q,sg*w_] for i in range(11)]) for q,w_ in()]) if 0 else np.stack([np.stack([[t[i]*L/2*(1-.05*(1-k)),bot[i]+(top[i]-bot[i])*k,sg*wd[i]*(.62+.38*k)] for k in(0,.55,.8,1)]) for i in range(11)]); s.grid('son',Q[:,:3],np.broadcast_to(np.stack([hx('#7a5238'),hx(c),hx(c)])[None],Q[:,:3].shape),None,smooth=True,flip=sg<0,ao=.55); s.grid('son',Q[:,2:],'#f2e8cc',None,smooth=True,flip=sg<0,ao=.55); I=Q.copy(); I[...,2]*=.90; s.grid('go',I[:,1:],'#d8a870',None,flip=sg>0)
            P=[(t[i]*L/2*.97,wd[i]*.86) for i in range(11)]+[(t[i]*L/2*.97,-wd[i]*.86) for i in range(9,0,-1)]; s.poly('go',P,1.5,'#e0b47c',sub=9); [s.tube('go',[(t[i]*L/2,top[i]+.1,sg*wd[i]) for i in range(11)],.32,c2,4) for sg in(-1,1)]
            for sg in(-1,1): [s.tube('tron',[(sg*L*.42,3.6+.8,b*(wd[1]-.1)),(sg*L*.42,3.6+.8,b*(wd[1]+.12))],.62,'#f6f2e4',8) for b in(-1,1)] if sg>0 else None
            rr=np.random.default_rng(int(L*7+x))
            for k,(u,cc) in enumerate(hang):
                for q in range(7): a=rr.uniform(0,2*pi); d_=rr.uniform(0,1)**.6; s.blob('tron',u*L/2+d_*L*.07*math.cos(a),2.3+(1-d_)*1.9,d_*L*.09*math.sin(a),L*.026,cc,k*9+q,.9,1,.04) 
            if mui:
                w=L*.13; a=np.linspace(-1,1,7); Q=np.stack([np.stack([[xx,2.6+4.4*math.cos(b*pi/2)**.6+1.0,w*1.16*b] for b in a]) for xx in(-L*.40,-L*.24,-L*.08)]); s.grid('tranh',Q,'#f0d090',Q[...,[0,2]],smooth=True,flip=True); s.grid('tranh',Q-A([0,.3,0]),'#8a6a40',Q[...,[0,2]],smooth=True,flip=False); [s.tube('go',[Q[i][k] for k in range(7)],.24,'#8a6240',3) for i in(0,2)]; [s.box('go',xx,1.6,sg*w*1.1,.4,2.2,.4,'#6b4c33') for xx in(-L*.39,-L*.09) for sg in(-1,1)]
            if beo:
                h=20.; bx=L*.34; s.tube('go',[(bx,1.5,0),(bx+.6,h,0)],[.3,.16],'#c9a868',5); [s.blob('tron',bx+.3+rr.uniform(-.3,.5),h-1.2-j*2.2,rr.uniform(-.5,.5),.95,hang[j%len(hang)][1],j,1,1,.05) for j in range(4)]; s.tube('la' if 0 else 'co',[(bx+.6,h,0),(bx+1.4,h+1.4,.2)],[.3,.1],'#6f9a45',3)
            # nguoi doi non la
            for u,cc in((-.46,'#4a6f9a'),(.12,'#a84a6a')): s.lathe('tron',[(1,0),(.95,1.6),(.6,2.8),(0,3)],u*L/2,1.7+(1.2 if u<-.4 else 0),L*.07 if u>0 else 0,7,cc); s.blob('tron',u*L/2,5.3+(1.2 if u<-.4 else 0),L*.07 if u>0 else 0,.66,'#d8a880',1,1,1,0); s.lathe('tranh',[(1.7,0),(0,1.4)],u*L/2,5.6+(1.2 if u<-.4 else 0),L*.07 if u>0 else 0,9,'#e4cf98')
    ghe(-34,22,50,8,'#2f6f8a',((.02,'#e8a02a'),(.24,'#d8482a'),(.44,'#8fb03a'))); ghe(30,14,46,-10,'#a83a2a',((.02,'#7fae3a'),(.24,'#e8c23a'),(.44,'#d8682a'))); ghe(8,46,36,4,'#3f7f4a',((-.2,'#e8a02a'),(.06,'#7a3a6a'),(.3,'#8fb03a')),mui=False); ghe(-52,48,24,-14,'#8a6240',((-.1,'#d8482a'),(.22,'#7fae3a')),mui=False,beo=False); ghe(58,44,26,16,'#2f5f9a',((-.1,'#e8c23a'),(.22,'#d8482a')),mui=False,beo=False); ghe(-2,-3,20,-16,'#c07a3a',((-.1,'#8fb03a'),(.22,'#e8a02a')),mui=False,beo=False)
    with s.env():
        [s.palm(x,-35,h,9,seed=int(x)+90,y=5,lean=2) for x,h in((-70,24),(-44,27),(18,26),(46,24),(72,27))]; [s.lamp(x,-34,17,y=5) for x in(-56,-28,32,58)]
        for x,z in((-68,54),(70,24),(66,58)): [s.crown(x+dx,1.3,z+dz,1.8,'#6a9a45','lanho',6,seed=int(x*2+dx*3),sq=.35,core=.7) for dx,dz in((0,0),(3,1.4),(-2.6,1.8))]
        [xemay(s,x,-41,r,c) for x,r,c in()]; 
def lam_dong_l3(s):
    """Quang truong Lam Vien: nha hat hoa da quy canh kinh vang xoan, nu atiso kinh xanh vang xoan; san lat rong, ho Xuan Huong, doi thong"""
    def tam(c0,c1,k):
        def f(d,W,H):
            r=np.random.default_rng(k); d.rectangle((0,0,W,H),fill='#8a5a1c' if c0[1]=='d' or c0[1]=='e' else '#2a4a30'); n=8
            for i in range(n):
                for j in range(n): t=r.uniform(0,1); c=tuple(int(a*(1-t)+b*t) for a,b in zip(*[[int(q[1+2*z:3+2*z],16) for z in range(3)] for q in(c0,c1)])); d.polygon([(W*(i+.05)/n,H*(j+.05)/n),(W*(i+.95)/n,H*(j+.05)/n),(W*(i+.95)/n,H*(j+.95)/n),(W*(i+.05)/n,H*(j+.95)/n)],fill=c)
        return f
    s.cell('vang',14,14,tam('#e8a420','#f8c84a',3),9); s.cell('kinh',12,12,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#2f6a62')]+[d.polygon([(W*i/4,H*j/4),(W*(i+1)/4,H*j/4),(W*(i+(j%2))/4,H*(j+1)/4)],fill=('#4f948a','#3f8078','#63a89c')[(i+j)%3]) for i in range(4) for j in range(4)]+[d.line((W*i/4,0,W*i/4,H),fill='#dfe8e2',width=6) for i in range(5)]+[d.line((0,H*i/4,W,H*i/4),fill='#dfe8e2',width=6) for i in range(5)],8)
    s.cell('xanh',12,12,tam('#7f9a1c','#c8cc3a',5),8); s.cell('cua',10,5,cua_kinh('#d5d8da','#2f4a50',4,1,'#4f737c'),7)
    def zh(x): return -40+4*np.sin(x*.05+1)
    g=s.ground('co','#6fa548'); g.paint(('p',[(-78,-30),(78,-30),(78,62),(-78,62)]) if 0 else ('r',-78,-28,78,62),'lat','#d3cdc0',12); g.paint(('c',-26,4,45,.86),'co','#74aa4a',edge='#e4dfd4',ew=1.6); g.paint(('c',46,24,25),'co','#74aa4a',edge='#e4dfd4',ew=1.4); g.paint(('path',[(-8,62),(-4,40),(10,26),(24,40),(30,62)],4),'lat','#e9e2d2',9); g.paint(('r',-78,50,78,62),'nhua','#8b8e92',edge='#dcd8cc'); g.flowers(('c',46,24,24),['#e8508a','#e8c84a','#f4f0e4','#8a5ab5'],.10); g.flowers(('c',-26,4,44,.86),['#e8c84a','#f0a82a'],.05)
    X=np.linspace(-78,78,14); zz=zh(X); s.grid('nuoc',np.stack([np.stack([X,X*0+.35,q],1) for q in(zz,(zz-62)/2,X*0-62)],1),'#4f8f9c',ao=.5); s.tube('vua',[(x,.5,zh(x)+.3) for x in np.linspace(-77.5,77.5,14)],.7,'#d5cdbd',5)
    # --- hoa da quy: vom bau duc, tam canh kinh vang xoan tu chan len dinh lech
    with s.at(-26,.8,4,-12):
        a_,b_,h_=37.,28.,31.; s.loft('vua',[(a_*1.04*math.cos(q),b_*1.04*math.sin(q)) for q in np.linspace(0,2*pi,25)[:-1]],[(1,-.8),(1,.8),(0,1)],'#d9d5c9',sub=16,cap=True)
        def vom(q,t,e=0): r=np.cos(t*pi/2)**.72; y=(h_+e)*np.sin(t*pi/2)**.92; return np.stack(np.broadcast_arrays((a_+e)*r*np.cos(q)+4.*t,y+1,(b_+e)*r*np.sin(q)),-1)
        q=np.linspace(0,2*pi,25); t=np.linspace(0,1,8); u0,v0,u1,v1=s.uv('kinh')
        for i in range(24):
            for j in range(7): P=vom(q[i:i+2][:,None],t[j:j+2][None]); s.grid('at',P,'#ffffff',np.stack([np.stack([[u0+(u1-u0)*k,v1+(v0-v1)*l] for l in(0,1)]) for k in(0,1)]),flip=True) if j<5 or 1 else None
        n=8; u0,v0,u1,v1=s.uv('vang')
        for k in range(n):
            t=np.linspace(.10,1.,10); c=k*2*pi/n+1.15*t; hw=np.interp(t,[.10,.24,.5,.8,1],[.02,.26,.40,.42,.42]); w=np.linspace(-1,1,5)
            P=np.stack([vom(c+hw*x-.0,t,2.0+1.5*(x+1)/2) for x in w]); L=np.linspace(0,1,10); 
            for i in range(4):
                for j in range(9): s.grid('at',P[i:i+2,j:j+2],'#ffffff',np.stack([np.stack([[u0+(u1-u0)*((i+aa)/4),v1+(v0-v1)*(((j+bb)%4.0001)/4 if j%4+bb<=4 else 1)] for bb in(0,1)]) for aa in(0,1)]),flip=True)
            s.tube('son',P[-1],.55,'#5a3a14',4); s.tube('son',P[0],.45,'#7a4f1a',4)
        s.box('vua',0,0,b_+2,16,7,8,'#e9e4d8',sub=12); s.pic('cua',0,.6,b_+6.1,13,5.6); s.box('son',0,7,b_+3,19,.8,11,'#c98a2a',bot=True)
    # --- nu atiso: bup kinh xanh vang, bay dai xoan
    with s.at(46,.6,24):
        def bup(q,t,e=0): r=(np.interp(t,[0,.12,.3,.5,.7,.86,1],[10.5,13.6,15.4,14.6,11.4,6.6,1.4])+e); return np.stack(np.broadcast_arrays(r*np.sin(q),1+35*t+0*q,r*np.cos(q)),-1)
        s.lathe('vua',[(16,0),(16,1),(0,1)],0,0,0,24,'#d9d5c9'); t=np.linspace(0,1,12); n=9
        for k in range(n):
            u0,v0,u1,v1=s.uv('xanh' if k%2 else 'kinh') ; c=k*2*pi/n+2.4*t; hw=pi/n*1.06; w=np.linspace(-1,1,3); P=np.stack([bup(c+hw*x,t,.9*(x+1)/2 if k%2 else 0) for x in w])
            for i in range(2):
                for j in range(11): s.grid('at',P[i:i+2,j:j+2],'#ffffff',np.stack([np.stack([[u0+(u1-u0)*((i+aa)/2),v1+(v0-v1)*((j%2+bb)/2)] for bb in(0,1)]) for aa in(0,1)]),flip=False)
            s.tube('kim',P[-1],.34,'#5f7320',4)
        s.lathe('son',[(1.5,0),(.8,2),(0,3.4)],0,35.6,0,8,'#8a9a2a'); s.pic('cua',0,1,14.6,7,4.4) 
    with s.env():
        s.sc if 0 else [s.pine(x,z,h,h*.27,('#3f6f42','#4a7a45')[i%2],seed=i,tiers=4) for i,(x,z,h) in enumerate(((-72,40,26),(-60,46,22),(74,-20,28),(66,-26,24),(-74,-24,26),(20,-24,22),(12,-27,18),(74,46,20)))]
        for i in range(5): s.lathe('kim',[(.3,0),(.2,9)],-2+i*7,0,44,6,'#d5d8da'); s.flag(-2+i*7,0,44,13,6,col=('#c0392b','#e8b83a','#2f7f6a','#c0392b','#2f5f9a')[i],star=i in(0,3),ph=i)
        oto(s,-44,56,0,'#e8e8e4','xe'); oto(s,18,56,0,'#c0392b'); oto(s,58,56,180,'#e8b83a'); [s.lamp(x,48,20,two=True) for x in(-34,40)]
        for x,z,c in((12,30,'#2f5f9a'),(17,34,'#c0392b'),(6,40,'#e8e4da'),(24,46,'#e8b83a'),(-14,44,'#5a8f4a')): s.lathe('tron',[(1.1,0),(.9,2.4),(.5,3.6),(0,3.8)],x,.1,z,7,c); s.blob('tron',x,4.5,z,.7,'#d8a880',1,1,1,0)
        with s.at(-30,.4,-52,10): s.lathe('vua',[(2.2,0),(3,.8),(0,1)],0,0,0,8,'#f4f7f9'); s.tube('vua',[(2.4,.8,0),(3.4,2.4,0),(2.8,3.8,0),(3.8,4,0)],[.5,.36,.34,.3],'#f4f7f9',5)
