"""Ba điểm cực dựng lại theo cùng kiểu với các khối địa danh: Lũng Cú (Bắc), mốc số 0 A Pa Chải (Tây), mũi Cà Mau (Nam).
python diem_cuc.py [cuc_bac ...] --out thu_muc"""
import sys
from mau import *
from o_chuc_nang import nguoi
from san_bay import nang
def ve_trong(d,W,H):
    """mat trong dong: sao nhieu canh, vanh hoa van"""
    d.rectangle((0,0,W,H),fill='#6b4a26'); c=W/2; [d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),fill=f) for r,f in((.98,'#c99a4e'),(.90,'#7c5628'),(.86,'#b98a42'),(.68,'#6f4c22'),(.64,'#c39448'),(.44,'#7c5628'),(.40,'#b98a42'))]
    for i in range(24): a=2*pi*i/24; d.ellipse((c+math.cos(a)*c*.77-c*.05,c+math.sin(a)*c*.77-c*.05,c+math.cos(a)*c*.77+c*.05,c+math.sin(a)*c*.77+c*.05),fill='#6f4c22')
    for i in range(16): a=2*pi*i/16; d.line((c+math.cos(a)*c*.46,c+math.sin(a)*c*.46,c+math.cos(a+.16)*c*.62,c+math.sin(a+.16)*c*.62),fill='#7c5628',width=max(1,int(c*.03)))
    P=[(c+math.cos(2*pi*i/24)*c*(.36 if i%2==0 else .13),c+math.sin(2*pi*i/24)*c*(.36 if i%2==0 else .13)) for i in range(24)]; d.polygon(P,fill='#f0cf84')
def _rung(s,fn,vung,n,r0=(3.6,5.6),cols=('#4f8038','#5f9440','#457534','#6fa045'),seed=5,m='lanho'):
    """rung thap phu suon nui: vung(x,z) -> co trong khong"""
    r=np.random.default_rng(seed); k=0; g=0
    while k<n and g<900:
        g+=1; x,z=r.uniform(-74,74),r.uniform(-58,58)
        if not vung(x,z): continue
        q=r.uniform(*r0); s.crown(x,fn(x,z)+q*.45,z,q,cols[k%len(cols)],m,8,k*7+seed,.85,core=.8); k+=1
def nhatrinh(s,x,y,z,r):
    """nha tuong trinh mai am duong vung cao, hang rao da"""
    with s.at(x,y,z,r):
        s.box('datho',0,-3,0,19,4,13,'#8f877a',sub=14); s.box('vuacu',0,1,0,17,7.6,10.6,'#d3a362',sub=9,top=False); s.box('go',0,1,5.35,3.4,5.6,.2,'#5a3a22'); [s.box('go',q,3.6,5.35,2.4,2.4,.2,'#5a3a22') for q in(-5.2,5.2)]
        with s.at(0,0,0,90): maihoi(s,15,20.5,8.3,5.2,'#6f6b66',m='ngoiong',bo='#8f8a82',hoi='#cf9f60',cong=1.15,n=4,nz=2,bor=.45)
def cuc_bac(s):
    """Cot co Lung Cu: dinh nui Rong, bac da len san bat giac, than thap trang, tam mat trong dong, co to quoc"""
    s.cell('trong',8,8,ve_trong,14); H=22.; bw=13.
    r=np.random.default_rng(2)
    def h(X,Z):
        d=np.hypot(X/1.12,(Z+8)*1.04); t=np.clip((58-d)/30,0,1); t=t*t*(3-2*t); n=1.5*np.sin(X*.17+Z*.09+1)+1.2*np.sin(Z*.21-X*.13)+.9*np.sin(X*.37+Z*.31); y=1.6+(H-1.6)*t+n*np.clip(1-np.abs(t-.5)*2,0,1)*1.5+np.clip(n,-1,2)*.35*(t<.05); y=np.where(d<30,H,y)
        ln=1.+(H-1)*np.clip((60-Z)/38,0,1); return np.where(np.abs(X)<bw/2+2.2,np.minimum(y,ln-1.2),y)
    def mau_(X,Z,Y,sl):
        q=(np.sin(X*.23+Z*.13)+np.sin(Z*.27-X*.19))[...,None]; c=np.where(q>.9,hx('#8bb052'),hx('#6b9a44')); k=np.clip((sl[...,None]-.85)/.45,0,1); c=c*(1-k)+hx('#9b9484')*k; f=((X<-24)&(Z>26))[...,None]; return np.where(f,hx('#d98fb0')*(1+.14*np.sin(X*1.9+Z*1.3))[...,None],c)
    cao=s.terrain(h,mau_,44,36,m='co',skirt='#8a7a60')
    s.stairs('da',0,.6,H,60,22,bw,17,'#cfc8b8',cheek=1.9,cc='#e6e1d5',cm='vua',ch=2.)
    [s.lathe('vua',[(1.5,0),(1.5,4.4),(2,4.8),(2,5.6),(.9,6.2),(1.3,7.4),(0,8.6)],sg*(bw/2+.95),.6,60,8,'#e6e1d5') for sg in(-1,1)]
    Z=-8.
    with s.at(0,H,Z):
        O=lambda r_:s.ngon(r_,8)
        s.loft('da',O(29),[(.5,-3),(.5,0),(0,.6),(0,1.6)],'#c3bba9',0,0,0,sub=9,cap=True,capm='lat',capc='#d2c6ae'); s.loft('da',O(21),[(0,0),(0,1.3),(-1.2,1.3),(-1.2,2.6),(-2.4,2.6),(-2.4,3.9)],'#ddd6c7',0,1.6,0,sub=11,cap=True,capm='lat',capc='#d9cdb6')
        p=O(27.6); p=[p[7],p[6],p[5],p[4],p[3],p[2],p[1],p[0]]; q0,q1=A(p[0]),A(p[-1]); s.rail([tuple(v) for v in p],1.6,4.,'#f2efe6',cell='contien',post='#f2efe6',pw=1.5,every=10,capw=1.2)
        y=5.5; s.loft('datho',O(16.4),[(.6,0),(.6,1.2),(0,1.6),(-6.6,11.4)],'#8d8371',0,y,0,sub=7,cap=True)
        s.loft('vua',O(9.8),[(.9,0),(.9,.8),(0,1.4),(0,8.6),(.9,9.2),(.9,10.2),(-1.6,11.4)],'#b9523c',0,y+11,0,sub=9,cap=True)
        ap=math.cos(pi/8)
        for i in range(8):
            with s.at(0,y+12.6,0,i*45): s.pic('trong',0,0,9.8*ap+.16,6.9,6.9,ao=.4)
        y+=22.4; ht=50.; s.loft('vua',O(6.7),[(0,0),(-.9,ht)],'#f6f4ee',0,y,0,sub=13); 
        for i in range(8):
            with s.at(0,y,0,i*45):
                for k in range(4): yy=5+k*11.6; s.box('bong',0,yy,(6.7-.9*yy/ht)*ap+.05,1.15,5.2,.3,'#33424b',sub=30); s.box('vua',0,yy-.6,(6.7-.9*yy/ht)*ap+.2,2.1,.5,.7,'#e2ddd1',sub=30)
        y+=ht; s.loft('vua',O(5.8),[(0,0),(.7,.8),(2.6,2.4),(2.6,3.6)],'#f6f4ee',0,y,0,sub=20,cap=True,capm='lat',capc='#d9cdb6'); s.loft('son',O(8.45),[(0,1.15),(.12,1.15),(.12,1.9),(0,1.9)],'#c0392b',0,y+.9,0,sub=30)
        q=O(7.9); s.rail(q,y+3.6,3.2,'#f2efe6',cell='contien',post='#f2efe6',closed=True,pw=.9,capw=.8,knob=False); s.lathe('vua',[(2.2,0),(2.,1.6),(.9,2.2),(.9,3.4)],0,y+3.6,0,10,'#f2efe6'); s.flag(0,y+3.6,0,33,24,r=0,ph=.4)
    nguoi(s,-9,8,'#3f7fae','#2f3540',170,H+1.6,h=.62); nguoi(s,11,10.5,'#c8502a','#3a4a6a',200,H+1.6,h=.62,non=True); nguoi(s,2.6,42,'#e8b02a','#2f3540',180,1+(H-1)*(60-42)/38+.6,h=.62)
    with s.env():
        s.karst(-61,-45,12.5,40,3,y=cao(-61,-45)-2,tufts=4); s.karst(60,-46,13.5,47,7,y=cao(60,-46)-2,tufts=4); nhatrinh(s,57,cao(57,40)+1.4,40,-28); nhatrinh(s,-58,cao(-58,4)+1.6,4,62)
        _rung(s,cao,lambda x,z:36<math.hypot(x/1.12,z+8)<66 and abs(x)>13 and not(x>38 and z>22) and not(x<-26 and z>20) and not(x<-42 and -14<z<20) and not(abs(x)>44 and z<-30),19); [s.rock(x,z,q,cao(x,z)-.5,'#97907f',i) for i,(x,z,q) in enumerate(((34,18,4.6),(40,8,3.4),(-36,12,4.4),(-16,38,3.),(17,42,3.4)))]
def ve_quochuy(d,W,H,x,y,r):
    d.ellipse((x-r,y-r,x+r,y+r),fill='#d9a92e'); d.ellipse((x-r*.78,y-r*.86,x+r*.78,y+r*.70),fill='#c8202a')
    for sg in(-1,1):
        for i in range(7): a=.35+i*.36; q=r*.13; X=x+sg*math.sin(a)*r*.88; Y=y+math.cos(a)*r*.88; d.ellipse((X-q,Y-q*1.4,X+q,Y+q*1.4),fill='#f4d35a')
    P=[(x+math.sin(i*pi/5)*r*(.34 if i%2==0 else .14),y-r*.38-math.cos(i*pi/5)*r*(.34 if i%2==0 else .14)) for i in range(10)]; d.polygon(P,fill='#ffe06a'); d.pieslice((x-r*.32,y+r*.12,x+r*.32,y+r*.76),180,360,fill='#ffe06a'); d.rectangle((x-r*.52,y+r*.66,x+r*.52,y+r*.92),fill='#a8141c')
def cuc_tay(s):
    """Moc so 0 A Pa Chai: tru da hoa cuong ba mat tren dinh Khoang La San, san da vuong, bac len, nui rung trung diep"""
    H=20.; bw=14.; D='#b9b6ae'
    def mat(chu):
        def f(d,W,Hh):
            a=np.random.default_rng(4); d.rectangle((0,0,W,Hh),fill='#b4b1a8')
            for _ in range(900): x,y=a.uniform(0,W),a.uniform(0,Hh); q=W*.006; d.ellipse((x-q,y-q,x+q,y+q),fill=('#9d9a92','#c9c6bd','#8a8780')[int(a.integers(3))])
            if chu: ve_quochuy(d,W,Hh,W/2,Hh*.20,W*.27); sz=int(W*.155); d.text((W/2,Hh*.46),'VIỆT NAM',font=font(sz,True),fill='#b3161c',anchor='mm'); 
            d.text((W/2,Hh*(.60 if chu else .30)),'0',font=font(int(W*.34),True),fill='#b3161c',anchor='mm'); d.text((W/2,Hh*(.80 if chu else .52)),'2005',font=font(int(W*.19),True),fill='#b3161c',anchor='mm')
        return f
    s.cell('m1',16,40,mat(True),9); s.cell('m2',16,40,mat(False),5)
    def h(X,Z):
        d=np.maximum(np.abs(X)*.95,np.abs(Z+8)); d=.45*d+.55*np.hypot(X*.95,Z+8); t=np.clip((66-d)/34,0,1); t=t*t*(3-2*t); n=1.7*np.sin(X*.15+Z*.10+2)+1.4*np.sin(Z*.19-X*.12)+1.*np.sin(X*.33+Z*.29+1); y=2.+(H-2)*t+n*np.clip(1-np.abs(t-.5)*2,0,1)*1.6+np.clip(n,-1,2)*.5*(t<.05); y=np.where((np.abs(X)<33)&(np.abs(Z+8)<33),np.minimum(np.maximum(y,H-.6),H),y)
        ln=1.+(H-1)*np.clip((60-Z)/37,0,1); return np.where(np.abs(X)<bw/2+2.2,np.minimum(y,ln-1.2),y)
    def mau_(X,Z,Y,sl): q=(np.sin(X*.21+Z*.15)+np.sin(Z*.25-X*.17))[...,None]; c=np.where(q>.8,hx('#86a850'),hx('#648f42')); k=np.clip((sl[...,None]-.8)/.5,0,1); return c*(1-k)+hx('#9a8468')*k
    cao=s.terrain(h,mau_,44,36,m='co',skirt='#8a7258')
    s.stairs('da',0,.6,H+1.2,60,22.5,bw,16,'#c9c2b2',cheek=2.,cc='#d8d2c4',cm='da',ch=2.2)
    with s.at(0,H,-8):
        s.loft('da',s.rect(60,60),[(.6,-4),(.6,0),(0,.5),(0,1.2)],'#b5ad9c',0,0,0,sub=11,cap=True,capm='lat',capc='#c8a98c'); s.loft('datho',s.rect(34,34),[(0,0),(0,.35)],'#4a4d50',0,1.2,0,cap=True,capm='da',capc='#5b5e61',sub=20)
        for k,(w,h_) in enumerate(((27,1.8),(22,1.8),(17.5,1.8))): s.loft('da',s.rect(w,w),[(0,0),(0,h_-.4),(-.4,h_)],('#c9c4b8','#d2cdc1','#dad5c9')[k],0,1.5+k*1.8,0,sub=11,cap=True)
        y=6.9; R=10.4; ap=R*.5; e=1.5; tri=[]
        for a in(60,180,300):
            for g in(-1,1): b=math.radians(a); vx,vz=R*math.sin(b),R*math.cos(b); c_=math.radians(a+g*150); tri.append((vx+e*math.sin(c_),vz+e*math.cos(c_)))
        s.loft('vua',tri,[(1.6,0),(1.6,1.6),(.7,2.8),(0,3.2),(0,47.6)],D,0,y,0,sub=9); s.loft('vua',tri,[(0,0),(.7,.4),(.7,1.6),(0,2.)],'#cfcbc1',0,y+47.2,0,sub=20); tr=A(tri+tri[:1]); K=np.stack([np.stack([tr[:,0]*k,tr[:,0]*0+y+49.2+q,tr[:,1]*k],1) for k,q in((1.,0),(.52,3.6),(.02,6.4))],1); s.grid('vua',K,'#d8d4ca',np.stack([K[...,0],K[...,2]],2),flip=not ccw(K))
        for r,c in((0,'m1'),(120,'m2'),(240,'m2')):
            with s.at(0,y+4.6,0,r): s.pic(c,0,0,ap+.10,14.6,41.4,ao=.4)
        p=28.4; [s.rail(q,1.2,4.6,'#d8d2c4',cell='hoachanh',post='#d8d2c4',pw=1.7,every=14,capw=1.3) for q in([(-9,p),(-p,p),(-p,-p),(p,-p),(p,p),(9,p)],)]
        s.box('da',22,1.2,-14,5,1.6,5,'#c9c4b8'); s.flag(22,2.8,-14,56,20,ph=.8)
        nguoi(s,-15,14,'#4d6b3a','#3a4a2c',150,1.2,h=.95); nguoi(s,13,17,'#c8302a','#2f3540',200,1.2,h=.9,xach='#3a5a8a'); nguoi(s,18,15,'#2f7fae','#2f3540',215,1.2,h=.9)
    with s.env():
        _rung(s,cao,lambda x,z:(abs(x)>37 or abs(z+8)>37) and abs(x)>13,30,(4.2,7.),seed=11); [s.pine(x,z,q,6.4,seed=i,y=cao(x,z),tiers=4) for i,(x,z,q) in enumerate(((-50,-34,25),(50,-40,27),(-58,18,22),(56,12,23)))]; [s.rock(x,z,q,cao(x,z)-.6,'#8f887a',i) for i,(x,z,q) in enumerate(((-18,36,4.2),(19,38,3.6),(42,26,4.4),(-44,30,3.8),(-40,-12,3.4)))]
def duoc(s,x,z,h=24,R=8.5,seed=0,y=0,col='#4f8a3c'):
    """cay duoc: re chong cong vong toa ra bun, than mang, tan day"""
    q=np.random.default_rng(seed+3); yb=y+h*.30; b=q.uniform(-1,1,2)
    for i in range(6): a=2*pi*i/6+q.uniform(-.3,.3); r=h*q.uniform(.17,.25); t=np.linspace(0,1,5); s.tube('go',np.stack([x+math.cos(a)*r*t,yb-(yb-y+.6)*t**2.3,z+math.sin(a)*r*t],1),[.62,.52,.45,.42,.36],'#8a6a4a',5,cap=False)
    s.tube('go',[(x,yb-.8,z),(x+b[0]*.5,y+h*.55,z+b[1]*.5),(x+b[0],y+h*.86,z+b[1])],[.95,.7,.4],'#7d5f42',6,cap=False)
    for i,(dx,dy,dz,k) in enumerate(((0,0,0,.78),(.55,-.22,.15,.58),(-.45,-.25,.35,.58),(-.05,-.2,-.55,.56))): s.crown(x+b[0]+dx*R,y+h*.82+dy*R,z+b[1]+dz*R,R*k,hx(col)*q.uniform(.92,1.1),'lanho',9,seed*31+i,.8,core=.74)
def cuc_nam(s):
    """Mui Ca Mau: bieu tuong con tau cang buom, moc toa do quoc gia GPS 0001, rung duoc re chong, bai boi, cau go"""
    def buom(d,W,H):
        d.rectangle((0,0,W,H),fill='#f7f5ee'); [d.line((0,H*y,W,H*y),fill='#e2ded2',width=max(1,int(H*.004))) for y in np.linspace(.12,.98,9)]
        for t,y,k in(('MŨI',.54,.082),('CÀ MAU',.645,.082),("VĨ ĐỘ BẮC 8°37'30\"",.755,.034),("KINH ĐỘ ĐÔNG 104°43'",.82,.034)): d.text((W*.57,H*y),t,font=font(int(H*k),True),fill='#c8202a' if k>.08 else '#1f4e79',anchor='mm')
    s.cell('buom',32,56,buom,10); s.cell('gps',12,7,bien('MỐC TỌA ĐỘ QUỐC GIA\nGPS 0001','#8a1c18','#ffe9a8','#e0b04a',False,.60),16)
    dat=lambda X,Z:1.08-np.hypot((X+2)/62,(Z+12)/46)+.07*np.sin(X*.13+1)*np.cos(Z*.17)+.04*np.sin(X*.31+Z*.23)
    s.sea('#3f93a0','#a9cdb0',lambda X,Z:np.clip(dat(X,Z)*3.6+.75,0,1)*.9,'#2b6f7a',nx=26,nz=22)
    cao=s.terrain(lambda X,Z:np.where(dat(X,Z)<=0,-1.4,np.clip(dat(X,Z)*6,0,1)*2.1),lambda X,Z,Y,sl:np.where((dat(X,Z)>.30)[...,None]&(Z<-14)[...,None],hx('#7f9a52'),hx('#a98f6a'))*(1+.07*np.sin(X*.5+Z*.4))[...,None],34,28,x0=-70,x1=66,z0=-61.8,z1=40,sides='b',base=0,m='co',skirt='#7a6a50')
    # san tron lat da, bo ke
    cx,cz=2.,4.; O=s.ngon(35,28); s.loft('da',O,[(1.4,-2.4),(1.,1.4),(.4,2.6),(0,3.)],'#b9b2a2',cx,1.,cz,sub=16,cap=True,capm='lat',capc='#ddd3bf'); s.loft('vua',s.ngon(30,28),[(0,0),(0,.16),(-1.1,.16)],'#b5644a',cx,4.,cz,sub=30); Y=4.
    with s.at(cx,Y,cz-5):
        # bon hoa va song nuoc
        E=[(33*math.sin(a),11.5*math.cos(a)) for a in np.linspace(0,2*pi,25)[:-1]]; s.loft('vua',E,[(0,0),(0,2.2),(-.9,2.2),(-.9,1.5)],'#f2efe6',0,0,0,sub=20,cap=True,capm='co',capc='#6fa045')
        for z,c,a0,amp in((6.6,'#2f86b5',0.,1.5),(8.4,'#7cc4dc',1.4,1.2),(-6.6,'#2f86b5',.7,1.5),(-8.4,'#7cc4dc',2.,1.2)):
            X=np.linspace(-27,27,37); top=(5.4 if abs(z)<7 else 3.9)+amp*np.abs(np.sin(X*.32+a0))**.7*1.5-(X/27)**4*2.; 
            with s.at(0,.6,z): s.silh('son',[(x,y) for x,y in zip(X,top)]+[(27,0),(-27,0)],c,.9)
        # than tau: mat cat noi, mui ben phai
        u=np.linspace(-1,1,17); hw=5.6*np.clip(1-np.abs(u)**(2.6),0,1)**.8+.12; hw[u<0]=5.6*np.clip(1-np.abs(u[u<0])**5*.75,0,1); sh=9.6+5.2*np.clip(u,0,1)**2.2+2.2*np.clip(-u,0,1)**2; kl=2.+3.4*np.clip(u,0,1)**3; xx=u*27+np.clip(u,0,1)**2*3.
        lv=A([0,.30,.52,.60,.92,1.]); wv=A([.10,.66,.88,.92,1.,1.04]); cols=['#b8322a','#b8322a','#f4f2ea','#2c74ad','#f4f2ea']
        for sg in(-1,1):
            G=np.stack([np.stack([xx+(l-.5)*np.clip(u,0,1)**3*6,kl+(sh-kl)*l,sg*hw*w],1) for l,w in zip(lv,wv)],1)
            for j in range(5): s.grid('son',G[:,j:j+2],cols[j],None,smooth=True,flip=sg<0)
        T=G[:,-1].copy(); T[:,1]-=1.2; T[:,2]=np.abs(T[:,2])*.95; T2=T*A([1,1,-1]); s.grid('go',np.stack([T,T2],1),'#c79a68',np.stack([np.stack([T[:,0],T[:,2]],1),np.stack([T[:,0],-T[:,2]],1)],1)); [s.quad('son',(xx[0]-0,kl[0],-hw[0]*.1),(xx[0],kl[0],hw[0]*.1),(xx[0],sh[0],hw[0]*1.04),(xx[0],sh[0],-hw[0]*1.04),'#2c74ad',99)]
        for sg in(-1,1): g=G[:,-1].copy(); g[:,2]=np.abs(g[:,2])*sg; s.tube('son',g,.42,'#f4f2ea',5); s.lathe('kim',[(0,0),(1.1,.1),(1.1,.5),(0,.6)],0,0,0,8,'#d9b24a') if 0 else None
        s.box('son',-15,9.,0,12,6,7.4,'#f4f2ea',sub=20); s.box('bong',-15,12.1,0,12.2,1.9,7.6,'#2a4a5c',top=False); s.box('son',-15,15,0,13.4,.7,8.8,'#c0392b')
        # cot buom, buom chinh cong phong, buom mui
        mx=5.; s.tube('go',[(mx,6,0),(mx,40,0),(mx,76,0)],[.95,.8,.45],'#9a6a3c',8); u0,v0,u1,v1=s.uv('buom'); y0,yh=17.,73.
        nu,nv=9,13; V=np.linspace(0,1,nv); Q=np.linspace(0,1,nu); QQ,VV=np.meshgrid(Q,V,indexing='ij'); W_=31*(1-VV)**.86+.6; XX=mx-.9-W_*(1-QQ); YY=y0+(yh-y0)*VV+3.*(1-QQ)*(1-VV)**2; ZZ=4.4*np.sin(pi*np.clip(QQ,0,1)*.93)*(1-VV)**.7
        P=np.stack([XX,YY,ZZ],2); uu=(XX-(mx-32.4))/32.; vv=(YY-y0)/(yh-y0); UV=np.stack([u0+(u1-u0)*np.clip(uu,0,1),v1+(v0-v1)*np.clip(vv,0,1)],2); s.grid('at',P,'#ffffff',UV,smooth=True,ao=.4)
        P2=P-A([0,0,.5]); UV2=np.stack([u0+(u1-u0)*np.clip(1.14-uu,0,1),UV[...,1]],2); s.grid('at',P2,'#ffffff',UV2,smooth=True,flip=True,ao=.4)
        s.tube('go',[(mx-32.5,y0+2.4,0),(mx,y0-.8,0)],.55,'#9a6a3c',6); jib=[(mx+1.2,66),(mx+2.4,19),(28,19.6)]; n=9; t=np.linspace(0,1,n); a=np.stack([mx+1.4+t*0,66-46*t,t*0],1); b=np.stack([mx+1.4+(29-mx-1.4)*t,66-47*t,t*0],1); J=np.stack([a+(b-a)*q+A([0,0,1])*(3.4*math.sin(pi*q)*t)[:,None] for q in np.linspace(0,1,6)],1); s.grid('son',J,'#f7f5ee',None,smooth=True,ao=.4); s.grid('son',J-A([0,0,.4]),'#efece2',None,smooth=True,flip=True,ao=.4)
        s.tube('kim',[(mx,74,0),(29.6,18.6,0)],.16,'#6a6f73',4); s.flag(mx,74,0,12,11,ph=.3)
        for i in range(14): a=2*pi*i/14+.2; s.crown(29.4*math.sin(a),2.6,9.6*math.cos(a),1.7,('#e0506a','#f0b83a','#6fa045','#e0506a')[i%4],'lanho',5,seed=i,sq=.75,core=.8)
    # moc GPS 0001
    with s.at(24,Y,25,-28):
        s.loft('da',s.rect(17,15,2),[(0,0),(0,1.),(-1.6,1.),(-1.6,2.)],'#d2ccbd',0,0,0,sub=20,cap=True); s.loft('da',s.rect(12,9),[(0,0),(-.5,9.4),(.3,9.9),(.3,10.8),(0,11)],'#a8a49b',0,2,0,sub=9,cap=True); s.pic('gps',0,3.4,4.4,10.4,6.4,ao=.2); s.pic('gps',0,3.4,-4.4,10.4,6.4,r=180,ao=.2)
        P=[(math.sin(i*pi/5)*(3.4 if i%2==0 else 1.36),math.cos(i*pi/5)*(3.4 if i%2==0 else 1.36)) for i in range(10)]
        with s.at(0,16.2,0): s.silh('kim',P,'#e0b04a',1.)
        s.lathe('kim',[(1.2,0),(.5,.7),(.4,2.6)],0,13,0,8,'#e0b04a')
    nguoi(s,12,31,'#c8502a','#2f3540',160,Y,h=.8,xach='#3a5a8a'); nguoi(s,-14,27,'#2f7fae','#e8e2d2',170,Y,h=.8,non=True); nguoi(s,-18.5,28,'#e8b02a','#2f3540',185,Y,h=.78)
    [s.lamp(cx+32*math.sin(a),cz+32*math.cos(a),15,Y) for a in(-1.1,1.15,-.42)]
    # cau go ra bai boi
    for i in range(12): s.box('go',-35.5-i*3.4,3.1,20,3.,.8,8,hx('#b0855a')*(1-.07*(i%2)),sub=30,bot=True)
    for x in(-38,-49,-60,-71): [(s.lathe('go',[(.6,0),(.5,10)],x,-2,20+q*3.7,6,'#7a5a3c')) for q in(-1,1)]
    [s.tube('go',[(-36,y_,20+q*3.7),(-73,y_,20+q*3.7)],.3,'#8a6a48',5) for q in(-1,1) for y_ in(5.6,7.4)]
    with s.env():
        for i,(x,z,h) in enumerate(((-52,-28,25),(-36,-44,28),(-14,-50,25),(12,-50,28),(34,-42,25),(51,-26,27),(-62,-8,20))): duoc(s,x,z,h,9.,i,cao(x,z))
        r=np.random.default_rng(3); [s.tube('go',[(x,cao(x,z)-.5,z),(x+.2,cao(x,z)+q,z)],[.3,.12],'#7d5f42',4,cap=False) for x,z,q in((r.uniform(-60,60),r.uniform(-40,-24),r.uniform(1.6,3.2)) for _ in range(22)) if abs(x)>36]
        s.boat(52,46,20,-24,.1,'#2f6f9a','mui'); s.boat(-46,48,15,20,.1,'#7a4a2c',None)
if __name__=='__main__':
    a=sys.argv[1:]; out='out'
    if '--out' in a: i=a.index('--out'); out=a[i+1]; del a[i:i+2]
    os.makedirs(out,exist_ok=True)
    for n in a or('cuc_bac','cuc_tay','cuc_nam'): build(n,globals()[n],f'{out}/{n}.glb'); nang(f'{out}/{n}.glb')
