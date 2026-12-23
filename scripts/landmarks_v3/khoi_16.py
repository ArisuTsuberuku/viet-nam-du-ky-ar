"""Canh quanh cac tuong dai da tac san (art/statues). Tuong giu nguyen, chi dung lai be, san, cong trinh va cay coi."""
from mau import *
from khoi_12 import daumay
from khoi_14 import _doicay
def _taytron(s,x,z,h,y=0,col='#3f7a34',seed=0,n=3,r=5.2):
    """cay canh cat tang tron"""
    s.tube('go',[(x,y,z),(x+.2,y+h,z)],[.7,.4],'#6b4a30',seg=5,cap=False)
    for i in range(n): t=i/max(n-1,1); s.crown(x,y+h*(.42+.56*t),z,r*(1-.42*t),hx(col)*(.92+.14*t),'lanho',9,seed+i,.46,core=.84,size=.8)
def _nuida(s,cx,cz,w,d,h,col,y0=0,seed=1,n=22,m=17,mu=.62,bac=5.2,lech=0.,m_='da'):
    """vach nui da xep khoi: tiet dien elip vuong, thu dan len dinh, giat khoi theo tang"""
    r=np.random.default_rng(seed); a=np.linspace(0,2*pi,n+1); Y=np.linspace(0,1,m); P=np.zeros((n+1,m,3)); C=np.zeros((n+1,m,3)); ks=r.uniform(.72,1.12,(n,int(h/bac)+3)); c=hx(col)
    for j,t in enumerate(Y):
        q=int(t*h/bac); f=(1-t**1.25)**mu*.94+.06; k=ks[:,q]; k=.7*k+.3*np.roll(k,1); k=np.append(k,k[0]); ca,sa=np.cos(a),np.sin(a); e=.62; X=np.sign(ca)*np.abs(ca)**e; Z=np.sign(sa)*np.abs(sa)**e
        P[:,j]=np.stack([cx+lech*t+X*w/2*f*k,y0+np.full(n+1,t*h),cz+Z*d/2*(f*.75+.25)*k],1); C[:,j]=c*(.86+.16*t+.10*np.sin(q*2.3))
    s.grid(m_,P,np.clip(C,0,1),np.stack([np.broadcast_to(a[:,None]*w/1.7,(n+1,m)),-P[...,1]*1.7],2),smooth=True,flip=True); s.poly(m_,[(p[0],p[2]) for p in P[:-1,-1]],y0+h,c)
def _bonhoa(s,x0,x1,z,y,cols=('#d8403a','#e8c23a','#4f8a3a'),st=3.4,r=1.9,seed=0):
    n=max(1,int(abs(x1-x0)/st)); [s.crown(x0+(x1-x0)*(i+.5)/n,y+r*.5,z,r,cols[i%len(cols)],'lanho',5,seed+i,.75,core=.85,size=.95) for i in range(n)]
def _cot_den(s,x,z,y=0,h=26,k=4):
    s.lathe('kim',[(.9,0),(.5,h*.3),(.3,h)],x,y,z,6,'#6a7076'); s.bar('kim',(x-3,y+h,z),(x+3,y+h,z),.5,'#6a7076'); [s.box('den',x+(i-(k-1)/2)*1.8,y+h+.1,z+.3,1.3,1.1,.5,'#fff2cf') for i in range(k)]
def nghe_an_l2(s):
    """Quang truong Ho Chi Minh, Vinh: tuong Bac tren be hoa cuong do, bac cap rat rong, cay canh cat tang, nui Chung phia sau, cot co truoc san"""
    s.loi=99.
    g=s.ground('lat','#d3cdbf'); g.paint(('r',-78,-62,78,-20),'co','#6b9f45'); g.lines([[(x,28),(x,62)] for x in range(-72,73,12)]+[[(-78,z),(78,z)] for z in(36,46,56)],.5,'#b7ad98'); [g.paint(('r',a,-14,b,24),'co','#74a84c',edge='#dcd6c8') for a,b in((-78,-66),(66,78))]
    g.paint(('r',-26,40,-18,48),'lat','#b0614e',edge='#e0d8c8')
    s.cell('chu',12,2.6,bien('HỒ CHÍ MINH','#a9503c','#f0cf7a','#a9503c',lh=.7),16);
    G='#d6d0c4'; n=11; H=17.6
    s.box('da',0,0,-14,118,H,36,G,sub=17,topm='lat',topc='#d9d3c5'); s.stairs('da',0,0,H,28,4,104,n,'#cdc6b8')
    for sg in(-1,1):
        for i in range(4): s.box('da',sg*55.6,0,25.4-i*6,7,H*(i+1)/4+2.4,6.0,'#e0dacd',sub=20); s.pot(sg*55.6,25.4-i*6,.9,H*(i+1)/4+2.4,'#c9c2b2','hoa',('#c8453a','#4f8a3a')[i%2],seed=i+4*sg)
        for i,x in enumerate((20,31.5,43,54)): s.pot(sg*x,-6-1.5*i,.95,H,'#a5492f','x'); _taytron(s,sg*x,-6-1.5*i,11.5-(i%2)*1.6,H+1.6,'#3f7a34',seed=i*5+sg+9,n=4 if i%2==0 else 3,r=4.9)
        _cot_den(s,sg*70,34,h=24)
    [s.rail([(sg*57,-31),(sg*57,2)],H,3,'#e0dacd',cell='contien',post='#e0dacd',every=11,knob=False) for sg in(-1,1)]
    s.loft('datho',s.rect(34,28),[(1.4,0),(1.4,1.4),(0,1.4),(0,5.6),(.6,5.6),(.6,6.4)],'#a9503c',0,H,-10,sub=14,cap=True); s.loft('da',s.rect(25,20),[(.8,0),(0,1),(0,4.4),(.7,5.0),(.7,5.8)],'#d9d4c9',0,H+6.4,-10,sub=14,cap=True)
    s.pic('chu',0,H+1.9,5.5,17,3.2)
    s.tuong('nghe_an_l2',0,H+12.2,-10,53.)
    with s.env():
        _doicay(s,0,-46,64,14,27,22,3,R=5.6); _doicay(s,-50,-48,26,12,17,8,5,R=5); _doicay(s,52,-48,26,12,18,8,8,R=5); [s.palm(sg*70,z,25,8,seed=int(z)+4*sg,lean=.6) for sg in(-1,1) for z in(-8,14)]
        s.loft('da',s.rect(8,8),[(0,0),(0,1.6),(-1,1.6),(-1,2.6)],'#a9503c',-22,0,44,cap=True); s.flag(-22,2.6,44,44,14); [_bonhoa(s,a,b,57,0,seed=int(a)+90) for a,b in((-60,-30),(-14,14),(30,60))]; [s.lamp(x,50,17,two=True) for x in(-44,44)]
def lai_chau_l3(s):
    """Tuong dai Bac Ho voi dong bao cac dan toc Lai Chau: nhom tuong da trang truoc khoi nui da xep"""
    s.loi=99.
    g=s.ground('lat','#cfcabd'); g.lines([[(x,30),(x,62)] for x in range(-72,73,12)]+[[(-78,z),(78,z)] for z in(38,50)],.5,'#b2a994'); [g.paint(('r',a,-62,b,30),'co','#6da047',edge='#dcd6c8') for a,b in((-78,-54),(54,78))]; g.paint(('r',-54,-62,54,-44),'co','#6da047')
    G='#d8d3c8'; s.box('da',0,0,-6,108,6,76,G,sub=17,topm='lat',topc='#d3cec0'); s.box('da',0,6,-8,92,5.4,64,G,sub=17,topm='lat',topc='#d9d4c7'); s.stairs('da',0,0,6,38,31.6,70,4,'#cbc5b8',cheek=3); s.stairs('da',0,6,11.4,30,23.6,60,4,'#cbc5b8',cheek=3)
    D='#9aa3a8'; y=11.4
    _nuida(s,0,-24,62,26,104,D,y,3,26,24,.52,5.4,2.); _nuida(s,-29,-22,32,22,50,'#8f999f',y,5,18,12,.45,5.); _nuida(s,31,-22,36,22,58,'#939ca1',y,8,18,13,.45,5.); _nuida(s,-41,-18,14,14,24,'#a2abb0',y,11,12,7,.5,4.6); _nuida(s,44,-17,14,14,28,'#8f999f',y,14,12,7,.5,4.6)
    [s.blob('datho',x,y+a*.55,z,a,c,i,.62,2,.22,flat=True) for i,(x,z,a,c) in enumerate(((-34,6,9,'#a9b1b5'),(-18,8,10,'#a2abb0'),(0,8,11,'#aab2b6'),(18,8,10,'#a2abb0'),(34,6,9,'#a9b1b5')))]
    s.loft('datho',[(-42,-10),(42,-10),(44,4),(34,14),(12,17),(-12,17),(-34,14),(-44,4)],[(1.4,0),(.4,3),(1.0,5.6),(-.4,8.6)],'#a6aeb2',0,y,0,sub=10,cap=True,capc='#a9b1b5')
    s.tuong('lai_chau_l3',0,y+8.2,1,29.6)
    with s.env():
        for sg in(-1,1): canh(s,[(sg*66,-46,1.05),(sg*67,-14,.95)],27,10.5); canh(s,[(sg*50,-55,1.1)],27,10); _bonhoa(s,sg*36,sg*52,34.8,0,seed=20+sg); s.lamp(sg*46,44,20,two=True); [s.pot(sg*x,29.6,1.1,6,seed=int(x)+sg) for x in(36,44)]; s.hedge(sg*56,18,sg*76,18,3,3)
def hai_phong_l3(s):
    """Khu di tich Bach Dang Giang: Ngo Quyen, Le Hoan, Tran Hung Dao bang dong vang tren be da cham, ban le, den da; song Bach Dang voi bai coc go"""
    s.loi=99.
    N='#8a4a36'; N2='#6f3828'
    def cham(d,W,H):
        d.rectangle((0,0,W,H),fill=N2); d.rectangle((W*.03,H*.06,W*.97,H*.94),outline='#b8704e',width=int(H*.04)); 
        for i in range(9): x=W*(.1+.1*i); r=H*.24; d.arc((x-r,H*.5-r,x+r,H*.5+r),0,300,fill='#c07a54',width=int(H*.055)); d.arc((x-r*.5,H*.5-r*.5,x+r*.5,H*.5+r*.5),90,400,fill='#b06a48',width=int(H*.05))
    s.cell('cham',16,6,cham,12); [s.cell('t%d'%i,14,2.6,bien(t,N2,'#f0cf7a','#c89a4a'),14) for i,t in enumerate(('LÊ ĐẠI HÀNH','NGÔ QUYỀN','TRẦN HƯNG ĐẠO'))]
    g=s.ground('gach','#a86a52'); g.paint(('r',-78,-62,78,-34),'co','#6b9c45',edge='#cfc3ae'); g.lines([[(x,-32),(x,18)] for x in range(-70,71,14)]+[[(-78,z),(78,z)] for z in(-20,-6,8)],.5,'#8a5542')
    X=np.linspace(-77.8,77.8,20); Z=np.linspace(61.8,20,9); w=lambda x,z:2.4+.5*np.sin(x*.21+z*.13)+.35*np.sin(z*.37-x*.09); s.grid('nuoc',np.stack([np.stack([X,w(X,X*0+z),X*0+z],1) for z in Z],1),'#7d9a7c',np.stack([np.stack([X,X*0+z],1) for z in Z],1),smooth=True); X2=np.stack([np.stack([X,X*0-4.4,X*0+61.9],1),np.stack([X,w(X,X*0+61.8),X*0+61.9],1)],1); s.grid('nuoc',X2,'#5f8068',None)
    [s.quad('nuoc',*(((sg*77.9,-4.4,61.8),(sg*77.9,-4.4,20),(sg*77.9,2.4,20),(sg*77.9,2.4,61.8)) if sg>0 else ((sg*77.9,-4.4,20),(sg*77.9,-4.4,61.8),(sg*77.9,2.4,61.8),(sg*77.9,2.4,20))),'#5f8068',14) for sg in(-1,1)]
    s.box('da',0,0,19.6,155.6,5,3.6,'#b9ae9c',sub=17); s.rail([(-76,18),(76,18)],5,4,'#a86a52',cell='contien',post=N,every=19,pw=2,knob=False)
    k=30.
    for i,(x,w_,h) in enumerate(((-1.45,29,19),(0.,33,19),(1.55,36,19))):
        x=x*k; s.loft('datho',s.rect(w_,32),[(3,0),(3,1.8),(1.6,1.8),(1.6,3.6),(.6,4.4),(0,5),(0,h-3.6),(.8,h-3),(1.6,h-1.8),(1.6,h)],N,x,0,-8,sub=13,cap=True); s.pic('cham',x,5.4,8.1,w_*.94,h-9.4); [s.pic('cham',x+sg*(w_/2+.1),5.4,-8,29,h-9.4,r=90*sg) for sg in(-1,1)]; s.pic('t%d'%i,x,h-2.9+.1,9.7,w_*.62,2.8) if 0 else s.pic('t%d'%i,x,2.1-.2,9.72,w_*.6,2.2)
        s.box('datho',x,0,13.6,w_*.66,5.,4.6,N2,sub=20); s.box('son',x,5,13.6,w_*.7,.5,5.2,'#a8241e'); [s.crown(x+u,6.8,13.6,1.5,c,'lanho',6,seed=int(u)+i*9+5,sq=.8,core=.8) for u,c in((-w_*.26,'#e8c23a'),(w_*.26,'#e8c23a'))]; s.lathe('kim',[(1.1,0),(1.6,.8),(1.9,2.2),(1.2,2.6),(0,2.2)],x,5.5,13.6,10,'#c89a4a'); [s.lathe('tron',[(.7,0),(.7,.8),(0,1)],x+u,5.5,13.6,6,c) for u,c in((-3.4,'#e07a24'),(3.4,'#d8403a'))]
    s.tuong('hai_phong_l3',0,19,-8,k)
    for x in(-68,-21.5,22.5,70):   # den da
        s.lathe('datho',[(2.6,0),(2.6,1),(1.1,2),(1.0,8),(2.2,9.4)],x,0,8,8,N); s.box('datho',x,9.4,8,3.6,3.4,3.6,N2); [s.quad('den',(x-1,10,8+1.9),(x+1,10,8+1.9),(x+1,12.2,8+1.9),(x-1,12.2,8+1.9),'#fff0c0',99)]; s.lathe('datho',[(3.4,0),(3.1,.7),(1.2,2.2),(.4,2.6),(.6,3.4),(0,4)],x,12.8,8,8,N)
    r=np.random.default_rng(1288)
    for i in range(24):   # bai coc
        x=-70+(i%8)*20+r.uniform(-5,5); z=28+11*(i//8)+r.uniform(-3,3); h=r.uniform(8,13); a,b=r.uniform(-.28,.28),r.uniform(-.05,.35); s.tube('go',[(x,-1,z),(x+a*h*.8,h*.8,z+b*h*.8),(x+a*h,h,z+b*h)],[1.15,1.05,.12],('#5a4330','#6b4f38','#4a3828')[i%3],seg=6,cap=False)
    with s.env():
        [_taytron(s,x,-46+3*(i%2),25,0,'#3d7434',seed=i*7,n=5,r=7.6) for i,x in enumerate((-66,-24,22,66))]; [_taytron(s,x,-52,21,0,'#4a8238',seed=i*7+3,n=4,r=7) for i,x in enumerate((-44,0,44))]; s.hedge(-76,-34,76,-34,3,3.4); s.boat(52,52,17,14,2.6,'#6b4630'); s.boat(-48,55,13,-22,2.6,'#7a4a2c')
def gia_lai_l2(s):
    """Tuong hoang de Quang Trung va bao tang Quang Trung: tuong dong tren be da den, bao tang mai ngoi do hai tang, bach diep cat thap, dan trong tran"""
    s.loi=99.
    g=s.ground('lat','#cdbfa8'); [g.paint(('r',a,2,b,54),'co','#6fa348',edge='#dcd2be') for a,b in((-74,-36),(36,74))]; g.lines([[(-36,z),(36,z)] for z in range(10,62,9)]+[[(x,2),(x,62)] for x in(-24,-12,0,12,24)],.5,'#ab9a80'); g.flowers(('r',-72,40,-38,52),['#e8c23a','#d8403a'],.12); g.flowers(('r',38,40,72,52),['#e8c23a','#d8403a'],.12,2)
    T='#efe8d8'; NG='#b5482f'; zb=-34.
    s.cell('cot',14,12,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#5b3222')]+[d.rectangle((W*(i+.08)/4,H*.06,W*(i+.92)/4,H),fill='#7a4630') for i in range(4)]+[d.rectangle((W*(i+.16)/4,H*(.14+.28*j),W*(i+.84)/4,H*(.36+.28*j)),fill=('#9a6242','#8a5438')[j%2]) for i in range(4) for j in range(3)],8); s.cell('ten',16,2.8,bien('BẢO TÀNG QUANG TRUNG','#7c1a16','#f0cf7a'),13); s.cell('bia',10,9,bien('QUANG TRUNG|NGUYỄN HUỆ'.replace('|','\n') if 0 else 'QUANG TRUNG','#1c1a1a','#e0b456','#c89a4a'),12)
    s.box('da',0,0,zb,138,4.4,46,'#c9c1b0',sub=17,topm='lat',topc='#d0a288'); s.stairs('da',0,0,4.4,-4,-11,52,4,'#c4bcab',cheek=3)
    s.box('vua',0,4.4,zb-4,118,15,28,T,sub=17,top=False); [s.pic('cot',-48.4+i*13.8,4.6,zb+10.2,11,12.6) for i in range(8)]; [s.pic('cot',(sg*59.2),4.6,zb-4,14,12,r=90*sg) for sg in(-1,1)]; [s.pic('cot',x,5,zb-18.2,11,11,r=180) for x in(-40,-14,14,40)]
    [s.col('go',-60+i*13.33,4.4,zb+17,1.05,15,'#8a3a26',8,'#c9c1b0') for i in range(10)]; s.box('go',0,18,zb+17,124,1.5,1.4,'#7a3322',sub=24,bot=True)
    s.roof(s.rect(136,46),s.rect(74,15),18.6,14,NG,m='ngoi',lift=3.6,sub=8,nv=4,hip='#f0e8d8',hipr=1.1,z=zb)
    s.box('vua',0,31,zb,64,9.6,17,T,sub=17,top=False); [s.pic('cot',-24.8+i*12.4,32.6,zb+8.7,9,6.8) for i in range(5)]; [s.pic('cot',sg*32.2,32.6,zb,11,6.6,r=90*sg) for sg in(-1,1)]; s.rail([(-34,zb+10.4),(34,zb+10.4)],32,3,'#f0e8d8',every=11.4,post='#f0e8d8',knob=False)
    mainho(s,0,40,zb,78,28,13,NG,noc=46,bo='#f0e8d8',mid=None,m='ngoi',lift=3.4,sub=8,nv=4,r=1.1); s.pic('ten',0,14.4,zb+17.9,38,3.2)
    # be tuong
    s.loft('da',s.rect(50,42),[(0,0),(0,1.6),(-2,1.6),(-2,3.2)],'#b9b0a0',0,0,24,sub=15,cap=True); s.loft('bong',s.rect(30,27),[(3,0),(3,2),(1.6,2),(1.6,3.6),(0,4.4),(-.8,33),(.4,34.4),(1.4,35),(1.4,37)],'#1f1d1e',0,3.2,24,sub=20,cap=True); s.pic('bia',0,16,37.55,17,15) if 0 else s.pic('bia',0,14,37.5,17,14.6)
    s.tuong('gia_lai_l2',0,40.2,24,46.)
    # dan trong + dinh huong
    for sg in(-1,1):
        for z,h in((46,5.),(36,4.4)):
            with s.at(sg*31,0,z): s.lathe('go',[(2.2,0),(3.1,h*.3),(3.3,h*.55),(3.1,h*.8),(2.4,h)],0,1.8,0,14,'#a8241e'); s.lathe('vua',[(2.45,0),(2.3,.4),(0,.5)],0,1.8+h,0,14,'#e8d2a4'); [s.lathe('kim',[(q,0),(q+.05,.4)],0,1.8+h*u,0,14,'#c89a4a') for u,q in((.1,2.7),(.86,3.0))]; [s.bar('go',(a*2.4,0,b*2.4),(-a*1.4,2.4,-b*1.4),.5,'#5a3322') for a in(-1,1) for b in(-1,1)]
    s.lathe('kim',[(2,0),(1.4,.8),(1.1,1.6),(2.8,3.4),(3.1,5),(2.4,5.6),(0,5.2)],0,3.2 if 0 else .1,50,14,'#a8763a'); [s.lathe('kim',[(.45,0),(.5,1.8),(0,2)],2.7*math.cos(q),5.4,50+2.7*math.sin(q),6,'#a8763a') for q in(0,pi)]
    with s.env():
        for sg in(-1,1):
            for z,h in((10,38),(30,34),(48,30)): s.tube('go',[(sg*66,0,z),(sg*66,5,z)],.9,'#6b4a30',5,cap=False); [s.crown(sg*66,4+h*u,z,r_,('#3a6b34','#457a3a')[i%2],'lathong',8,seed=int(z)+i,sq=1.15,core=.8,size=.95) for i,(u,r_) in enumerate(((.10,6.2),(.34,6.6),(.58,5.4),(.80,3.4)))]
            s.pot(sg*44,14,1.4,0,seed=14+sg); s.lamp(sg*31,56,20,two=True); s.flag(sg*40,0,-2,32,9)
def quang_ngai_l3(s):
    """Tuong dai Hai doi Hoang Sa kiem quan Bac Hai (Ly Son): ba nguoi linh va bia da truoc mang tuong cao, san gach, dua, bien"""
    s.loi=99.
    D='#cdb489'; D2='#bfa67c'
    s.cell('ten',34,2.6,bien('HẢI ĐỘI HOÀNG SA KIÊM QUẢN BẮC HẢI',D2,'#5a3a20',D2),12);
    g=s.ground('gach','#b98a6c'); [g.paint(('r',a,-62,b,40),'co','#74a24a',edge='#d8ccb4') for a,b in((-78,-52),(52,78))]; g.paint(('r',-52,-62,52,-42),'co','#74a24a'); g.lines([[(x,36),(x,62)] for x in range(-72,73,12)]+[[(-78,50),(78,50)]],.5,'#94694e')
    s.box('da',0,0,-6,100,6,74,'#cfc3aa',sub=17,topm='lat',topc='#d6cbb4'); s.stairs('da',0,0,6,40,31,62,5,'#c9bda4',cheek=3); s.loft('datho',s.rect(82,46),[(1.4,0),(1.4,1.6),(0,1.6),(0,8.4),(.8,9),(.8,10)],D2,0,6,-3,sub=13,cap=True,capc=D)
    y=16.
    for z_,d_,w0,w1,h_,c in((-24,11,74,55,97,D),):
        with s.at(1,y,z_):
            a0,a1=w0/2,w1/2; q=[(-a0,0),(a0,0),(a1,h_*.94),(a1,h_),(-a1,h_*.90)]; s.silh('datho',q,c,d_)
    for sg in(-1,1): s.loft('datho',s.rect(9,5),[(1,0),(1,1.6),(0,2.2),(-.6,31),(.4,32),(.4,34)],D,sg*37,y,-10,sub=13,cap=True); s.box('datho',sg*19,y,-32,26,70,7,D2,sub=17,taper=1.6)
    s.cell('bia',4,9,lambda d,W,H,im:_chuhan(d,W,H),40); 
    k=40.; s.tuong('quang_ngai_l3',-1.6,y,0,k,tint='#f0dfbe'); hx_,hy_,hz_=.357931793689901,-.5694793618081713,1.0319453182984393
    s.pic('bia',-1.6+(hx_+.02)*k,y+.17*k,(-hy_+.02)*k+.047*k+.15,.25*k,(hz_-.32)*k)
    s.pic('ten',0,9.6,21,62,4.4)
    with s.env():
        for sg in(-1,1): [s.palm(sg*x,z,h,10,seed=int(x+z)+90+sg) for x,z,h in((64,-46,34),(70,-22,30),(62,2,27))]; [s.bush(sg*x,z,3.2,c,seed=int(x+z)) for x,z,c in((57,22,'#4f8a3a'),(64,30,'#d8508a'),(72,24,'#4f8a3a'))]; s.lamp(sg*44,46,20,two=True); [s.pot(sg*36,z,1.2,6,'#b9a27e',seed=int(z)+5) for z in(24,)]
        s.hedge(-50,-46,50,-46,4,5); _bonhoa(s,-48,-34,36,0,seed=3); _bonhoa(s,34,48,36,0,seed=8)
        with s.at(58,0,54,18): s.boat(0,0,20,0,2.2,'#6b4630',None); s.tube('go',[(1,2,0),(1,17,0)],.35,'#6b4a30',5); s.quad('tranh',(1.4,4,.1),(8.4,5,.1),(7,14,.1),(1.4,16.4,.1),'#e2cfa0',99,both=True); [s.box('go',u,0,0,1,1.8,5,'#5a4330') for u in(-5,5)]
def _chuhan(d,W,H):
    d.rectangle((0,0,W,H),fill='#bfa67c'); im=None
    try:
        t=next(p for p in(os.path.join(HERE,'..','..','art','statues','tex_van_ly_hoang_sa.png'),os.path.join(HERE,'..','..','R','art','statues','tex_van_ly_hoang_sa.png')) if os.path.exists(p)); q=Image.open(t).convert('RGB').resize((int(W),int(H)),Image.LANCZOS); d._image.paste(q,(0,0))
    except StopIteration: pass
def dien_bien_l3(s):
    """Tuong dai chien thang Dien Bien Phu tren doi D1: ba chien si dong tren be da ba cap co bon cay, bac thang, thong va dai co"""
    s.loi=99.
    def fn(X,Z): r=np.maximum(np.abs(X)/74,np.abs(Z-4)/60); return np.clip((1-r)*6,0,1)*0+(-.0*X)
    s.cell('ten',30,5,bien('ĐIỆN BIÊN PHỦ  7-5-1954','#8f9f90','#f0d890','#8f9f90',lh=.5),12);
    g=s.ground('lat','#c9c6bd'); g.lines([[(x,40),(x,62)] for x in range(-66,67,12)]+[[(-60,z),(60,z)] for z in(44,54)],.5,'#aba699'); [g.paint(('r',a,-62,b,62),'co','#6da047',edge='#dcd6c8') for a,b in((-78,-60),(60,78))]; g.paint(('r',-60,-62,60,-50),'co','#6da047')
    G=('#7f8f80','#87978a','#8f9f90'); y=0; zc=-6
    L=((112,84,11),(90,64,11),(68,46,13))
    for i,(w,d,h) in enumerate(L):
        s.loft('da',s.rect(w,d),[(0,0),(0,h-1.4),(.7,h-1.2),(.7,h)],G[i],0,y,zc,sub=15,cap=True,capm='lat',capc='#b7bcae'); y+=h
        if i<2:
            w2,d2=L[i+1][:2]; e=(w+w2)/4; f=(d+d2)/4
            for sg in(-1,1): s.box('co',sg*e,y,zc,2+(w-w2)/2-5,1.6,d-3,'#5f9440',sub=30); s.box('co',0,y,zc+sg*f,w2,1.6,(d-d2)/2-3,'#5f9440',sub=30)
            m=int(w2/7.5); [s.crown(-w2/2+(j+.5)*w2/m,y+3,zc+f,2.5,('#c0503a','#4f8a3a','#d8a83a','#5f9a40')[(j+i)%4] if i==0 else ('#4f8a3a','#3f7a34')[j%2],'lanho',7,seed=j+30*i,sq=.85,core=.82) for j in range(m) if not(abs(-w2/2+(j+.5)*w2/m)<9)]
            [s.crown(sg*e,y+3,zc-d2/2+(j+.5)*d2/5,2.5,('#4f8a3a','#c0503a')[(j+i)%2],'lanho',7,seed=j+70+30*i,sq=.85,core=.82) for sg in(-1,1) for j in range(5)]
    s.cell('chu',30,8,lambda d,W,H,im:None,8) if 0 else None
    s.pic('ten',0,y-10.4,zc+23.12,50,8)
    s.tuong('dien_bien_l3',1,y+5.2,zc,28.) 
    s.loft('datho',s.rect(54,30),[(1,0),(.2,1.6),(-.8,3.2),(-3,5.4)],'#5a5248',0,y,zc,sub=10,cap=True)
    s.stairs('da',0,0,11,44.8,37,16,6,'#b7b9ad',cheek=2.4) 
    with s.env():
        for sg in(-1,1): [s.pine(sg*x,z,h,8,seed=int(x+z)+90,tiers=5) for x,z,h in((69,-48,36),(70,-24,32),(68,0,34),(70,24,29))]; _cot_den(s,sg*58,44,h=34,k=5); [s.pot(sg*x,50,1.3,0,'#8a8578',seed=int(x)+sg) for x in(22,40)]; _bonhoa(s,sg*63,sg*76,40,0,seed=sg+5); s.flag(sg*66,0,54,30,10,ph=sg)
        [s.crown(x,5,-56,4.6,('#4f8038','#5f9440')[i%2],'lanho',9,seed=i+200,sq=.9,core=.8) for i,x in enumerate(range(-50,51,14))]
def dong_nai_l2(s):
    """Tuong dai chien thang Long Khanh kieu thap da trang: thap thuon cao, cum tuong nhu moc ra tu chan thap, hai canh tuong phu dieu cong, co do, bon sai"""
    s.loi=99.
    W_='#efece2'
    g=s.ground('lat','#cfc9ba'); g.paint(('c',0,2,58),'lat','#dcd6c8',edge='#b5ab96'); g.lines([[(0,2),(60*math.sin(a),2+60*math.cos(a))] for a in np.arange(12)*pi/6],.5,'#b5ab96'); [g.paint(('r',a,-62,b,-36),'co','#6da047',edge='#dcd6c8') for a,b in((-78,-22),(22,78))]
    s.lathe('da',[(46,0),(46,1.8),(43,1.8),(43,3.6),(0,3.6)],0,0,-4,36,'#d9d4c7'); s.lathe('da',[(37,3.6),(37,5.4),(34,5.4),(34,7.2),(0,7.2)],0,0,-4,32,'#e2ddd0')
    # thap: tiet dien bat giac, loe chan
    t=np.linspace(0,1,12); wd=10.6+4.6*(1-t)+26*(1-t)**4.4; prof=[]; o=A([(-.5,-.24),(-.24,-.5),(.24,-.5),(.5,-.24),(.5,.24),(.24,.5),(-.24,.5),(-.5,.24)]); Y=30+92*t; R=[np.stack([o[:,0]*w,np.full(8,yy),o[:,1]*w*.74-18],1) for w,yy in zip(wd,Y)]; R.append(np.stack([o[:,0]*2.6,np.full(8,127.),o[:,1]*2-18],1)); R=np.stack(R,1); R=np.concatenate([R,R[:1]]); s.grid('da',R,W_,np.stack([np.broadcast_to(np.arange(9)[:,None]*7.,R.shape[:2]),-R[...,1]],2),flip=True)
    # bon chan xoe
    for sg in(-1,1):
        for z0,z1,x0,x1 in((14,-6,34,12),(-34,-26,34,14)):
            q=[(x0-6,z0-4),(x0+3,z0-4),(x0+3,z0+5),(x0-6,z0+5)]; u=[(x1-6,z1-5),(x1+8,z1-5),(x1+8,z1+6),(x1-6,z1+6)]; m=[(.62*a+.38*b,.62*c+.38*d) for (a,c),(b,d) in zip(q,u)]; P=np.stack([np.stack([[sg*a,yy,c] for a,c in L]) for L,yy in((q,7.2),(m,16.),(u,30.))],1); P=np.concatenate([P,P[:1]]); s.grid('da',P,W_,np.stack([np.broadcast_to(np.arange(5)[:,None]*9.,P.shape[:2]),-P[...,1]],2),flip=sg>0)
    s.loft('da',[(-16,12),(16,12),(27,2),(24,-30),(-24,-30),(-27,2)],[(-3,0),(0,2.6),(1.6,3.4),(1.6,5.6)],W_,0,26,0,sub=12,cap=True,botcap=True); s.box('vua',0,7.2,-20,28,19,3,'#8a8478',sub=17); s.lathe('kim',[(2.4,0),(1.8,1),(1.3,1.8),(3.2,4),(3.4,5.8),(2.7,6.4),(0,6)],0,7.2,2,14,'#a8763a')
    s.tuong('dong_nai_l2',0,34,-1,18.6)
    # hai canh phu dieu cong
    def pd(d,W,H):
        r=np.random.default_rng(5); d.rectangle((0,0,W,H),fill='#dcd6c8'); d.rectangle((0,H*.90,W,H),fill='#c4bca9')
        for i in range(13):
            x=W*(i+.5)/13+r.uniform(-.01,.01)*W; h=H*r.uniform(.52,.68); w=W*.026; y0=H*.92; c=('#efeadd','#cdc5b3')[i%2]; d.polygon([(x-w,y0),(x+w,y0),(x+w*.8,y0-h*.55),(x+w*1.0,y0-h*.8),(x-w*1.0,y0-h*.8),(x-w*.8,y0-h*.55)],fill=c,outline='#a59c88'); d.ellipse((x-w*.55,y0-h*1.04,x+w*.55,y0-h*.8),fill=c,outline='#a59c88'); d.line((x+w*.8,y0-h*.7,x+w*1.9,y0-h*(1.05 if i%3 else .5)),fill='#b0a793',width=max(3,int(W*.006)))
    s.cell('pd',34,13,pd,9)
    for sg in(-1,1):
        A_=np.linspace(28,86,5)
        for i,(a,b) in enumerate(zip(A_,A_[1:])):
            pa,pb=[(sg*56*math.sin(math.radians(q)),6-56*math.cos(math.radians(q))) for q in(a,b)]; h0,h1=20-2.2*i,20-2.2*(i+1); u0,v0,u1,v1=s.uv('pd'); ua,ub=[u0+(u1-u0)*((i+k)/4) for k in(0,1)]
            L=(pa,pb) if sg<0 else (pb,pa); hh=(h0,h1) if sg<0 else (h1,h0); uu=(ua,ub) if sg<0 else (ub,ua); 
            F=np.stack([np.stack([[p[0],0,p[1]],[p[0],h,p[1]]]) for p,h in zip(L[::-1],hh[::-1])]); s.grid('at',F,'#ffffff',np.stack([np.stack([[q,v1],[q,v0]]) for q in uu[::-1]]),flip=False)
            N_=lambda p,e:(p[0]*(1+e/56),6+(p[1]-6)*(1+e/56)); B=[N_(p,3) for p in L]; s.grid('da',np.stack([np.stack([[p[0],0,p[1]],[p[0],h,p[1]]]) for p,h in zip(B[::-1],hh[::-1])]),W_,None,flip=True); s.grid('da',np.stack([np.stack([[p[0],h,p[1]],[q[0],h,q[1]]]) for p,q,h in zip(L[::-1],B[::-1],hh[::-1])]),W_,None,flip=True)
            if i==3: p,q,h=(pb,N_(pb,3),h1); s.quad('da',(p[0],0,p[1]),(q[0],0,q[1]),(q[0],h,q[1]),(p[0],h,p[1]),W_,both=True)
    with s.env():
        for sg in(-1,1): [s.flag(sg*x,0,z,h,10,ph=x) for x,z,h in((72,26,48),(66,33,46),(60,40,44))]; [s.pot(sg*x,z,1.7,0,'#a5492f',seed=int(x)+sg) for x,z in((20,48),(42,42),(54,22))]; canh(s,[(sg*68,-50,1.),(sg*44,-54,1.1),(sg*70,-28+0,.8)],28,11)
        [s.pot(x,55,1.2,0,'#a5492f','tue',seed=int(x)+44) for x in(-32,0,32)]; s.pine(-22,-56,30,7,seed=3); s.pine(22,-56,32,7,seed=4)
def tay_ninh_l3(s):
    """Tuong Phat Ba Tay Bo Da Son tren dinh nui Ba Den: dai tron nhieu tang mau vang, vanh loe dong, sanh kinh, ho phan chieu, hai canh bac cap co den, may nui"""
    s.loi=99.
    V='#d9a441'; V2='#f0c860'; 
    s.cell('kinh',10,6,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#8a6a3a')]+[d.rectangle((W*(i+.06)/3,H*.08,W*(i+.94)/3,H*.92),fill=('#ffe7a8','#4a5a60','#ffdf94')[i]) for i in range(3)],7); s.cell('sen',5,4,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c08a34')]+[d.pieslice((W*.08,H*.1,W*.92,H*1.9),180,360,fill='#f0cc70')]+[d.pieslice((W*.24,H*.34,W*.76,H*1.7),180,360,fill='#d9a441')],14)
    g=s.ground('lat','#c4bfb2'); g.paint(('ring',0,4,55,62),'lat','#e2dccd'); [g.paint(('p',[(sg*78,-62),(sg*40,-62),(sg*78,-20)]),'co','#6da047',rough=.4) for sg in(-1,1)]; [g.paint(('p',[(sg*78,62),(sg*48,62),(sg*78,34)]),'co','#6da047',rough=.4) for sg in(-1,1)]
    s.lathe('da',[(56,0),(56,2.2),(53.5,2.2),(53.5,.6)],0,0,4,36,'#8d8a84'); a=np.linspace(0,2*pi,41); Rr=np.linspace(0,53.6,7); P=np.stack([np.stack([np.sin(a)*r,a*0+1.5,4+np.cos(a)*r],1) for r in Rr],1); s.grid('nuoc',P,'#4f7f8f',P[...,[0,2]],flip=True,ao=.5)
    s.lathe('bong',[(31,1),(31,4.6),(28,5),(0,5)],0,0,4,36,'#33302e'); s.lathe('vua',[(22,5),(22,14)],0,0,4,20,'#efe8d6'); 
    for i in range(14): a=2*pi*(i+.5)/14; s.pic('kinh',22.2*math.sin(a),5.2,4+22.2*math.cos(a),9,8,r=math.degrees(a),ao=.4)
    s.lathe('son',[(22.4,0),(28,1.2),(36,4.2),(42.4,8.6),(43.4,10)],0,13.6,4,36,'#c98a48'); s.lathe('son',[(43.4,0),(43.4,1.4),(40,1.4)],0,23.6,4,36,V2)
    y=25.; R=(40,34,28.4,23,18)
    for i,r in enumerate(R):
        h=4.2; s.lathe('son',[(r+.6,0),(r+.6,.8),(r,1),(r,h-.8),(r+.5,h-.5),(r+.5,h),(max(r-6.6,12),h)],0,y,4,30,'#e8b04a' if i%2 else '#dca23c'); n=int(2*pi*r/5.2)
        for j in range(n): q=2*pi*j/n; s.pic('sen',(r+.12)*math.sin(q),y+1.,4+(r+.12)*math.cos(q),4.6,2.5,r=math.degrees(q),ao=.5)
        if i<4: [s.lathe('den',[(.42,0),(.5,.8),(0,1.5)],(r-1)*math.sin(q),y+h,4+(r-1)*math.cos(q),5,'#fff0b8',ao=0.) for q in np.arange(10-2*i)*2*pi/(10-2*i)]
        y+=h
    # toa sen
    def canhsen(n,r0,L,e,w,c,y_,m_='son'):
        for j in range(n):
            q=2*pi*(j+.5*(n%3))/n; u=np.linspace(0,1,4); v=np.linspace(-1,1,4); hw=w*np.sin(np.clip(u*.86+.14,0,1)*pi)**.7*(1-u**6*.8); rr=r0+L*np.sin(u*1.35)*.86; yy=e*u**1.5; X=np.stack([np.stack([v_*hw,yy+.5*abs(v_)*hw*.5,rr-.18*v_*v_*hw],1) for v_ in v]); 
            with s.at(0,y_,4,math.degrees(q)): s.grid(m_,X,c,None,smooth=True,ao=.5); s.grid(m_,X,hx(c)*1.0,None,smooth=True,flip=True,ao=.25)
    s.lathe('son',[(12,0),(14.4,3),(14.2,5.4),(0,5.4)],0,y,4,24,'#b5763a'); canhsen(12,10.6,9,5.6,3.0,'#cf9a48',y+.3); canhsen(12,10.4,5.6,7.,2.8,'#dfae58',y+.8)
    s.tuong('tay_ninh_l3',0,y+5.2,4.8,41.)
    # hai canh bac cap
    for sg in(-1,1):
        with s.at(sg*50,0,-2,90*sg): s.stairs('da',0,0,22,20,-4,13,9,'#e4dfd2',cheek=2.4,ch=2.6)
        with s.at(sg*50,0,-2,90*sg): [s.lathe('den',[(.6,0),(.8,.9),(0,2)],u*7.8,24.8-k*5.5 if 0 else 22-(k*5.5)+2.4,-2+k*6,6,'#fff0b8',ao=0.) for u in(-1,1) for k in range(4)]
        s.box('da',sg*41,0,-2,12,22,18,'#e4dfd2',sub=17); s.quad('kinh' if 0 else 'vua',(sg*46.9,1,-2),(sg*46.9,1,-2.1),(sg*46.9,1.1,-2.1),(sg*46.9,1.1,-2),'#e4dfd2') if 0 else None
    for j in range(8): q=2*pi*(j+.5)/8; r_=44; s.lathe('nhua',[(2.2,0),(1.8,.4),(0,.5)],r_*math.sin(q),1.6,4+r_*math.cos(q),8,'#4f8a4a'); [s.crown(r_*math.sin(q),3,4+r_*math.cos(q),1.7,'#e8b0c0','lanho',6,seed=j,sq=.7,core=.8)]
    with s.env():
        for x,z,h in((-66,-50,1.),(66,-50,1.),(-50,-56,.8),(50,-56,.85),(70,52,.75)): canh(s,[(x,z,h)],26,10.5)
        [s.rock(x,z,r_,0,'#8f8b80',int(x+z)+90,.8) for x,z,r_ in((-60,-38,7),(62,-40,6))]; [s.crown(x,3,z,4.2,('#4f8038','#5f9440')[i%2],'lanho',9,seed=i+300,sq=.85,core=.8) for i,(x,z) in enumerate(((-56,-48),(54,-50),(-74,-40),(74,-38),(-64,58),(66,58),(-30,-58),(30,-58),(0,-59)))]; [s.lamp(sg*66,46 if 0 else 40,16) for sg in(-1,1)]
def da_nang_l2(s):
    """Chua Linh Ung, Son Tra: tuong Quan The Am trang dung tren toa sen, thap bat giac; chinh dien mai xanh, cong tam quan, ban dao xanh va bien"""
    s.loi=99.
    X_='#3f8f7a'; T='#f2ecdc'
    s.cell('cua',7,9,cua_ban(),7); s.cell('song',14,4,song,8); s.cell('cua8',12,9,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#efeade'),d.rectangle((W*.22,H*.30,W*.78,H),fill='#5a3524'),d.pieslice((W*.22,H*.06,W*.78,H*.56),180,360,fill='#5a3524'),d.rectangle((W*.49,H*.10,W*.51,H),fill='#efeade'),d.rectangle((W*.28,H*.40,W*.46,H*.94),fill='#8a5a3a'),d.rectangle((W*.54,H*.40,W*.72,H*.94),fill='#8a5a3a')],12); s.cell('may',14,5,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c9d3d4')]+[d.arc((W*(i-.4)/6,H*(.14+.36*(i%2)),W*(i+1.0)/6,H*(.76+.36*(i%2))),150,420,fill='#8fa3a8',width=int(H*.07)) for i in range(7)]+[d.ellipse((W*(i+.2)/6,H*(.30+.3*((i+1)%2)),W*(i+.6)/6,H*(.62+.3*((i+1)%2))),fill='#f4f6f4') for i in range(6)],12); s.cell('ten',14,2.6,bien('CHÙA LINH ỨNG','#7c1a16','#f0cf7a'),13)
    def y(X,Z): b=np.clip((-Z-26+X*.10)/30,0,1); return 0*X+b**1.3*(24+6*np.sin(X*.09+1)+3*np.sin(X*.21))*np.clip((X+92)/40,.2,1)
    g=s.ground('lat','#d9d3c4'); g.paint(('p',[(-78,-62),(78,-62),(78,-26),(-78,-20)]),'co','#6a9f48',rough=.4); g.lines([[(x,16),(x,62)] for x in range(-36,37,12)]+[[(-78,z),(78,z)] for z in(28,40,52)],.5,'#b7ad98'); [g.paint(('r',a,10,b,50),'co','#74a84c',edge='#cfc6b2') for a,b in((-76,-52),(54,76))]
    X=np.linspace(-77.9,77.9,22); Z=np.linspace(-20,-61.9,9); XX,ZZ=np.meshgrid(X,Z,indexing='ij'); YY=y(XX,ZZ); P=np.stack([XX,YY+.05,ZZ],2); s.grid('co',P,'#5f9444',P[...,[0,2]],smooth=True); s.grid('co',np.stack([np.stack([X,X*0,X*0-61.9],1),P[:,-1]],1),'#5a7a40',None,flip=True); [s.grid('co',np.stack([np.stack([Z*0+sg*77.9,Z*0,Z],1),P[i]],1),'#5a7a40',None,flip=sg<0) for sg,i in((-1,0),(1,-1))]
    # thap bat giac
    zc=2.; [s.loft('da',s.ngon(r,8),[(0,0),(0,2),(-.4,2.4)],'#dcd6c8',0,yy,zc,sub=15,cap=True) for r,yy in((37,0),(32,2.4),(27.5,4.8))]
    s.loft('vua',s.ngon(20,8),[(0,0),(0,11),(1.4,12),(1.4,13.4),(.2,13.4)],'#f4f1e8',0,7.2,zc,sub=15,cap=True); ap=20*math.cos(pi/8)
    for i in range(8): q=pi/4*i; s.pic('cua8',(ap+.1)*math.sin(q),7.3,zc+(ap+.1)*math.cos(q),12,10.4,r=math.degrees(q))
    s.lathe('vua',[(19,0),(20.6,.6),(20.6,7.2),(19.4,8)],0,20.6,zc,24,'#e8eceb'); n=8
    for i in range(n): 
        q0=2*pi*i/n; u0,v0,u1,v1=s.uv('may'); a=np.linspace(q0,q0+2*pi/n,4); F=np.stack([np.stack([[20.75*math.sin(t),21.4,zc+20.75*math.cos(t)],[20.75*math.sin(t),27.6,zc+20.75*math.cos(t)]]) for t in a]); s.grid('at',F,'#ffffff',np.stack([np.stack([[u0+(u1-u0)*k,v1],[u0+(u1-u0)*k,v0]]) for k in np.linspace(0,1,4)]))
    def canhsen(n,r0,L,e,w,c,y_):
        for j in range(n):
            q=2*pi*(j+.5*(n%3))/n; u=np.linspace(0,1,5); v=np.linspace(-1,1,4); hw=w*np.sin(np.clip(u*.84+.16,0,1)*pi)**.7*(1-u**7*.85); rr=r0+L*np.sin(u*1.4)*.86; yy=e*u**1.5; X=np.stack([np.stack([v_*hw,yy+.4*v_*v_*hw*.4,rr-.2*v_*v_*hw],1) for v_ in v]); 
            with s.at(0,y_,zc,math.degrees(q)): s.grid('vua',X,c,None,smooth=True,ao=.5); s.grid('vua',X,hx(c)*.96,None,smooth=True,flip=True,ao=.25)
    s.lathe('vua',[(15,0),(17.6,4),(17,8),(0,8.4)],0,28.4,zc,24,'#e4e2d8'); canhsen(14,14,12,9.,5.2,'#f6f4ec',28.2); canhsen(12,13.4,8,10.6,4.8,'#fbfaf4',29.6)
    s.tuong('da_nang_l2',0,36.4,zc,57.)
    s.lathe('kim',[(2.6,0),(1.8,1),(1.3,1.8),(3.4,4),(3.6,5.8),(2.8,6.4),(0,6)],0,.1,43,14,'#a8763a'); [s.lathe('kim',[(.45,0),(.5,1.8),(0,2)],3.1*math.cos(q),6.2,43+3.1*math.sin(q),6,'#a8763a') for q in(0,pi)]
    s.stairs('da',0,0,7.2,42,30,14,4,'#d3cdbf') if 0 else s.stairs('da',0,0,7.2,38.6,26.8,15,5,'#d3cdbf',cheek=2,ch=1.6)
    # chinh dien ben trai, tam quan ben phai
    with s.at(-52,0,-12,28,.62): den(s,46,26,13,14,X_,tm='vua',capm='da',capc='#d9d3c4',tw=T,cot='#a8452f',n=5,ye=3,bo='#f0e6cc',dbl=(.6,5),mid=None,sub=10,nv=3,lc='#d9d3c4'); s.pic('ten',0,13.6,14.2,20,3.4)
    with s.at(56,0,-6,-24,.8):
        for x,w,h in((0,13,19),(-13.4,9,14),(13.4,9,14)): [s.box('vua',x+sg*w/2,0,0,2.2,h,3.6,T,sub=20) for sg in(-1,1)]; s.box('vua',x,h-2.4,0,w+2,2.6,3.2,'#b5482f',sub=20,bot=True); mainho(s,x,h+.2,0,w+7,9,5.6,X_,noc=w*.7,bo='#f0e6cc',mid=None,m='ngoi',lift=1.8,sub=7,nv=3,r=.6)
    with s.env():
        r=np.random.default_rng(4)
        for i in range(17):
            x=r.uniform(-74,74); z=r.uniform(-58,-34); yy=float(y(A([x]),A([z]))[0]); s.crown(x,yy+2,z,r.uniform(4.6,6.6),('#4a7d38','#5f9440','#3f7034','#6aa046')[i%4],'lanho',8,seed=i*3,sq=.8,core=.8,size=1.05)
        for sg in(-1,1): [s.pot(sg*x,z,1.6,0,'#a5492f',seed=int(x+z)+sg) for x,z in((24,48),)]; [_taytron(s,sg*x,z,13,0,'#4a8238',seed=int(x+z),n=3,r=5) for x,z in((64,18),(60,38),(70,42))]; s.lamp(sg*42,52,17,two=True)
