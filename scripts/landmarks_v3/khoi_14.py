from mau import *
from khoi_11 import oto,xemay
from khoi_12 import daumay
def _doicay(s,cx,cz,rx,rz,h,n=26,seed=1,c0='#6f9a45',c1='#4f8038',y0=0,R=4.4):
    """doi phu cay: vom thap + tan la rai deu"""
    r=np.random.default_rng(seed); t=np.linspace(0,1,6); a=np.linspace(0,2*pi,15); rad=1+.10*np.sin(3*a+seed)+.07*np.sin(5*a+2*seed); rad[-1]=rad[0]
    P=np.stack([np.stack([cx+rx*(1-t)*k*np.cos(q),y0+h*np.sin(t*pi/2)**1.15,cz+rz*(1-t)*k*np.sin(q)],1) for q,k in zip(a,rad)]); s.grid('co',P,c0,P[...,[0,2]],smooth=True,flip=True)
    for i in range(n):
        q=r.uniform(0,2*pi); u=r.uniform(.02,.86)**.6; x=cx+rx*u*math.cos(q)*.92; z=cz+rz*u*math.sin(q)*.92
        if abs(x)>76 or abs(z)>60: continue
        s.crown(x,y0+h*math.sin((1-u)*pi/2)**1.15+R*.35,z,R*r.uniform(.8,1.3),(c1,'#5f9440','#6aa046','#457534')[i%4],'lanho',7,seed*31+i,.8,core=.8,size=1.05)
def quoc_huy(d,W,H):
    d.ellipse((0,0,W,H),fill='#e8b83a'); d.ellipse((W*.08,H*.05,W*.92,H*.86),fill='#c8281e'); 
    p=[(W*(.5+(.20 if i%2==0 else .08)*math.sin(i*pi/5)),H*(.36-(.20 if i%2==0 else .08)*math.cos(i*pi/5))) for i in range(10)]; d.polygon(p,fill='#f6d84a'); d.ellipse((W*.36,H*.60,W*.64,H*.88),fill='#e8b83a'); d.ellipse((W*.42,H*.66,W*.58,H*.82),fill='#c8281e'); d.polygon([(W*.14,H*.80),(W*.86,H*.80),(W*.70,H*.98),(W*.30,H*.98)],fill='#c8281e')
def lang_son_l3(s):
    """Cua khau quoc te Huu Nghi: nha cau mai do vuot nhon tach doi, vom kinh lon, dai cua tron, hai khoi tru chan cheo; duong rong, doi thong, cot co"""
    V='#ece0b8'; R_='#a8241e'; K='#3f5a66'
    def kinh(d,W,H): d.rectangle((0,0,W,H),fill='#4a6a78'); [d.rectangle((W*(i+.05)/8,H*(j+.05)/4,W*(i+.95)/8,H*(j+.95)/4),fill=('#6f929f','#7fa3af','#5a7f8d','#93b4bd')[(i*2+j*3)%4]) for i in range(8) for j in range(4)]
    s.cell('kinh',16,9,kinh,8); s.cell('huy',5,5,quoc_huy,18); s.cell('cua',10,6,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#2f4650')]+[d.rectangle((W*(i+.06)/5,H*.06,W*(i+.94)/5,H*.94),fill='#5a7a86') for i in range(5)],7); s.cell('chu',30,2.6,bien('CỬA KHẨU QUỐC TẾ HỮU NGHỊ','#ece0b8','#a8241e','#ece0b8',serif=False),12)
    s.cell('lo',30,2.4,lambda d,W,H:[d.rectangle((0,0,W,H),fill=V)]+[(d.ellipse((W*(i+.5)/11-H*.3,H*.2,W*(i+.5)/11+H*.3,H*.8),fill='#2f4048')) for i in range(11)],8)
    g=s.ground('co','#6b9a48'); g.paint(('r',-50,-62,50,62),'nhua','#9a9a98',edge='#dcd6c8'); g.paint(('r',-78,14,78,44),'nhua','#9a9a98'); g.lines([[(x,46),(x,62)] for x in(-24,0,24)]+[[(x,-62),(x,-30)] for x in(-20,0,20)],.8,'#eeeadc'); g.lines([[(a,29),(a+9,29)] for a in range(-74,70,16)],.7,'#e8dfa0')
    zc=-14.; X=np.array([-67,-60,-24,-9,-3,-.9]); 
    def ymai(x): x=abs(x); return np.interp(x,[0.9,3,9,24,60,67],[48.5,46,38.5,32,30.5,29.6])
    # hai khoi chan
    for sg in(-1,1):
        with s.at(sg*47,0,zc):
            s.box('vua',0,0,0,32,17,24,V,sub=11,top=False); [s.pic('cua',u,.4,12.1,12.6,7) for u in(-7.4,7.4)]; [s.pic('cua',u,9.4,12.1,12.6,5.4) for u in(-7.4,7.4)]; [s.pic('cua',u,.4+k*9,-12.1,12.6,6,r=180) for u in(-7.4,7.4) for k in(0,1)]; [s.pic('cua',sg*16.1,.4+k*9,u,9,6,r=90*sg) for u in(-6,6) for k in(0,1)]; s.box('vua',0,8,12.4,33,1,1.6,'#f7efd4'); s.box('son',0,7.4,15,26,.6,6,'#5a8f96',bot=True); [s.box('kim',u,0,17.4,.5,7.4,.5,'#d5d8da') for u in(-11,0,11)]
        # chan cheo do dam cau
        for z in(-9,0,9):
            with s.at(sg*31,0,zc+z,0): s.silh('vua',[(-sg*4,17),(-sg*13,17),(-sg*1,0),(sg*3,0)],V,3.2)
    # than cau
    s.box('vua',0,17,zc,130,6,26,V,sub=11,bot=True); [s.pic('lo',(i-1.5)*30,18.6,zc+13.1,30,2.4) for i in range(4)]; [s.pic('lo',(i-1.5)*30,18.6,zc-13.1,30,2.4,r=180) for i in range(4)]
    s.box('vua',0,22.6,zc,134,1,29,'#f7efd4',sub=14,bot=True)
    # vach kinh theo duong mai
    u0,v0,u1,v1=s.uv('kinh'); xs=np.concatenate([np.linspace(-64,-24,4),[-16,-9,-3,0,3,9,16],np.linspace(24,64,4)])
    for z,fl in((zc+12.4,False),(zc-12.4,True)):
        for i in range(len(xs)-1):
            a,b=xs[i],xs[i+1]; ya,yb=[float(ymai(max(abs(q),.9)))-1.6 for q in(a,b)]; H=22.; uu=lambda x,L=b-a:0
            P=A([[[a,23.4,z],[a,ya,z]],[[b,23.4,z],[b,yb,z]]]); f=lambda y:v1+(v0-v1)*min((y-23.4)/24,1); wu=(u1-u0)*min((b-a)/16,1); U=A([[[u0,v1],[u0,f(ya)]],[[u0+wu,v1],[u0+wu,f(yb)]]]); s.grid('at',P,'#ffffff',U,flip=fl)
    [s.quad('vua',(sg*64,23.4,zc+sg*12.4),(sg*64,23.4,zc-sg*12.4),(sg*64,28.8,zc-sg*12.4),(sg*64,28.8,zc+sg*12.4),V) for sg in(-1,1)]
    # mai do hai canh vuot
    for sg in(-1,1):
        xx=sg*A([67,60,24,9,3,1.1]); P=np.stack([np.stack([[x,ymai(x),zc+z] for x in xx]) for z in(16,5,-5,-16)]); s.grid('son',P,'#9a2f28',None,smooth=False,flip=sg<0); [s.bar('son',(sg*a,ymai(a)+.1,zc-16),(sg*a,ymai(a)+.1,zc+16),.5,'#7e2420') for a in(66,60,53,46,39,32,24,18,13,9,5.6,3)]; s.grid('vua',P-A([0,1.5,0]),'#f0e6cc',None,flip=sg>0)
        for z,fl in((16,1),(-16,0)): Q=np.stack([np.stack([[x,ymai(x)-1.5,zc+z] for x in xx]),np.stack([[x,ymai(x),zc+z] for x in xx])],1); s.grid('son',Q,hx(R_)*1.12,None,flip=(fl==1)==(sg>0))
        s.quad('son',(sg*1.1,ymai(1.1)-1.5,zc+sg*16),(sg*1.1,ymai(1.1)-1.5,zc-sg*16),(sg*1.1,ymai(1.1),zc-sg*16),(sg*1.1,ymai(1.1),zc+sg*16),R_,both=True); s.quad('son',(sg*67,29.6-1.5,zc+sg*16),(sg*67,29.6-1.5,zc-sg*16),(sg*67,29.6,zc-sg*16),(sg*67,29.6,zc+sg*16),R_)
    s.box('kim',0,40,zc,1.4,10,30,'#c9ccd0'); s.lathe('vua',[(4.6,0),(4.6,.4),(0,.6)],0,0,0,16,V) if 0 else None
    s.pic('huy',0,33.4,zc+13.2,7,7,m='atm'); s.box('vua',0,24.2,zc+13.1,46,4.4,.8,V); s.pic('chu',0,24.6,zc+13.6,44,3.6)
    # tram kiem soat duoi gam cau + rao chan
    for x in(-15,0,15): s.box('vua',x,0,zc+6,4.4,7,7,'#f4efe0'); s.pic('cua',x,2.4,zc+9.6,3.8,3.8); s.box('son',x,7,zc+6,6.4,.8,9,'#2f6fa0',bot=True); s.box('da',x,0,zc+6,5.6,.9,14,'#e8c84a')
    for x in(-9,6): s.bar('son',(x-2,3.4,zc+11),(x+7,3.4,zc+11),.5,'#e8e4da'); [s.bar('son',(x-2+k*3,3.4,zc+11),(x-.6+k*3,3.4,zc+11),.56,'#c0392b') for k in range(3)]; s.box('son',x-2.4,0,zc+11,1.2,4,1.2,'#e8b83a')
    with s.env():
        _doicay(s,-62,-50,22,14,22,9,2); _doicay(s,62,-50,22,14,26,9,5); [s.flag(x,38,0,24 if x==0 else 19,12 if x==0 else 9,ph=x) for x in()]; s.box('da',-58,0,50,10,2.2,8,'#cfc6b4'); s.flag(-58,2.2,50,30,13)
        canh(s,[(-68,20,.85),(68,20,.85),(66,52,.95),(-38+0,54,.0001)][:3],26,11); [s.crown(sg*x,2.2,z,3,'#4f8038','lanho',9,seed=int(x)+z,sq=.8,core=.8) for sg in(-1,1) for x,z in((55,12),(63,8))]; oto(s,-20,30,0,'#e8e8e4','xe'); oto(s,34,24,0,'#c0392b'); oto(s,18,36,180,'#e8e8e4'); oto(s,-56,34,180,'#d8a83a'); s.rock(56,46,4.6,0,'#a89a80',3,.9); [s.lamp(sg*44,40,24,two=True) for sg in(-1,1)]
def lao_cai_l2(s):
    """Cap treo Fansipan: ga duoi mai cong kinh va cot do, day cap ba soi vuot suon nui len tru thap; cabin den vien trang; ruong bac thang, thong va may"""
    G_='#5f8f45'
    def fn(X,Z):
        r=np.hypot((X-34)/58,(Z+36)/44); h=np.minimum(84*np.exp(-(r**1.9)*1.9),64+.8*np.sin(X*.3))+34*np.exp(-(((X+52)/26)**2+((Z+48)/24)**2)); h=h+(h/74)*(5*np.sin(X*.21+Z*.13)+4*np.sin(Z*.27-X*.09)+2.4*np.sin(X*.5+1)*np.cos(Z*.43)); pl=1/(1+np.exp((Z+0.32*X+8-14)/-4)); return np.maximum(h*(1-.0*pl),0)*np.clip((30-Z+X*.25)/30,0,1)**.9
    def terr(X,Z): h=fn(X,Z); k=np.clip((h-3)/8,0,1)*np.clip((30-h)/10,0,1); st=3.2; q=np.floor(h/st)*st+st*np.clip((h/st-np.floor(h/st)-.62)/.38,0,1); return h*(1-k*.85)+q*k*.85
    def cf(X,Y,Z,ny=None): return None
    nx,nz=46,36; X,Z=np.meshgrid(np.linspace(-78,78,nx),np.linspace(-62,62,nz),indexing='ij'); H=terr(X,Z)
    s.terrain(lambda X,Z:terr(X,Z)-.15,_mau,nx=36,nz=28,m='co',skirt='#7a6a4c',base=-4.5)
    s.cell('kinh',14,7,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#d9dde0')]+[d.rectangle((W*(i+.06)/6,H*(j+.06)/2,W*(i+.94)/6,H*(j+.94)/2),fill=('#5f8794','#7aa2ae','#4f7683')[(i+j)%3]) for i in range(6) for j in range(2)],8); s.cell('chu',18,2.6,bien('GA CÁP TREO FANSIPAN','#8a2a20','#f6e2a8','#d9ae4e'),12)
    s.cell('chop',10,4,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#5a4030')]+[d.rectangle((W*(i+.2)/9,0,W*(i+.6)/9,H),fill='#8a6444') for i in range(9)],7)
    # ga
    gx,gz=-38.,26.
    with s.at(gx,0,gz):
        s.loft('da',s.rect(66,36,2),[(1,-1),(1,.8),(0,.8),(0,2)],'#c5bba8',0,0,0,sub=11,cap=True,capm='lat',capc='#d5cab6'); s.box('vua',-4,2,-3,52,11,24,'#efe6d2',sub=11,top=False)
        [s.pic('kinh',-4+(i-1.5)*12.6,3,9.1,12,9.4) for i in range(4)]; [s.pic('kinh',-30.1,3,-9+i*12,11,9,r=-90) for i in(0,1)]; [s.pic('chop',-4+(i-1.5)*12.6,4,-15.1,11,7,r=180) for i in range(4)]
        for x in np.linspace(-30,30,6): s.box('son',x,2,13.4,1.6,11.6,1.6,'#a8322a',sub=14); s.box('da',x,2,13.4,2.4,1.2,2.4,'#cfc6b4')
        for z in(-13,0): s.box('son',30,2,z,1.6,11.6,1.6,'#a8322a',sub=14)
        mainho(s,0,13.2,-1,68,38,11,'#6f6a66',bo='#cfc6b4',m='ngoi',lift=3,noc=34); s.box('go',0,20.6,-1,38,6,13,'#6b3a26',sub=12,top=False); [s.pic('chop',u,21.2,5.55,11,4) for u in(-12,0,12)]; mainho(s,0,26.2,-1,48,22,8.4,'#6f6a66',bo='#cfc6b4',m='ngoi',lift=2.6,noc=26)
        s.box('go',0,13.4,14.9,24,3.4,.7,'#8a2a20'); s.pic('chu',0,13.6,15.3,23,3); s.stairs('da',0,0,2,18,23,20,3,'#cfc6b4')
        s.box('vua',30,2,-7,8,.8,14,'#c9c4b8'); s.box('kim',30,11,-7,10,1.4,12,'#5a6066'); s.tube('kim',[(33,12.6,-7),(33,14.2,-7)],5,'#e8b83a',16)
    # tru thap tren suon + day cap
    top=lambda x,z:float(terr(A([x]),A([z]))[0]); T=[(gx+36,15.5,gz-7),(8,top(8,-2)+27,-2),(34,top(34,-34)+17,-34)]
    for (x,y,z) in T[1:]:
        b=top(x,z)-2; [s.bar('son',(x+a*5,b,z+c*4),(x+a*1.2,y-1,z+c*1.2),.9,'#c9cdd0') for a in(-1,1) for c in(-1,1)]; n=3
        for k in range(1,n+1): q=k/(n+1); w=5-(3.8*q); d_=4-2.8*q; yy=b+(y-1-b)*q; P=[(x-w,yy,z-d_),(x+w,yy,z-d_),(x+w,yy,z+d_),(x-w,yy,z+d_)]; [s.bar('son',P[i],P[(i+1)%4],.5,'#c0392b' if k==2 else '#c9cdd0') for i in range(4)]
        s.bar('son',(x-4.4,y-.6,z-3.4),(x+4.4,y-.6,z+3.4),1.3,'#c0392b')
    with s.at(34,0,-34): b=top(34,-34); s.loft('da',s.rect(36,26,3),[(1.5,-3),(0,0)],'#a5a097',4,b,-4,sub=12,cap=True,capm='lat',capc='#d5cab6'); s.box('vua',4,b-1,-4,20,7,14,'#e4dac6',sub=11,top=False); mainho(s,4,b+6,-4,26,20,7,'#6f6a66',bo='#cfc6b4',m='ngoi',lift=2,noc=10); s.pic('kinh',4,b+.4,3.1,16,5)
    def day(a,b,sag,n=9): t=np.linspace(0,1,n)[:,None]; P=A(a)*(1-t)+A(b)*t; P[:,1]-=sag*4*(t*(1-t))[:,0]; return P
    for i in range(2):
        for off in((-1,1)):
            o=A([off*3.2*.6,0,off*3.2*.8]); Q=day(A(T[i])+o,A(T[i+1])+o,(3.5,4)[i]); [s.tube('kim',Q+A([0,dy,0])+o*k,.17,'#2a2e32',3,cap=False) for dy,k in((0,-.12),(0,.12),(-.9,0))]
            for t,c in(((.30,'#1f2529'),(.74,'#1f2529')) if off<0 else ((.52,'#1f2529'),)):
                if i==1 and off>0 and t>.6: continue
                p=Q[int(round(t*8))]; 
                with s.at(p[0],p[1],p[2],-40,1.15): s.box('kim',0,-.4,0,3.4,.8,.8,'#3a3f44'); s.tube('kim',[(0,-.2,0),(.9,-1.6,0),(0,-3,0)],.28,'#3a3f44',5); s.loft('son',s.rect(4.6,3.8,.9),[(-.6,-7),(0,-6.4),(0,-5.6)],'#f0ede4',sub=99,botcap=True); s.loft('bong',s.rect(4.6,3.8,.9),[(0,-5.6),(.15,-4.6),(-.2,-3.7)],'#26343c',sub=99); s.loft('son',s.rect(4.6,3.8,.9),[(-.2,-3.7),(-.2,-3.4),(-.8,-3)],'#f0ede4',sub=99,cap=True)
    with s.env():
        r=np.random.default_rng(5); k=0
        while k<22:
            x,z=r.uniform(-74,74),r.uniform(-58,20); h=top(x,z)
            if h<8 or (gx-40<x<gx+38 and z>4) or math.hypot(x-34,z+34)<19 or math.hypot(x-8,z+2)<9 or (x>18 and z>-24 and x<78): continue
            s.pine(x,z,r.uniform(12,18),r.uniform(3.2,4.4),('#3f6f42','#4a7a45','#55854a')[k%3],seed=k,y=h-1,tiers=3); k+=1
        for i in range(8):   # ruong bac thang
            a=np.linspace(0,2*pi,17)[:-1]; e=1-.075*i; P=[(50+i*1.2+27*e*math.cos(q)*(1+.13*math.sin(3*q+1+i*.2)),32-i*5.4+20*e*math.sin(q)*(1+.10*math.sin(2*q+i*.3))) for q in a]; P=[(min(77.6,x),min(61.6,z)) for x,z in P]; s.loft('datho',P,[(0,-.6 if i==0 else 0),(.2,2.2)],'#a5854c',0,i*2.2,0,sub=99,cap=True,capm='co' if i%3 else 'nuoc',capc=('#a9d0c4','#d9c45a','#8fbf4e')[i%3])
        s.flag(-70,2 if 0 else 0,48,22,11); oto(s,-20,54,0,'#e8e8e4','xe'); [s.pot(x,50,1.2,0,seed=int(x)+80) for x in(-50,-28)]; [s.lamp(x,54,17) for x in(-62,6)]
        for x,z,c in((-34,49,'#2f5f9a'),(-42,51,'#c0392b'),(-10,46,'#e8e4da')): s.lathe('tron',[(1.1,0),(.9,2.4),(.5,3.6),(0,3.8)],x,.1,z,7,c); s.blob('tron',x,4.5,z,.7,'#d8a880',1,1,1,0)
def _mau(X,Z,Y,sl):
    """mau dia hinh nui: ruong bac thang xanh vang o thap, rung xanh dam len cao, da xam o cho dung"""
    y=Y[...,None]; a=hx('#86b04c'); b=hx('#d8bf58'); f=hx('#47783a'); d=hx('#8f9086'); g=hx('#7aa84a')
    band=(np.floor(y/3.2)%3)==0; low=np.where(band,b,a); t=np.clip((y-24)/14,0,1); c=low*(1-t)+f*t; e=np.clip((y-2.2)/2,0,1); c=g*(1-e)+c*e; k=np.clip((sl[...,None]-1.7)/.6,0,1)*np.clip((y-26)/12,0,1); return c*(1-k)+d*k
def quang_ninh_l1(s):
    """Bao tang Quang Ninh: ba khoi kinh den nghieng nhu hon than, chu trang lon tren mat tien, bac cap rong, tang than da, hoa va cau thang"""
    K='#1c2126'
    def tam(sang):
        def f(d,W,H):
            r=np.random.default_rng(3); nx,ny=8,8; d.rectangle((0,0,W,H),fill='#14181c')
            for i in range(nx):
                for j in range(ny): v=r.uniform(-7,9)+(j<ny*.55)*sang; c=tuple(int(np.clip(q+v,0,255)) for q in(62,68,76)); d.rectangle((W*(i+.03)/nx,H*(j+.03)/ny,W*(i+.97)/nx,H*(j+.97)/ny),fill=c)
        return f
    s.cell('tam',16,16,tam(16),8); s.cell('bong',16,16,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#0c1014')]+[d.rectangle((W*(i+.02)/6,H*(j+.02)/6,W*(i+.98)/6,H*(j+.98)/6),fill=('#1b2a35','#22343f','#172530')[(i*2+j)%3]) for i in range(6) for j in range(6)],7)
    def chu(L):
        def f(d,W,H,im):
            for t_,y,h,w in L:
                F=font(300,False,False); b=d.textbbox((0,0),t_,font=F); q=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(q).text((4-b[0],4-b[1]),t_,font=F,fill=255,stroke_width=5,stroke_fill=255); q=q.resize((int(W*w),int(H*h)),Image.LANCZOS); im.paste(Image.new('RGBA',q.size,(247,242,222,255)),(int(W*(1-w)/2),int(H*y)),q)
        return f
    s.cell('chu',30,17,chu([('BẢO TÀNG',.02,.40,.70),('QUẢNG NINH',.49,.49,.96)]),11); s.cell('chu2',18,9,chu([('THƯ VIỆN',.02,.42,.74),('QUẢNG NINH',.52,.46,.96)]),9)
    g=s.ground('lat','#cfcac0'); g.paint(('r',-78,46,78,62),'nhua','#8b8e92',edge='#dcd8cc'); g.lines([[(a,54),(a+9,54)] for a in range(-74,70,16)],.7,'#eeeadc'); g.paint(('r',-78,10,-44,42),'co','#6ea048',edge='#dcd8cc'); g.paint(('r',56,12,78,42),'co','#6ea048',edge='#dcd8cc'); g.flowers(('r',-76,12,-46,40),['#e8c84a','#e8508a','#f4f0e4'],.10)
    def khoi(x,z,w,d,h,ng,name='tam',r=0,hs=None):
        """khoi hop mat nghieng: day thu vao, tren loe ra (ng) o mat truoc"""
        with s.at(x,0,z,r):
            B=[(-w/2,-d/2),(w/2,-d/2),(w/2-ng*.2,d/2-ng),(-w/2+ng*.2,d/2-ng)]; T=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]; hs=hs or [h]*4
            for i in range(4):
                j=(i+1)%4; a,b=A([B[i][0],0,B[i][1]]),A([B[j][0],0,B[j][1]]); c,e=A([T[j][0],hs[j],T[j][1]]),A([T[i][0],hs[i],T[i][1]]); L=np.linalg.norm(b-a); n=max(1,round(L/17)); m=max(1,round(h/17)); lo=.38
                u0,v0,u1,v1=s.uv(name); 
                for p in range(n):
                    for q in range(m):
                        f=lambda u,v:(a*(1-u)+b*u)*(1-v)+(e*(1-u)+c*u)*v; nm=name if (q+.5)/m>lo or name!='tam' else 'bong'; uu=s.uv(nm); P=np.stack([np.stack([f((p+k)/n,(q+l)/m) for l in(0,1)]) for k in(0,1)]); s.grid('at' if nm=='tam' else 'at',P,'#ffffff',np.stack([np.stack([[uu[0]+(uu[2]-uu[0])*k,uu[3]+(uu[1]-uu[3])*l] for l in(0,1)]) for k in(0,1)]),flip=True)
            s.quad('son',*[A([T[i][0],hs[i],T[i][1]]) for i in(3,2,1,0)],'#4a525a',99); [s.bar('son',A([T[i][0],hs[i],T[i][1]]),A([T[(i+1)%4][0],hs[(i+1)%4],T[(i+1)%4][1]]),.7,'#3a424a') for i in range(4)]
            [s.box('kim',u,h-.2,v,5,2.4,4,'#8a9096') for u,v in((-w*.2,-d*.2),(w*.15,-d*.05))]
            return
    khoi(-22,-22,62,60,46,5,hs=[46,43,43,46]); khoi(18+8,-28,34,46,33,4,hs=[34,33,33,34]); khoi(60,-26,30,56,31,4,hs=[31,31,29,31])
    ta=math.degrees(math.atan2(5,44))
    with s.at(-22,0,0): 
        P=lambda x,y:A([x,y,3+5*y/45+.35]); u0,v0,u1,v1=s.uv('chu'); s.grid('atm',np.stack([np.stack([P(-26,14),P(-26,41.6)]),np.stack([P(26,14),P(26,41.6)])]),'#ffffff',np.stack([np.stack([[u0,v1],[u0,v0]]),np.stack([[u1,v1],[u1,v0]])]))
        s.box('kim',0,0,3.6,17,8.4,1.6,'#4a545c'); [s.pic('bong',(i-1.5)*4.1,.2,4.5,3.8,7.6,col='#c8e4f0') for i in range(4)]; s.box('son',0,8.4,6.4,22,.9,8,'#3a424a',bot=True)
    with s.at(60,0,0): P=lambda x,y:A([x,y,-2+4*y/30+.35]); u0,v0,u1,v1=s.uv('chu2'); s.grid('atm',np.stack([np.stack([P(-12.4,12),P(-12.4,25)]),np.stack([P(12.4,12),P(12.4,25)])]),'#ffffff',np.stack([np.stack([[u0,v1],[u0,v0]]),np.stack([[u1,v1],[u1,v0]])]))
    # bac cap rong, lan can kinh
    [s.box('da',-6,i*.8,9-i*1.7 if 0 else 14-i*2.2,70,.82,12,'#c9c4b8',sub=9) for i in range(5)]; [s.box('kim',x,.8,19.6-.0,.35,5,.35,'#d5d8da') for x in(-41,29)]; [s.bar('kim',(x,5.6,19.6),(x,8.6,8),.35,'#d5d8da') for x in(-41,29,-6)]
    # tang than va tuong da trang
    with s.at(38,0,30): s.loft('da',s.rect(16,10),[(0,0),(0,1.4)],'#cfcabd',sub=9,cap=True); s.blob('datho',0,6.4,0,5.8,'#3a3d42',4,.86,3,.30,flat=True); 
    with s.at(24,0,34): s.lathe('da',[(3.6,0),(3.6,1.2),(0,1.2)],0,0,0,10,'#cfcabd'); s.silh('vua',[(-3,0),(2.6,0),(3.6,7),(1,12),(-1.2,9),(-3.6,6)],'#efece4',1.6) if 0 else s.blob('vua',0,5,0,3.4,'#efece4',8,1.25,2,.34,flat=True)
    with s.env():
        s.flag(-46,0,24,40,13); [s.flag(-46+k*0-6*(k+1),0,24,30,9,col=c,star=False,ph=k) for k,c in enumerate(('#2f5f9a','#e8b83a'))]
        for i in range(5): s.box('co',-61,i*1.6,14-i*1.0 if 0 else 24-i*3,30,1.7,20-i*2.6,'#6fa84a',sub=14); 
        [s.crown(-72+i*5.6,9.4,14,2.6,('#5f9a40','#4f8038')[i%2],'lanho',8,seed=i,sq=.8,core=.8) for i in range(5)]; [s.pot(x,z,1.2,0,seed=int(x)+90) for x,z in((8,32),(-2,38),(-14,38))]; canh(s,[(68,34,.9),(-68,34,.7)],26,11); [s.palm(x,42,20,7,seed=int(x)+90,lean=.5) for x in(-38,48,60)]
        oto(s,-50,50,0,'#e8e8e4'); oto(s,10,50,0,'#c0392b'); oto(s,44,58,180,'#e8b83a','xe'); [s.lamp(x,43,22,two=True) for x in(-24,30)]
        for x,z,c in((-14,24,'#2f5f9a'),(-8,27,'#c0392b'),(2,23,'#e8e4da'),(14,28,'#e8b83a'),(-24,26,'#5a8f4a')): s.lathe('tron',[(1.1,0),(.9,2.4),(.5,3.6),(0,3.8)],x,.1,z,7,c); s.blob('tron',x,4.5,z,.7,'#d8a880',1,1,1,0)
