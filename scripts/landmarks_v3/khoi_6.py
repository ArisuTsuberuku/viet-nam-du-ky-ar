from kit import *
from khoi_3 import mainho
def _pt(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def hue_l1(s):
    """Cau Truong Tien: 6 vai 12 nhip dan thep hinh vanh luoc bac tren song Huong, phuong do, thuyen rong"""
    B='#dfe3e6'; g0=s.ground
    s.sea('#3f8f96','#8fcabf',lambda X,Z:np.clip((np.abs(X)-52)/14,0,1)*.9,'#2f6f78',nx=16,nz=12,x0=-57,x1=57)
    for sg in(-1,1):   # hai bo song ke da
        x0,x1=(-HX,-57) if sg<0 else (57,HX); s.box('da',(x0+x1)/2,-DE,0,x1-x0,DE+4.4,124,'#a9a294',sub=9,topm='co',topc='#7aa850'); s.box('vua',sg*57.6,4.4,0,1.4,1.1,124,'#d8d2c4',sub=16)
        s.box('nhua',sg*68,4.45,0,21,.35,17,'#8d9094',sub=20); s.box('lat',sg*61,4.45,38,5,.3,44,'#cfc8ba',sub=12); s.box('lat',sg*61,4.45,-38,5,.3,44,'#cfc8ba',sub=12)
    y=12.4; W=13.; n=6; L=114./n
    s.box('nhua',0,y,0,156 if 0 else 118,1.1,W-1.,'#8b8f94',sub=20,bot=True); [s.box('son',0,y-.9,sg*W/2,118,2.1,.8,B,sub=24,bot=True) for sg in(-1,1)]; [s.box('son',0,y+.4,sg*(W/2+2.2),118,.5,3.4,'#cfd4d8',sub=24,bot=True) for sg in(-1,1)]
    for sg in(-1,1): # duong dan len cau
        s.loft('da',[(sg*57 if sg>0 else -78,-W/2-1.5),(78 if sg>0 else -57,-W/2-1.5),(78 if sg>0 else -57,W/2+1.5),(sg*57 if sg>0 else -78,W/2+1.5)],[(0,0),(0,y+.9-4.4)],'#b9b2a4',0,4.4,0,sub=9,cap=True,capm='nhua',capc='#8b8f94')
        for zz in(-1,1): s.rail([(sg*58,zz*(W/2+1.2)),(sg*77.4,zz*(W/2+1.2))] if (sg*zz>0) else [(sg*77.4,zz*(W/2+1.2)),(sg*58,zz*(W/2+1.2))],y+.9,3,'#d8d2c4',cell='contien',post='#d8d2c4',every=6.6,pw=1.3)
    for i in range(n+1): # tru cau
        x=-57+i*L; 
        if 0<i<n: s.loft('da',s.rect(4.6,17,.6),[(1.4,-1.5),(.9,.2),(0,.8),(-.5,y-2.2),(.3,y-1.8),(.3,y-.8)],'#b5aea0',x,0,0,sub=9)
        [s.box('son',x,y,sg*(W/2),1.1,3.4,1.1,B,sub=30) for sg in(-1,1)]
    m=8; q=np.linspace(0,1,m+1)
    for i in range(n): # moi vai hai dan vom
        x0=-57+i*L+.5; w=L-1.; X=x0+w*q; Y=y+1.+9.6*np.sin(q*pi)**.72; Y[0]=Y[-1]=y+1.6
        for sg in(-1,1):
            z=sg*W/2; s.tube('son',np.stack([X,Y,X*0+z],1),.62,B,seg=5,cap=False)
            for k in range(1,m): s.bar('son',(X[k],y+.8,z),(X[k],Y[k],z),.36,B)
            for k in range(1,m-1): a,b=(k,k+1) if k<m/2 else (k,k+1); s.bar('son',(X[a],y+.8 if k>=m/2 else Y[a],z),(X[b],Y[b] if k>=m/2 else y+.8,z),.26,'#c9ced2')
        for k in range(2,m-1): s.bar('son',(X[k],Y[k],-W/2),(X[k],Y[k],W/2),.34,'#cfd4d8')
        for k in range(2,m-2): s.bar('son',(X[k],Y[k],-W/2 if k%2 else W/2),(X[k+1],Y[k+1],W/2 if k%2 else -W/2),.24,'#c9ced2')
    for sg in(-1,1): z=sg*(W/2+3.7); s.box('son',0,y+3.,z,118,.3,.3,B,sub=60); s.box('son',0,y+1.8,z,118,.2,.2,B,sub=60); [s.box('son',-57+i*4.75,y+.8,z,.28,2.4,.28,B,sub=60) for i in range(25)]
    with s.env():
        def thuyen(x,z,r,L=22,c='#c8452f'):
            with s.at(x,0,z,r): s.boat(0,0,L,0,.1,'#8a4a2c',None); s.box('go',0,2.2,0,L*.56,3.4,4.6,'#c8a05a',sub=9); s.roof(s.rect(L*.66,6.6),[(-L*.26,-.05),(L*.26,-.05),(L*.26,.05),(-L*.26,.05)],5.4,2.2,'#d8a23a',m='ngoiong',lift=.8,cong=1.2,sub=5,nv=3,soffit=None,day=.4,hip='#c8452f',hipr=.35); s.tube('tron',[(L*.42,2.2,0),(L*.52,4.4,0),(L*.5,6.8,0),(L*.56,7.6,0)],[.9,.7,.7,.3],'#d8a23a',6)
        thuyen(-24,36,14); thuyen(30,42,-10,19); s.boat(6,-40,17,24,.1); s.boat(-36,-44,13,-15,.1,'#7a4a2c','cho')
        for i,(x,z,h) in enumerate(((-69,34,30),(-70,-34,32),(69,34,30),(70,-36,32),(-68,54,24),(69,56,25))): s.tree(x,z,h,12,'#e0452c' if i%2==0 else '#6a9c42',seed=i,k=4,tr=1.5,cc='#7a3a1e' if i%2==0 else None,y=4.4) if False else s.tree(x,z,h,12,'#e4502f' if i in(0,3,4) else '#6a9c42',seed=i,k=4,tr=1.5,y=4.4)
        for sg in(-1,1): [s.lamp(sg*61.4,z,13,4.4) for z in(20,-20)]; [s.bush(sg*(72+i%2*2),z,2.6,('#d9507a','#e8c23a')[i%2],seed=i+sg,y=4.4) for i,z in enumerate((14,-14,46,-52))]
        for i in range(9): x,z=[(-50,52),(-46,56),(-51,46),(50,-52),(46,-56),(52,-46),(48,54),(52,50),(-50,-54)][i]; s.poly('la',[(x+a,z+b) for a,b in s.ngon(1.7,9)],.12,'#5f9440',ao=.2); 
def son_la_l1(s):
    """Cau Pa Uon: cau dam hop be tong tru rat cao bac qua ho thuy dien, day be cong thuon ve tru, nui hai bo, thuyen dua"""
    f=lambda X,Z:np.sin(X*.09+Z*.06)*.5+np.sin(X*.2-Z*.15+1)*.32+np.sin(Z*.33+X*.17+2)*.2
    s.sea('#2f9a92','#8fd6bf',lambda X,Z:np.clip((np.abs(X)-34)/22,0,1),'#1f6f74',nx=20,nz=14)
    def H(X,Z): t=np.clip((np.abs(X+6*np.sin(Z*.05))-44)/34,0,1); return np.where(t>0,30*t**.8*(1+.35*f(X,Z)+.18*np.sin(Z*.08+np.sign(X))),-1.5)
    def mau(X,Z,Y,sl): k=np.clip((1.6-Y)*.9,0,1)[...,None]; d=np.clip((sl-1.5)*.8,0,1)[...,None]*.6; c=hx('#5f9440')*(1+.18*f(X,Z))[...,None]; return (c*(1-d)+hx('#a5825c')*d)*(1-k)+hx('#c79a68')*k
    a=s.terrain(H,mau,13,26,x0=-HX,x1=-40,base=0,sides='lfb',m='co',skirt='#8a6a4c'); b=s.terrain(H,mau,13,26,x0=40,x1=HX,base=0,sides='rfb',m='co',skirt='#8a6a4c')
    C='#d9d5ca'; y=39.; W=11.; px=[-46,-16,16,46]; n=61; X=np.linspace(-78,78,n); d=np.array([min(abs(x-p) for p in px) for x in X]); h=2.6+5.4*np.clip(1-d/15.5,0,1)**1.9; h=np.where(np.abs(X)>62,2.6,h)
    for sg in(-1,1): z=sg*W*.30; s.grid('vua',np.stack([np.stack([X,y-h,X*0+z],1),np.stack([X,X*0+y,X*0+z],1)],1),C,np.stack([np.stack([X,h],1),np.stack([X,h*0],1)],1),flip=(sg<0),smooth=False)
    s.grid('vua',np.stack([np.stack([X,y-h,X*0-W*.3],1),np.stack([X,y-h,X*0+W*.3],1)],1),hx(C)*.85); s.box('vua',0,y-.2,0,156,1.1,W,'#e6e2d8',sub=20,bot=True); s.box('nhua',0,y+.9,0,156,.25,W-2.4,'#7d8186',sub=16); [s.box('tron',-74+i*9.2,y+1.16,0,4.4,.06,.35,'#f4f1e8',sub=60,ao=0) for i in range(17)]
    for sg in(-1,1): s.box('vua',0,y+.9,sg*(W/2-.35),156,1.2,.7,'#f1eee6',sub=30); s.box('son',0,y+2.8,sg*(W/2-.35),156,.3,.3,'#c9ced2',sub=60); [s.box('son',-76+i*6.33,y+2,sg*(W/2-.35),.35,1,.35,'#c9ced2',sub=60) for i in range(25)]; [s.lamp(-60+i*24,sg*(W/2-.6),8.4,y+.9) for i in range(6)] if sg>0 else 0
    for p in px: # tru hai than thuon
        y0=0 if abs(p)<30 else max(0,min(a(p,0),a(p,5)) if p<0 else min(b(p,0),b(p,5)))-2
        if abs(p)<30: s.box('vua',p,-1,0,13,3.4,15,'#c9c4b8',sub=11)
        for sg in(-1,1): s.loft('vua',s.rect(6.4,2.6,.4),[(.7,0),(0,(y-8-y0)*.96)],C,p+0,y0,sg*3.6,sub=10,cap=False) if False else s.loft('vua',s.rect(2.4,8.4,.4),[(.8,0),(0,y-8.2-y0)],C,p+sg*2.5,y0,0,sub=10,cap=False)
        [s.box('vua',p,y0+(y-8-y0)*k,0,5,1.5,6.6,C,sub=14,bot=True) for k in((.34,.68) if abs(p)<30 else (.5,))]
    with s.env():
        r=s.r
        for i in range(24):
            sg=1 if i%2 else -1; x=sg*r.uniform(55,75); z=r.uniform(-58,58)
            if abs(z)<11: z+=16*np.sign(z+.1)
            yy=(a if sg<0 else b)(x,z)
            if yy<3: continue
            if i%5<2: s.palm(x,z,14,6.4,seed=i,y=yy-.6)
            else: s.tree(x,z,11+r.uniform(0,6),5.6,('#4f8035','#649a40','#5c8f3a')[i%3],m='lanho',seed=i,y=yy-1,k=0,tr=.6,n=12)
        for i,(x,z,rr,c) in enumerate(((-8,34,12,'#c8382f'),(14,46,8,'#2f6fb0'),(-24,48,16,'#e0a52a'))): # thuyen duoi em
            with s.at(x,0,z,rr):
                t=np.linspace(-1,1,13); w=1.5*(1-np.abs(t)**3); yy=1.1+1.6*np.abs(t)**4; [s.grid('go',np.stack([np.stack([t*12,yy*0-.1,sg*w*.4],1),np.stack([t*12.6,yy,sg*w],1)],1),c,flip=(sg<0),smooth=True) for sg in(-1,1)]; s.grid('go',np.stack([np.stack([t*12.4,yy*.75,-w],1),np.stack([t*12.4,yy*.75,w],1)],1),'#8a5a34',flip=True)
                for k in range(7): s.lathe('tron',[(.55,0),(.62,1.1),(.3,1.7),(.42,2.1),(.36,2.7),(0,2.8)],-8+k*2.6,.9,0,6,('#f0ede4',c)[k%2]); s.bar('go',(-8+k*2.6,2.2,0),(-8.8+k*2.6,.3,(1 if k%2 else -1)*3),.16,'#c79a5a')
        s.boat(24,-34,14,-20,.1); s.boat(-22,-42,12,30,.1,'#7a4a2c',None)
def vinh_long_l1(s):
    """Lo gach Mang Thit: cac lo to ong gach nung reu co, nha lo mai ngoi noi, kenh nuoc, ghe cho gach, dong gach"""
    s.cell('lo',5,6.4,lambda d,W,H:[d.pieslice((0,0,W,H*.9),180,360,fill='#241a16'),d.rectangle((0,H*.44,W,H),fill='#241a16'),d.ellipse((W*.24,H*.66,W*.76,H*1.1),fill='#e8702a'),d.ellipse((W*.36,H*.78,W*.64,H*1.1),fill='#ffd06a')],9)
    G='#b9603c'; g=s.ground('dat','#b98a62'); g.paint(('r',-78,34,78,62),'co','#79a64a',rough=.5); g.paint(('r',-78,-62,78,-46),'co','#79a64a',rough=.7); g.paint(('path',[(-78,28),(-20,26),(30,28),(78,26)],7),'dat','#d0a57a',rough=.5)
    # kenh: hop nuoc truoc
    s.box('datho',0,0,34.6,156,.9,1.6,'#9a7a58',sub=14); X=np.linspace(-78,78,16); s.grid('nuoc',np.stack([np.stack([X,X*0+.5,X*0+62],1),np.stack([X,X*0+.5,X*0+35.4],1)],1),'#86a268',np.stack([np.stack([X,X*0],1),np.stack([X,X*0+26],1)],1),ao=.4); s.box('tron',0,-DE,62.02,156,DE+.5,.1,'#6f8a5a',sub=99)
    def lo(x,z,R,h,seed,co=.5):
        prof=[(1.03,0),(1.03,.05),(1.0,.05),(1.0,.36),(1.03,.37),(1.03,.41),(.97,.42),(.93,.52),(.82,.68),(.66,.81),(.46,.91),(.26,.965),(.25,1.03),(.16,1.03),(.15,.98)]; P=[(r_*R,y_*h) for r_,y_ in prof]
        s.lathe('gach',P,x,0,z,20,G); q=np.random.default_rng(seed)
        with s.at(x,0,z):
            for k,a in enumerate((8,98,188,278)):
                with s.at(R*.995*math.sin(math.radians(a)),0,R*.995*math.cos(math.radians(a)),a):
                    s.box('gach',0,0,-.8,R*.72,h*.44,3,hx(G)*.95,sub=9) if k in(0,2) else 0
                    if k in(0,2): s.pic('lo',0,.3,.78,R*.42,h*.33); s.lathe_x('gach',0,h*.44,-.8,R*.36,1.6,hx(G)*.95,12) if 0 else s.poly('gach',[(-R*.36,-2.3),(R*.36,-2.3),(R*.36,.7),(-R*.36,.7)],h*.44,hx(G)*1.05)
                    else: s.pic('lo',0,h*.1,.35,R*.24,h*.16)
            for i in range(int(11*co)): # co, duong xi moc tren vom
                a=q.uniform(0,2*pi); t=q.uniform(.42,.92); r_=np.interp(t,[p[1] for p in prof[3:12]],[p[0] for p in prof[3:12]])*R; s.crown(r_*math.sin(a),t*h+.3,r_*math.cos(a),q.uniform(1.5,3),('#6f9f45','#8ab255','#5b8a3c')[i%3],'lanho',6,seed=i+seed,sq=.7,core=.6)
    for i,(x,z,R,h,co) in enumerate(((-50,2,15,37,.9),(-14,-6,16,41,1.),(24,0,15,38,.7),(58,-8,13.5,34,.9),(-62,-34,13,32,1.),(34,-38,14,34,1.))): lo(x,z,R,h,i,co)
    # nha lo: mai ngoi bac giua cac lo, cot go
    def nha(x,z,w,d,h,hm,r=0):
        with s.at(x,0,z,r):
            [s.box('go',a*(w/2-1.4),0,b*(d/2-1.2),1.2,h,1.2,'#6d4c34',sub=9) for a in(-1,-.33,.33,1) for b in(-1,1)]; s.box('go',0,h-1,d/2-1.2,w-1,1,1,'#6d4c34',sub=12); s.box('go',0,h-1,-d/2+1.2,w-1,1,1,'#6d4c34',sub=12)
            s.roof(s.rect(w,d),[(-w/2+.4,-.05),(w/2-.4,-.05),(w/2-.4,.05),(-w/2+.4,.05)],h,hm,'#b5583a',m='ngoi',lift=0,cong=1.,sub=9,nv=2,soffit='#7d5a40',day=.6,dao=False); s.ridge(w-1,h+hm,0,'#c98a6a',.7,0,'')
    nha(-32,-30,30,22,15,8); nha(4,-32,28,22,14,8.4); nha(41,14,24,17,12,6.4); nha(-31,14,16,15,11,5.6)
    # dong gach
    r=s.r
    for x,z,a,b,c in((41,14,12,6,7),(-31,14,9,5,6),(2,18,11,5.4,6.4),(-66,22,9,5,5),(66,18,10,5,6),(-30,-30,14,8,6),(6,-32,13,8,6)):
        s.box('gach',x,0,z,a,c,b,('#c9683f','#d0784a','#bd5c38')[int(abs(x))%3],sub=5); s.box('gach',x+r.uniform(-1,1),c,z,a*.62,1.6,b*.7,'#d0784a',sub=5)
    # cau vac go + ghe cho gach
    s.box('go',6,.9,40,6,.7,13,'#8a6242',sub=9); [s.box('go',6+a,-.3,z,.8,3.6,.8,'#5f432e') for a in(-3.2,3.2) for z in(38,45.6)]
    with s.env():
        for x,z,L,rr in((24,49,34,3),(-34,52,28,-4)):
            with s.at(x,0,z,rr): s.boat(0,0,L,0,.5,'#7a4a2c',None); s.box('gach',L*.04,2.2,0,L*.46,3.2,4.6,'#c9683f',sub=5); s.box('go',-L*.32,2.4,0,L*.16,4.4,4.4,'#3f7a8a',sub=9); s.box('ngoi',-L*.32,6.8,0,L*.2,.6,5.6,'#a84a36'); s.box('tron',L*.36,2.6,0,2.6,.9,2.6,'#b8382f')
        for i,(x,z,h) in enumerate(((-72,-54,26),(-44,-55,30),(-8,-55,28),(62,-52,30),(74,-30,24),(-73,34,20),(70,36,20))): s.palm(x,z,h,8.6,seed=i)
        for i,(x,z) in enumerate(((-24,-55),(14,-57),(44,-58),(-60,-57))): s.tree(x,z,18,8.6,('#5c8f3a','#6a9c42')[i%2],seed=i,k=2)
        for i in range(8): x=-70+i*20; s.tree(x,37+i%2,6.4,3.4,'#6f9f45',m='lanho',seed=i+30,k=0,tr=.4,n=9) if abs(x-6)>8 else 0
def vinh_long_l3(s):
    """Cau My Thuan: cau day vang hai thap chu H thuon, mat cau cong nhe tren song Tien, tru dan, ghe thuyen, vuon trai"""
    C='#e9e5da'; s.sea('#a08a5c','#c2ae7c',lambda X,Z:np.clip((np.abs(X)-46)/16,0,1),'#7d6a45',nx=14,nz=12,x0=-58,x1=58)
    for sg in(-1,1):
        x0,x1=(-HX,-58) if sg<0 else(58,HX); s.box('datho',(x0+x1)/2,-DE,0,x1-x0,DE+2.6,124,'#8a7350',sub=12,topm='co',topc='#79a64a')
    yd=lambda x:22.+5.*(1-(x/78)**2); n=27; X=np.linspace(-78,78,n); Yd=yd(X); W=14.
    for sg in(-1,1): z=sg*W/2; s.grid('vua',np.stack([np.stack([X,Yd-1.8,X*0+z],1),np.stack([X,Yd+.5,X*0+z],1)],1),C,flip=(sg<0),smooth=False)
    s.grid('nhua',np.stack([np.stack([X,Yd+.5,X*0+W/2],1),np.stack([X,Yd+.5,X*0-W/2],1)],1),'#85898e'); s.grid('vua',np.stack([np.stack([X,Yd-1.8,X*0-W/2],1),np.stack([X,Yd-1.8,X*0+W/2],1)],1),hx(C)*.8)
    for z in(-W/2+.4,W/2-.4,0): s.tube('vua' if z else 'tron',np.stack([X,Yd+(1.1 if z else .62),X*0+z],1),.42 if z else .16,'#f4f1e8',seg=4)
    for sg in(-1,1): s.tube('son',np.stack([X,Yd+2.4,X*0+sg*(W/2-.4)],1),.2,'#cfd4d8',seg=4); [s.bar('son',(x,yd(x)+.6,sg*(W/2-.4)),(x,yd(x)+2.4,sg*(W/2-.4)),.24,'#cfd4d8') for x in np.linspace(-75,75,26)]
    H=74.; T=29.
    for sx in(-1,1):
        x=sx*T; s.loft('vua',s.rect(16,30,2),[(1,-1.4),(1,1.4),(0,2.),(0,3.6)],'#c9c4b8',x,0,0,sub=11,cap=True)
        for sg in(-1,1): # chan thap: loe ra duoi mat cau roi khep dan
            q=[(3.6,sg*8.4),(yd(x)-2,sg*9.6),(yd(x)+8,sg*9.),(H,sg*5.2)]
            for (y0,z0),(y1,z1) in zip(q,q[1:]):
                w0,w1=[4.4-2.0*(v/H) for v in(y0,y1)]; a=[(x+dx*w0/2,y0,z0+dz*w0*.42) for dx,dz in((-1,-1),(1,-1),(1,1),(-1,1))]; b=[(x+dx*w1/2,y1,z1+dz*w1*.42) for dx,dz in((-1,-1),(1,-1),(1,1),(-1,1))]
                for k in range(4): s.quad('vua',a[(k+1)%4],a[k],b[k],b[(k+1)%4],C,10)
            s.box('vua',x,H,sg*5.2,2.8,1.2,2.4,'#d4382f',sub=12)
        s.box('vua',x,yd(x)-5,0,3.6,3.2,19,C,sub=12,bot=True); s.box('vua',x,H*.72,0,3,3.4,12.4,C,sub=12,bot=True)
        for sg in(-1,1):
            for k in range(1,9):
                yt=H-2-(8-k)*2.; zt=sg*(5.2+(H-yt)/(H-yd(x)-8)*3.8)
                for dx in(-1,1):
                    xe=x+dx*(k*3.4+1.2)
                    if abs(xe)>77: continue
                    s.tube('son',[(x+dx*.8,yt,zt),(xe,yd(xe)+.8,sg*(W/2-.4))],.17,'#f4d9a0' if 0 else '#eef0f0',seg=3,cap=False,ao=.3)
    for x in(-68,-59,59,68): 
        yy=2.6 if abs(x)>58 else 0; s.box('vua',x,yy,0,2.6,yd(x)-1.8-yy-1.6,9,C,sub=11); s.box('vua',x,yd(x)-3.6,0,3.4,1.8,14,C,sub=12,bot=True)
    def xe(x,z,c,L=4.2,cao=1.6): y=yd(x)+.6; s.box('bong',x,y+.3,z,L,cao,1.9,c,sub=30); s.box('bong',x-L*.06,y+.3+cao,z,L*.56,cao*.7,1.7,'#3a464c' if L<5 else c,sub=30); [s.lathe_x('den' if 0 else 'tron',x+a*L*.3,y+.35,z+b*.8,.5,.4,'#26282b',8) for a in(-1,1) for b in(1,)]
    for i,(x,z,c,L) in enumerate(((-52,3.4,'#c8382f',4.2),(-10,3.2,'#2f6fb0',7),(18,3.4,'#e8e4da',4.2),(48,3.2,'#e0a52a',7),(-34,-3.4,'#e8e4da',4.2),(6,-3.4,'#3f8a5a',4.2),(38,-3.4,'#c8382f',7))): xe(x,z,c,L,1.5 if L<5 else 2.4)
    with s.env():
        s.boat(-4,38,24,8,.1); s.boat(24,50,17,-14,.1,'#3f7a8a','cho','#e0d3b0'); s.boat(-30,-40,20,20,.1,'#b8443a','cho'); s.boat(16,-44,15,-22,.1)
        for sg in(-1,1):
            for i,(x,z,h) in enumerate(((68,34,26),(72,52,24),(66,-30,27),(72,-50,25))): s.palm(sg*x,z,h,9,seed=i+sg,y=2.4)
            for i,(x,z) in enumerate(((66,20),(72,42),(65,56),(70,-18),(65,-42),(70,-58),(63,46))): s.tree(sg*x,z,12+i%3*2,6,('#5c8f3a','#6a9c42','#4f8035')[i%3],m='lanho',seed=i+sg*7+9,k=0,tr=.6,n=13,y=2.4)
def an_giang_l3(s):
    """Phu Quoc: thap dong ho gach do kieu Venice o thi tran Hoang Hon va Cau Hon hai nhanh cong suyt cham nhau tren bien"""
    s.cell('dh',8,8,lambda d,W,H:[d.ellipse((0,0,W-1,H-1),fill='#cfa45a'),d.ellipse((W*.07,H*.07,W*.93,H*.93),fill='#f7f1de')]+[d.line((W/2+W*.34*math.sin(a),H/2-H*.34*math.cos(a),W/2+W*.42*math.sin(a),H/2-H*.42*math.cos(a)),fill='#3a2f28',width=max(2,int(W*.03))) for a in np.linspace(0,2*pi,13)[:-1]]+[d.line((W/2,H/2,W/2-W*.2,H/2-H*.12),fill='#2f2621',width=max(3,int(W*.05))),d.line((W/2,H/2,W/2+W*.16,H/2-H*.29),fill='#2f2621',width=max(2,int(W*.035)))],13)
    def mt(nen,cua,vien):
        def f(d,W,H):
            d.rectangle((0,0,W,H),fill=nen)
            for j in range(3):
                for i in range(3):
                    x0,x1=W*(i+.24)/3,W*(i+.76)/3; y0,y1=H*(j*.29+.06),H*(j*.29+.25); d.rectangle((x0-W*.02,y0-H*.012,x1+W*.02,y1+H*.012),fill=vien); d.rectangle((x0,y0,x1,y1),fill=cua); d.rectangle((W*(i+.47)/3,y0,W*(i+.53)/3,y1),fill=vien); [d.rectangle((x0,y0+(y1-y0)*k/7,x1,y0+(y1-y0)*(k+.35)/7),fill=vien if cua=='#4a5a60' else '#4c4038') for k in range(1,7)]
                d.rectangle((0,H*(j*.29+.29),W,H*(j*.29+.305)),fill=vien)
            for i in range(3): d.pieslice((W*(i+.18)/3,H*.89-W*.11,W*(i+.82)/3,H*.89+W*.11),180,360,fill='#3a302a'); d.rectangle((W*(i+.18)/3,H*.89,W*(i+.82)/3,H),fill='#3a302a')
        return f
    M=[('#e8b25a','#4a5a60','#f6ead0'),('#d9705a','#4f6f5f','#f3dccb'),('#f0dcb4','#7a4a3a','#fff6e2'),('#8fb7b8','#5a4a40','#eef4ee'),('#e79a7a','#4a5a60','#fbe9dc')]
    for i,m in enumerate(M): s.cell(f'm{i}',12,20,mt(*m),6)
    s.sea('#2f9fc0','#9fe6dc',lambda X,Z:np.clip(1-(Z-2)/26,0,1)*.95,'#1f7f98',nx=18,nz=16)
    y0=3.; s.box('da',0,-DE,-30,156.4,DE+y0,64.4,'#c9b998',sub=11,topm='lat',topc='#dccdb0'); s.box('vua',0,y0,1.4,156,1.,1.4,'#efe6d2',sub=16); s.rail([(-77,.6),(-8,.6)],y0+1,2.6,'#f1e9d6',cell='contien',post='#f1e9d6',every=8.6,pw=1.3); s.rail([(8,.6),(77,.6)],y0+1,2.6,'#f1e9d6',cell='contien',post='#f1e9d6',every=8.6,pw=1.3)
    # day nha Dia Trung Hai bac cap
    r=s.r; k=0
    for z,ys,hs in((-24,y0,17),(-48,y0+6,22)):
        if z<-30: s.box('da',0,y0,-50,156,6,24,'#cdbd9c',sub=11,topm='lat',topc='#dccdb0')
        x=-76.
        while x<74:
            w=r.uniform(11,14.5); w=min(w,77-x); xc=x+w/2; x+=w+.3
            if abs(xc+4)<11 and z>-30: continue
            h=hs+r.uniform(-3,4); i=k%5; k+=1; d=15; s.box('vua',xc,ys,z,w,h,d,M[i][0],sub=12); s.pic(f'm{i}',xc,ys,z+d/2+.06,w-.6,h-.8,m='at'); s.pic(f'm{(i)%5}',xc,ys,z-d/2-.06,w-.6,h-.8,r=180)
            if xc>66 or xc<-66: s.pic(f'm{i}',xc+np.sign(xc)*(w/2+.06),ys,z,d-1,h-.8,r=90*np.sign(xc))
            if k%3: s.roof(s.rect(w+1.6,d+1.6),[(-w*.22,-.05),(w*.22,-.05),(w*.22,.05),(-w*.22,.05)],ys+h,3.8,('#c8623f','#bd5638')[k%2],m='ngoi',lift=0,cong=1.,sub=8,nv=2,x=xc,z=z,soffit=None,day=.7,dao=False)
            else: s.box('vua',xc,ys+h,z,w+.8,1,d+.8,M[i][2],sub=12); s.box('vua',xc,ys+h+1,z,w*.5,3,d*.5,M[i][0],sub=12)
    # thap dong ho
    G='#b9563c'; T='#f0e3c8'; zc=-22.; xc=-4.
    s.loft('gach',s.rect(15,15),[(1.2,0),(1.2,2.4),(0,3),(0,54)],G,xc,y0,zc,sub=7); [s.box('gach',xc+a*7.1,y0+3,zc+b*7.1,2.2,51,2.2,hx(G)*1.08,sub=9) for a in(-1,1) for b in(-1,1)]; s.loft('vua',s.rect(16,16),[(0,0),(1.2,.8),(1.2,2),(0,2.4)],T,xc,y0+54,zc,cap=True)
    for a in(0,90,180,270):
        with s.at(xc,y0,zc,a): s.pic('dh',0,40,7.75,10.4,10.4); [s.box('vua',0,yy,7.6,2.2,7,.5,T,sub=12) for yy in(9,22)]; [s.box('tron',0,yy+.7,7.9,1.3,5.6,.3,'#3a2f28') for yy in(9,22)]
    for a in(-1,1): [s.box('vua',xc+a*5.4,y0+56.4,zc+b*5.4,2.4,10.6,2.4,T,sub=12) for b in(-1,1)]; [s.box('vua',xc+a*5.4 if ax else xc,y0+56.4,zc if ax else zc+a*5.4,1.4,8.4,1.4,T,sub=12) for ax in(0,1)]
    s.lathe('son',[(2.2,0),(1.9,.6),(1.3,2.6),(.5,3.4),(0,3.6)],xc,y0+60,zc,12,'#b8903a'); s.loft('vua',s.rect(14,14),[(0,0),(1.2,.8),(1.2,2),(0,2.4)],T,xc,y0+67,zc,cap=True); s.loft('ngoi',s.rect(13.4,13.4),[(0,0),(-6.5,17)],'#4f8f86',xc,y0+69.4,zc,sub=9); s.lathe('son',[(.5,0),(.3,2),(.8,2.8),(.2,3.6),(0,6)],xc,y0+86,zc,8,'#e0b84a')
    # Cau Hon: hai nhanh cong vut, dau suyt cham
    C='#f3efe6'
    for sg in(-1,1):
        n=22; t=np.linspace(0,1,n); x=sg*(70-68.6*t**1.0); z=8+37*np.sin(t*pi*.62)**1.05+(-7*t**2 if sg<0 else 0); y=y0+.6+13*np.sin(t*pi/2)**1.6; P=np.stack([x,y,z],1); D=nrm(np.gradient(P,axis=0)*A([1,0,1])); Nn=np.cross([0,1,0],D); w=(2.9-1.7*t**3)[:,None]; a,b=P-Nn*w,P+Nn*w
        s.grid('lat',np.stack([a,b],1),'#e3d3b4',flip=False if 1 else True); 
        for e,fl in((a,0),(b,1)):
            lo=e.copy(); lo[:,1]-=1.5; s.grid('vua',np.stack([lo,e],1),C,flip=bool(fl)); rr=e.copy(); rr[:,1]+=2.6; s.tube('son',rr,.26,'#ffffff',seg=5); [s.bar('son',e[i],rr[i],.2,'#ffffff') for i in range(0,n,2)]
        lo=np.stack([b,a],1); lo[...,1]-=1.5; s.grid('vua',lo,hx(C)*.85)
        for i in(3,7,11,15): c=P[i]; s.loft('vua',s.ngon(1.5,8),[(.5,-1.4),(0,0),(-.4,c[1]*.55),(.5,c[1]-1.6)],C,c[0],0,c[2],sub=9)
        P2=P.copy(); 
        for i,cc in((13,'#c8382f'),(16,'#2f6fb0'),(20,'#f0c23a')): c=P[i]; s.lathe('tron',[(.55,0),(.6,1.1),(.35,1.8),(.42,2.2),(.36,2.9),(0,3)],c[0],c[1],c[2],6,cc)
    with s.env():
        for i,x in enumerate((-70,-54,-38,-22,14,28,44,60,72)): s.palm(x,-7.4-(i%2)*2,15+i%3*2,6.6,seed=i,y=y0)
        for x in(-62,-30,22,52): s.lamp(x,-4,9.6,y0)
        s.boat(-46,54,15,14,.1,'#f4f1e8','cho','#e8e4da'); s.boat(50,55,17,-12,.1,'#c8382f','cho','#e8e4da')
        for i,(x,z,rr) in enumerate(((-74,20,4),(-68,24,2.6),(74,18,3.6),(76,26,2.4))): s.rock(x,z,rr,-1,'#9a917f',seed=i)
def dak_lak_l2(s):
    """Thap Nghinh Phong: nhung cot da luc lang cao dan ve giua thanh hai khoi cao nhat, san lat luc giac kieu Ganh Da Dia, bien Tuy Hoa"""
    g=s.ground('lat','#cbc2b2'); s.terrain; r=s.r
    def lg(d,W,H):
        d.rectangle((0,0,W,H),fill='#8d867b'); q=W/6; C=['#c9bfae','#b9ae9c','#d6cdbd','#a89e8e']; h=q*math.sqrt(3)/2
        for i in range(-1,14):
            for j in range(-1,12):
                cx=i*q*.75*1.0; cy=j*h+(h/2 if i%2 else 0); d.polygon([(cx+q*.46*math.cos(k*pi/3),cy+q*.46*math.sin(k*pi/3)) for k in range(6)],fill=C[(i*3+j*5+i*j)%4])
    s.cell('sao',6,6,lg,9)
    g.paint(('r',-78,-62,-46,62),'co','#74a548',rough=.2); g.paint(('r',46,-62,78,62),'co','#74a548',rough=.2); g.paint(('r',-78,36,78,46),'lat','#d8cfbe',10); g.paint(('r',-78,46,78,62),'nhua','#8d9094'); [g.paint(('r',-74+i*16,53.6,-66+i*16,54.4),'vua','#f4f1e8') for i in range(10)]
    HX_=5.2; D='#a89c8b'
    # san luc giac noi thap
    for i in range(-7,8):
        for j in range(-6,6):
            x=i*HX_*1.5; z=(j+.5*(i%2))*HX_*math.sqrt(3)-4; 
            if abs(x)<44 and -44<z<32: d=math.hypot(x/44,(z+6)/36); s.lathe('da',[(HX_*.97,.0),(HX_*.97,.5+.5*((i*7+j*3)%3))],x,0,z,6,hx('#bdb2a0')*(.92+.05*((i*5+j*11)%4)),crease=1) if 0 else s.poly('da',[(x+a*.96,z+b*.96) for a,b in s.ngon(HX_,6,0)],.25+.35*((i*7+j*3)%3),hx('#c9beac')*(.88+.06*((i*5+j*11)%4))) if d<1.05 else 0
    s.loft('da',s.ngon(33,6,0),[(1.4,0),(1.4,1),(0,1.6),(0,2.2)],'#b5a996',0,0,-6,sub=10,cap=True,capm='lat',capc='#d6ccba')
    # cot da: cum hai canh, cao dan toi giua
    def cot(x,z,R,h,c=D,m='da'):
        P=s.ngon(R,6,0); s.loft(m,P,[(0,0),(0,h*.33),(-.02,h*.66),(-.04,h)],c,x,2.2,z,sub=8); s.poly(m,[(x+a*.98,z+b*.98) for a,b in P],2.2+h,hx(c)*1.18)
    R=3.3; dx=R*1.5; dz=R*math.sqrt(3); q=np.random.default_rng(5)
    for sg in(-1,1):
        for i in range(6):
            for j in range(-2,3):
                x=sg*(2.6+R*.5+i*dx); z=(j+.5*(i%2))*dz-6; e=abs(j+.5*(i%2)); h=(78-i*13.4-e*9.5-(i>0)*4)*(1+q.uniform(-.06,.06))
                if i==0 and e<1.1: h=78-e*7
                if h>5 and e<2.4-(i==5)*1: cot(x,z,R*.985,h,hx('#b3a693')*q.uniform(.84,1.1))
    s.box('den',0,3,-6,1.4,66,2,'#ffe2a0',ao=0) if 0 else 0
    for sg in(-1,1): # khoi thap quanh san
        for i in range(9): a=math.radians(20+i*17.5); x=sg*31*math.sin(a) if 0 else sg*(24+7*math.sin(i*1.7)); z=-34+i*7.4; cot(x if abs(z+6)>8 else sg*33,z,2.1,3+((i*5)%4)*1.7,hx('#b0a28f')*(.9+.05*(i%4)))
    with s.env():
        for i,(x,z) in enumerate(((-70,26),(-54,30),(54,30),(70,26),(-72,-4),(72,-4),(-56,8),(56,8))): s.palm(x,z,23+i%3*3,9,seed=i)
        for sg in(-1,1):
            s.hedge(sg*48,34,sg*77,34,2.6,2.6); [s.bush(sg*(52+k*6),18+3*(k%2),2.8,('#d9507a','#f0a03a','#d9507a','#f4d23a')[k%4],seed=k+sg) for k in range(4)]; [s.lamp(sg*(24+k*24),40,12.6,two=True) for k in range(2)]; [s.tree(sg*(52+k*11),-20-6*(k%2),15,7,'#5c8f3a',seed=k+sg*3+5,k=2,tr=.8) for k in range(3)]
    # bien phia sau
    X=np.linspace(-78,78,14); Zs=np.linspace(-46,-62,4); [None]; P=np.stack([np.stack([X,X*0+.45+.0*z,X*0+z+(1.6*np.sin(X*.12) if k==0 else 0)],1) for k,z in enumerate(Zs)],1); s.grid('nuoc',P,(hx('#bfeee2')*A([1,.5,.15,0])[:,None]+hx('#2f98b8')*A([0,.5,.85,1])[:,None])[None].repeat(14,0),ao=.3); s.box('tron',0,-DE,-61.99,156,DE+.45,.1,'#1f7f98',sub=99)
    s.grid('datho',np.stack([np.stack([X,X*0+.5,X*0-46.2+1.6*np.sin(X*.12)],1),np.stack([X,X*0+.12,X*0-39],1)],1)[:,::-1],'#ecdcb4')
def dong_nai_l3(s):
    """Thuy dien Tri An: dap tran be tong tam khoang cua xa, cau truc cong cam cabin trang, ke da, nha may va cot dien"""
    C='#d3cec2'; f=lambda X,Z:np.sin(X*.11+Z*.07)*.5+np.sin(X*.23-Z*.19)*.3
    # ho phia sau cao, song phia truoc thap
    yh=27.; s.sea('#4f9aa0','#e6f4f2',lambda X,Z:np.clip(1-(Z+2)/26,0,1)*np.clip((44-np.abs(X-6))/8,0,1),'#2f6f78',nx=26,nz=16,z0=-8)
    X=np.linspace(-78,78,10); s.grid('nuoc',np.stack([np.stack([X,X*0+yh,X*0-22],1),np.stack([X,X*0+yh,X*0-62],1)],1),'#3f97a0',ao=.4); s.box('datho',0,-DE,-41.8,155.4,DE+yh-.05,39.8,'#7d8a7a',sub=11,top=False); s.box('datho',0,-DE,-15,155.4,DE+.2,14.4,'#8a7355',sub=11)
    # than dap + mat tran
    x0,x1=-38.,50.; n=8; w=(x1-x0)/n; t=np.linspace(0,1,9); zt=-16+30*t**.85; yt=yh-2-(yh-3)*np.clip(t*1.12,0,1)**1.35; 
    for i in range(n):
        xa,xb=x0+i*w+1.3,x0+(i+1)*w-1.3; op=i in(1,2,3,4,5,6); c=(hx('#f4faf9')*np.clip(.4+t*.8,0,1)[:,None]+hx('#8fc4c6')*(1-np.clip(.4+t*.8,0,1))[:,None]) if op else hx('#a9a497')*np.ones((9,3)); s.grid('nuoc' if op else 'vuacu',np.stack([np.stack([t*0+xa,yt+(.5 if op else 0),zt],1),np.stack([t*0+xb,yt+(.5 if op else 0),zt],1)],1),np.stack([c,c],1),np.stack([np.stack([t*0,t*20],1),np.stack([t*0+6,t*20],1)],1)*(1.),ao=.5)
        s.box('son',(xa+xb)/2,yh-(0 if op else 2.4),-15.2,xb-xa,5 if op else 7,1,'#c0563a' if 0 else '#5f7f8f',sub=8); [s.box('son',(xa+xb)/2,yh+(1.4 if op else -1)+k*2.2,-14.5,xb-xa,.5,.5,'#4a6675',sub=30) for k in(0,1)]
        if op: s.bush((xa+xb)/2,14.5,4.6,'#f4faf9',seed=i,y=-1.2) if 0 else s.blob('bong',(xa+xb)/2,.6,14.6,4.4,'#f4faf9',i,.5,2,.4) if hasattr(s,'blob') and 0 else 0
    for i in range(n+1): # tru pin
        x=x0+i*w; P=[(-24,0),(14,0),(9,5),(-1,yh-6),(-6,yh+9),(-24,yh+9)]; q=[(a,b) for a,b in P]
        for sg in(-1,1): 
            V=A([[(x+sg*1.3,b,a) for a,b in q]],float)[0]; tri=[(0,1,2),(0,2,3),(0,3,4),(0,4,5)]; T_=V[A(tri)]; T_=T_ if sg<0 else T_[:,::-1]; s.add('vuacu',T_,np.broadcast_to(A([sg*1.,0,0]),T_.shape),T_[...,[2,1]]*A([1,-1]),C)
        for (a0,b0),(a1,b1) in zip(q[1:5],q[2:]): s.quad('vuacu',(x-1.3,b0,a0),(x+1.3,b0,a0),(x+1.3,b1,a1),(x-1.3,b1,a1),hx(C)*1.03,9)
    y=yh+9; s.box('vua',6,y,-15,x1-x0+6,1.8,18,'#dcd7cb',sub=12,bot=True); [s.box('vua',6,y+1.8,z,x1-x0+6,1.2,.6,'#efeade',sub=20) for z in(-6.4,-23.6)]; [s.box('son',6,y+1.8,z,x1-x0+4,.35,.6,'#6a6f73',sub=30) for z in(-10,-20)]
    # cau truc cong cam
    for xc in(-14,24):
        O='#e07a2a'; yb=y+2.1
        for a in(-5,5):
            for b in(-20,-10): s.box('son',xc+a,yb,b,1.6,1.6,2.6,'#3a3f43'); s.bar('son',(xc+a,yb+1.4,b),(xc+a*.8,yb+18,b+(1 if b<-15 else -1)),1.1,O)
            s.bar('son',(xc+a,yb+6,-19.6),(xc+a*.86,yb+15,-11),.6,O); s.bar('son',(xc+a,yb+6,-10.4),(xc+a*.86,yb+15,-19),.6,O)
        s.box('son',xc,yb+17.6,-15,13,2.4,15,O,sub=9,bot=True); s.box('vua',xc,yb+20,-15,9.4,5.4,8,'#f4f1e8',sub=9); s.box('son',xc,yb+25.4,-15,10.4,.8,9,'#c9ced2'); [s.box('tron',xc+k*2.6,yb+22,-10.9,1.7,2,.2,'#4a626e') for k in(-1,0,1)]; s.box('son',xc,yb+17.8,-4,1.6,1.4,12,O,bot=True); s.box('son',xc,yb+9,.8,.3,9,.3,'#3a3f43')
    # hai vai dap: ke da doc, co
    def bo(xa,xb,sg):
        def H(X,Z): e=np.clip((Z+20)/46,0,1); return np.maximum((yh+8)*(1-e)**1.05+f(X,Z)*1.2*(e>.05)*(e<.95),2.2*np.clip((np.abs(X)-(44 if sg<0 else 56))/6,0,1)+.1)
        def mau(X,Z,Y,sl): k=np.clip((Z+12)/8,0,1)*np.clip((30-Z)/6,0,1); k=k[...,None]; return hx('#6f9f45')*(1-k)+hx('#a59c8c')*k
        return s.terrain(H,mau,8,22,x0=xa,x1=xb,base=0,sides='lfb' if sg<0 else 'rfb',skirt='#8a7355')
    L_=bo(-HX,x0-1.2,-1); R_=bo(x1+1.2,HX,1)
    # nha may ben trai
    s.box('vua',-60,2,42,30,13,18,'#e6dfcd',sub=12); s.box('vua',-60,15,42,31.6,1.4,19.6,'#b8482f',sub=12); [s.box('tron',-72+i*6,6,51.1,3.4,6,.3,'#4a626e') for i in range(5)]; [s.box('tron',-44.9,6,37+i*5,.3,6,3,'#4a626e') for i in range(3)]; s.box('vua',-60,16.4,42,16,3,10,'#e6dfcd',sub=12); s.flag(-48,16,48,13,8)
    with s.env():
        for x,z in((68,34),(64,6)): # cot dien
            yy=R_(x,z)-.5; [s.bar('son',(x+a*3,yy,z+b*3),(x+a*.5,yy+30,z+b*.5),.4,'#8d969b') for a in(-1,1) for b in(-1,1)]; [s.bar('son',(x+a*(3-2.5*k),yy+30*k,z+3-2.5*k),(x-a*(3-2.5*(k+.2)),yy+30*(k+.2),z+3-2.5*(k+.2)),.25,'#8d969b') for a in(-1,1) for k in(0,.2,.4,.6,.8)]; [s.box('son',x,yy+h_,z,w_,.5,.6,'#8d969b') for h_,w_ in((22,13),(27,10))]
        for i in range(14):
            sg=-1 if i%2 else 1; x=(-72+i*2 if sg<0 else 60+i); z=(-56+i*5) if sg>0 else (-54+i*3.4); yy=(L_ if sg<0 else R_)(x,z)
            if -8<z<30 and i%3: continue
            s.tree(x,z,13+i%3*2,6.4,('#5c8f3a','#6a9c42','#4f8035')[i%3],m='lanho' if i%2 else 'la',seed=i,k=0,tr=.6,n=12,y=yy-.6)
        for i in range(7): s.rock(-34+i*13.4,18+2.4*math.sin(i*2.1),2.6+i%3,-1,'#8f8a7d',seed=i,sq=.6)
        for i in range(12): x=-34+i*7.2; s.crown(x,.6,16.5+1.6*math.sin(i*1.9),3.6,'#eef7f7','bong' if 0 else 'lanho',6,seed=i,sq=.5,core=.8,cc='#dff0f0')
        s.boat(12,50,16,12,.1)
def dak_lak_l3(s):
    """Bao tang The gioi Ca phe Buon Ma Thuot: cac khoi mai cong dang nha dai E De dan xen, tuong da toi, vien trang, san co, ruong ca phe"""
    def kn(d,W,H):
        d.rectangle((0,0,W,H),fill='#33302e'); n=11
        for i in range(n): x=W*(i+.5)/n; d.line((x,0,x,H),fill='#6d6660',width=max(2,int(W*.012)))
        for j in range(1,5): d.line((0,H*j/5,W,H*j/5),fill='#5a544f',width=max(2,int(H*.01)))
        d.rectangle((W*.38,H*.62,W*.62,H),fill='#c79a5a'); d.rectangle((W*.40,H*.65,W*.60,H),fill='#4a3a2c')
    s.cell('kn',14,13,kn,9); g=s.ground('co','#6fa045'); g.paint(('r',-60,-40,60,34),'lat','#cbbfae',11,edge='#a89c8a'); g.paint(('path',[(0,62),(0,36)],7),'lat','#d8cfbe',9); g.paint(('r',-78,46,-30,62),'dat','#a5714a',rough=.3); g.paint(('r',30,46,78,62),'dat','#a5714a',rough=.3)
    D='#6d5f55'; T='#f3efe6'
    def nha(x,z,L,w,h,hm,r,vuon=7.):
        """nha dai: mat cat mai cong hinh thuyen up, hai dau mai vuon ra nghieng"""
        with s.at(x,0,z,r):
            n=11; t=np.linspace(-1,1,n); Yc=h+hm*(1-np.abs(t)**1.9); Xc=w/2*(np.sign(t)*np.abs(t)**.92); m=9; V=np.linspace(-1,1,m)
            P=np.zeros((n,m,3)); 
            for j,v in enumerate(V): k=(1-np.abs(t)**1.6); P[:,j]=np.stack([Xc*(1+.10*v*v),Yc+2.6*v*v*k+ -h*.55*np.clip(np.abs(t)-.82,0,1)/.18*0,v*(L/2+vuon*k)],1)
            uv=np.stack([np.broadcast_to(np.linspace(0,w*1.5,n)[:,None],(n,m)),P[...,2]],2); s.grid('ngoi',P,'#5b514b',uv[...,::-1],smooth=True,flip=True) if 0 else s.grid('da',P,'#74675c',uv*1.7,smooth=True,flip=True); Q=P.copy(); Q[...,1]-=1.; s.grid('go',Q,'#a87b4e',uv,smooth=True)
            for j in(0,-1): s.tube('vua',P[:,j]+A([0,-.3,0]),.85,T,seg=6)
            for i in(0,-1): s.tube('vua',P[i]+A([0,-.4,0]),.7,T,seg=5)
            # tuong ben nghieng, cua kinh dau hoi
            for sg in(-1,1): s.quad('da',*[(sg*xx,yy,zz) for xx,yy,zz in(((w/2-1.6,0,L/2-1),(w/2-1.6,0,-L/2+1),(w/2-.6,h+.8,-L/2+1),(w/2-.6,h+.8,L/2-1)) if sg>0 else ((w/2-1.6,0,-L/2+1),(w/2-1.6,0,L/2-1),(w/2-.6,h+.8,L/2-1),(w/2-.6,h+.8,-L/2+1)))],D,7); [s.box('vua',sg*(w/2-.9),0,-L/2+2+k*(L-4)/5,1.,h,.8,T,sub=14) for k in range(6)]
            for zz,rr in((L/2-1.6,0),(-L/2+1.6,180)):
                with s.at(0,0,zz,rr):
                    U=s.uv('kn'); u0,v0,u1,v1=U if len(np.ravel(U))==4 else (0,0,1,1); X_=np.linspace(-1,1,9); yy=h+hm*(1-np.abs(X_)**1.9)-.8; bw=w/2-1.2; lo=np.stack([X_*bw,X_*0,X_*0],1); hi=np.stack([X_*bw,yy,X_*0],1); hh=h+hm; ua=lambda a,b:np.stack([u0+(u1-u0)*(a+1)/2,v1+(v0-v1)*b/hh],1); s.grid('at',np.stack([lo,hi],1),'#ffffff',np.stack([ua(X_,X_*0),ua(X_,yy)],1))
    s.box('lat',0,0,-4,112,1.2,62,'#bdb09d',sub=12)
    with s.at(0,1.2,0): nha(-37,-4,44,24,10,13,12); nha(-9,-10,52,27,12,17,-5); nha(22,-3,42,23,10,13,-14); nha(45,-16,34,20,9,11,-24)
    for x0_,x1_,z in((-28,-18,-8),(6,14,-8)): s.box('da',(x0_+x1_)/2,1.2,z,x1_-x0_,10,24,D,sub=8,topm='lat',topc='#8d8276')
    s.stairs('lat',0,0,1.2,34,27.4,26,3,'#d8cfbe') 
    s.lathe('da',[(9,0),(9,1.4),(8,1.4),(8,.8)],-34,0,40,20,'#bdb09d') if 0 else 0
    # tach ca phe dieu khac + hat
    s.lathe('vua',[(6.4,0),(6.8,.5),(4,.7)],22,1.2,30,20,T); s.lathe('vua',[(2,0),(3,.6),(3.9,2.2),(4.2,4.6),(3.9,4.6),(3.7,3.8),(0,3.8)],22,1.8,30,20,T); s.poly('bong',[(22+a,30+b) for a,b in s.ngon(3.8,14)],5.75,'#4a2a1a',ao=.3); a=np.linspace(-1.2,1.2,7); s.tube('vua',np.stack([22+3.9+2.2*np.cos(a),1.8+2.6+1.5*np.sin(a),a*0+30],1),.5,T,6)
    with s.env():
        for x0_ in(-74,34):
            for i in range(5):
                for j in range(2): x,z=x0_+i*9.4,50.5+j*7.4; s.crown(x,2.6,z,3.1,'#3f7f3a','lanho',10,seed=i*3+j,sq=.85,core=.8); [s.lathe('tron',[(0,0),(.45,.4),(0,.9)],x+2.4*math.cos(k*1.3+i),2.4+k%3*.7,z+2.4*math.sin(k*1.3+i),5,'#c8262a') for k in range(4)]
        for i,(x,z,h) in enumerate(((-70,-44,34),(-46,-54,36),(-12,-56,34),(24,-54,36),(54,-52,34),(72,-34,32),(-72,-8,28),(71,8,26),(-70,30,20),(70,32,20))): s.tree(x,z,h,12-3*(h<25),('#578a3a','#6a9c42','#4c7a34')[i%3],seed=i,k=3)
        for sg in(-1,1): s.palm(sg*13,41,18,7,seed=3+sg); s.lamp(sg*26,40,11); s.hedge(sg*8,44,sg*28,44,2.4,2.4)
