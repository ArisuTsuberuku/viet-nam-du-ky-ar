from kit import *
from khoi_3 import mainho
from khoi_2 import tuongbao
def den(s,w,d,h,hm,mai,tw='#dccfb8',cot='#7a3a24',n=5,ye=1.4,hien=4.,ov=4.,lc='#b5ab9b',tm='vuacu',o='cua',cr=.8,cs=7,base=True,noc=None,capc='#b98a70',capm='gach',dbl=None,sau=None,**k):
    """ngoi den / dinh / nha: nen, tuong ba mat, cot hien, cua ban, mai bon mai. dbl=(ty le, cao co diem): mai chong diem"""
    if base: s.loft('da',s.rect(w+3.4,d+3.4),[(.4,0),(.4,.5),(0,.6),(0,ye-.3),(.3,ye)],lc,0,0,0,sub=11,cap=True,capm=capm,capc=capc)
    kk=dict(bo='#e0d6c4',mid='nguyet',m='ngoi',lift=2.6,sub=6.5,nv=4,r=.9); kk.update(k); b=w/n
    with s.at(0,ye,0):
        zf=d/2-hien; s.box(tm,0,0,-d/2+.6,w,h,1.2,tw,sub=10,top=False); [s.box(tm,sg*(w/2-.6),0,-hien/2,1.2,h,d-hien,tw,sub=10,top=False) for sg in(-1,1)]
        if sau: 
            for i in range(n): s.pic(sau,-w/2+(i+.5)*b,h*.12,-d/2-.05,b*.6,h*.6,r=180)
        for i in range(n): s.pic(o,-w/2+(i+.5)*b,0,zf,b*.95,h*.86)
        s.box('go',0,h*.86,zf-.3,w,h*.14,.9,cot,sub=14)
        if hien>1:
            for i in range(n+1): s.col('go',(-w/2+.8)+i*(w-1.6)/n,0,d/2-.8,cr,h,cot,cs,'#b9b0a2')
            s.box('go',0,h-1.3,d/2-.8,w,1.3,1.1,cot,sub=14,bot=True)
    y=ye+h-.2; W=w+2*ov; D=d+2*ov
    if dbl:
        q,ch=dbl; w2,d2=w*q,d*q; h1=hm*.62; s.roof(s.rect(W,D),s.rect(w2,d2),y,h1,mai,m=kk['m'],lift=kk['lift'],cong=1.3,sub=kk['sub'],nv=3,hip=kk['bo'],hipr=kk['r']*.75,day=.8)
        s.box('go',0,y+h1-.8,0,w2-.6,ch+1,d2-.6,cot,sub=12,top=False); [s.pic('song',sg_x,y+h1+.2,zz,w2*.94 if not rr%180 else d2*.9,ch-.4,r=rr) for sg_x,zz,rr in((0,d2/2-.2,0),(0,-d2/2+.2,180),(w2/2-.2,0,90),(-w2/2+.2,0,-90))]; y=y+h1+ch; W,D=w2+ov*1.9,d2+ov*1.9; mainho(s,0,y-.3,0,W,D,hm*.8,mai,noc=noc or max(2.,W-D*.8),**kk); return y+hm*.8
    mainho(s,0,y,0,W,D,hm,mai,noc=noc or max(2.,W-D*.72),**kk); return y+hm
def song(d,W,H):
    """con song / o thoang duoi mai tren"""
    d.rectangle((0,0,W,H),fill='#4a2a1c'); n=max(8,int(W/H*5))
    for i in range(n): d.rectangle((W*(i+.2)/n,H*.12,W*(i+.75)/n,H*.88),fill='#8a5230')
def maihoi(s,w,L,y,h,col,m='ngoi',bo='#e8cf8a',cong=1.25,n=6,hoi=None,bor=.6,day=.7,nz=3,sof='#8a5a3a',vuon=0.,ht=None):
    """mai hai doc, song mai doc theo z; cong vong xuong; hoi = o hoa van hoac mau"""
    t=np.linspace(0,1,n); Z=np.linspace(L/2,-L/2,nz)
    for sg in(-1,1):
        X=sg*(w/2)*(1-t); Y=y+h*t**cong; P=np.stack([np.stack([X*0+X,Y+vuon*(abs(z)/(L/2))**3,X*0+z],1) for z in Z],0); sl=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]); U=np.stack(np.broadcast_arrays(Z[:,None],-sl[None]),2); s.grid(m,P,col,U,smooth=True,flip=(sg>0)==(1<0) if 0 else sg<0); Q=P.copy(); Q[...,1]-=day; s.grid('go',Q,sof,U,smooth=True,flip=sg>0)
        s.grid(m,np.stack([Q[:,0],P[:,0]],1),hx(col)*.8,flip=sg<0)
        for z in(L/2,-L/2): q=np.stack([X,Y+vuon-.1,X*0+z],1); s.tube('vua',q[::1],bor,bo,seg=4)
    if hoi:
        for z,r in((L/2-.8,0),(-L/2+.8,180)):
            with s.at(0,0,z,r):
                X=np.linspace(-1,1,2*n-1); yy=h*(1-np.abs(X))**cong; P=np.stack([np.stack([X*w/2*.94,X*0+y-.2,X*0],1),np.stack([X*w/2*.94,y+yy*.97,X*0],1)],1)
                if hoi[0]=='#': s.grid(ht or 'vua',P,hoi,P[...,[0,1]]*A([1,-1]))
                else: u0,v0,u1,v1=s.uv(hoi); s.grid('at',P,'#ffffff',np.stack([u0+(u1-u0)*(P[...,0]/(w*.94)+.5),v1+(v0-v1)*(P[...,1]-y)/h],2))
def cham(s,x,z,w,h,G='#c4683f',seed=0,tang=3,cua=True,goc=True,y=0,top=1.,hoc=True,rong=1.,sub=7):
    """thap Cham gach: chan de, than co tru ap va cua gia, dien mo thu nho dan co thap goc, chop da"""
    D='#1f1512'; g2=hx(G)*1.1; r=np.random.default_rng(seed)
    with s.at(x,y,z):
        s.loft('gach',s.rect(w,w),[(w*.12,0),(w*.12,w*.05),(w*.06,w*.08),(w*.06,w*.16),(0,w*.2)],G,0,0,0,sub=sub); hb=h*.42; W=w; yb=0
        for t in range(tang+1):
            y0=yb; H=hb if t==0 else h*(.155-.018*t); ww=W; s.loft('gach',s.rect(ww,ww),[(0,0),(-ww*.01,H)],G,0,y0,0,sub=sub)
            for a in range(4):
                with s.at((ww/2)*math.sin(a*pi/2),y0,(ww/2)*math.cos(a*pi/2),a*90):
                    for u in((-.44,-.26,.26,.44) if t==0 else (-.42,.42)): s.box('gach',u*ww,w*.18 if t==0 else 0,.0,ww*.10,H-(w*.18 if t==0 else 0),ww*.05,g2,sub=sub,top=False)
                    if t==0:   # cua that / cua gia nho ra
                        hh=H*.62; pw=ww*.34; pd=ww*(.22 if a==0 and cua else .09)
                        with s.at(0,0,pd):
                            s.wall('gach',pw,hh,pd+.4,[dict(x=0,w=pw*.46,h=hh*.56,y=0 if a==0 else hh*.1,k='nhon',t=pd*.8,trim=(pw*.07,.4,g2),f=('tron',D if a==0 and cua else hx(G)*.55))],G,sub=sub,back=False)
                            P=[(-pw*.62,hh),(-pw*.5,hh+pw*.32),(-pw*.24,hh+pw*.62),(0,hh+pw*1.05),(pw*.24,hh+pw*.62),(pw*.5,hh+pw*.32),(pw*.62,hh)]; s.silh('gach',P,g2,pd+.3)
                    elif hoc: pw=ww*.26; s.silh('gach',[(-pw*.6,0),(-pw*.6,H*.5),(-pw*.3,H*.85),(0,H*1.12),(pw*.3,H*.85),(pw*.6,H*.5),(pw*.6,0)],g2,ww*.05); s.box('tron',0,H*.08,ww*.05,pw*.42,H*.5,.12,D,sub=40,top=False)
            c=ww*.035; s.loft('gach',s.rect(ww,ww),[(0,0),(c,c*.8),(c,c*1.6),(c*2,c*2.4),(c*2,c*3.4),(c,c*4.2),(-ww*.05,c*4.6)],g2,0,y0+H-c*.6,0,sub=sub,cap=True)
            nx=ww*(.76-.02*t); 
            if goc and t<tang:
                for a in(-1,1):
                    for b in(-1,1): q=ww*.43; e=ww*.075; s.loft('gach',s.rect(e*2,e*2),[(0,0),(-e*.1,e*1.4),(e*.25,e*1.7),(-e*.35,e*2.1),(-e*.45,e*3.),(-e*.98,e*4.6)],hx(G)*r.uniform(.9,1.12),a*q,y0+H+c*3.8,b*q,sub=9)
            yb=y0+H+c*3.8; W=nx
        s.lathe('gach',[(W*.52,0),(W*.56,W*.12),(W*.42,W*.26),(W*.46,W*.42),(W*.30,W*.68),(W*.10,W*.98),(0,W*1.05)],0,yb,0,8,g2); s.lathe('da',[(W*.16,0),(W*.13,W*.22),(0,W*.4)],0,yb+W*.92,0,7,'#a59a8a')
def khmer(s,w,L,h,mai,tuong,vang='#e0ad3c',n=4,hien=5.,y0=0.,xanh='#3f8f6a',hm=None,tier=3,cua='kcua',dau='khoi'):
    """chanh dien Khmer: nen cao co lan can, hang cot hien, mai ba lop chong doc, dau hoi cham vang, duoi rong cong"""
    hm=hm or w*.62; W=w+hien*2
    for i in range(n+1):
        for sg in(-1,1): z=-L/2+.8+i*(L-1.6)/n; s.lathe('vua',[(1.05,0),(1.05,.8),(.72,1.1),(.66,h-2.2),(1.1,h-1.2),(1.25,h)],sg*(W/2-.9),y0,z,7,vang if 0 else '#ead9a8')
    s.box('vua',0,y0,0,w,h,L-hien*2,tuong,sub=10,top=False); 
    m=n; LL=L-hien*2
    for sg in(-1,1):
        for i in range(m):
            with s.at(sg*(w/2+.05),y0,-LL/2+(i+.5)*LL/m,90*sg): s.pic(cua,0,h*.10,.1,LL/m*.5,h*.72)
    for zz,r in((LL/2+.05,0),(-LL/2-.05,180)):
        with s.at(0,y0,zz,r): s.pic(cua,0,0,.1,w*.24,h*.88); [s.pic(cua,sg*w*.33,h*.08,.1,w*.17,h*.72) for sg in(-1,1)]
    for x in(-w*.18,w*.18): 
        for sg in(-1,1): s.lathe('vua',[(1.05,0),(1.05,.8),(.72,1.1),(.66,h-2.2),(1.1,h-1.2),(1.25,h)],x,y0,sg*(L/2-.8),7,'#ead9a8')
    s.box('vua',0,y0+h-.2,0,W+.6,1.1,L+.4,vang,sub=14,bot=True)
    y=y0+h+.8; X_=W+2.4
    # hai mai duoi (chai ra hai ben) + mai chinh hai lop + phan dau thap hon
    for sg in(-1,1):
        P=[(sg*X_/2,y-.6),(sg*X_*.33,y+hm*.26)]
        for z0,z1,dy in((L/2+.6,-L/2-.6,0),): a=[(P[0][0],P[0][1]+dy,z0),(P[0][0],P[0][1]+dy,z1),(P[1][0],P[1][1]+dy,z1),(P[1][0],P[1][1]+dy,z0)]; a=a if sg>0 else [a[1],a[0],a[3],a[2]]; s.quad('ngoi',*a,mai,7); b=[(q[0],q[1]-.6,q[2]) for q in a]; s.quad('go',b[1],b[0],b[3],b[2],'#8a4a2c',14); [s.bar('son',(P[0][0],P[0][1],z),(P[1][0],P[1][1],z),.9,vang) for z in(z0,z1)]
    s.box('vua',0,y,0,X_*.62,hm*.22,L-2,tuong,sub=12,top=False)
    for i in range(tier):
        Li=L*(1.02-.24*i); yi=y+hm*(.20+.13*i); wi=X_*(.70-.05*i); hi=hm*(.80)
        maihoi(s,wi,Li,yi,hi,mai,bo=vang,hoi=dau,cong=1.35,n=5,bor=.55,nz=2)
        for zz in(1,-1):   # duoi rong cong vut tren dau hoi
            with s.at(0,yi+hi-.2,zz*(Li/2),0 if zz>0 else 180): t=np.linspace(0,1,5); s.tube('son',np.stack([t*0,t*hm*.24,.2+1.8*np.sin(t*2.2)*t],1),np.linspace(.55,.12,5),vang,seg=4)
            for sg in(-1,1): t=np.linspace(0,1,4); s.tube('son',np.stack([sg*(wi/2+t*1.9),yi-.2+t**2*2.6,t*0+zz*Li/2],1),np.linspace(.6,.12,4),vang,seg=4)
    return y+hm*(.2+.13*(tier-1)+.8)
def hoakhmer(nen='#8a2a22',v='#e8b840',x='#2f7f6a'):
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=nen); r=np.random.default_rng(3)
        for k in range(130):
            a=r.uniform(-1,1); b=r.uniform(0,1); px=W*(.5+a*.5); py=H*(1-b); q=W*.022*r.uniform(.6,1.5); d.ellipse((px-q,py-q*.7,px+q,py+q*.7),fill=(v,v,x,'#f4dc8a')[k%4])
        d.ellipse((W*.41,H*.42,W*.59,H*.78),fill=v); d.ellipse((W*.44,H*.47,W*.56,H*.73),fill='#f7ecc8'); d.rectangle((0,H*.90,W,H),fill=v); d.rectangle((0,H*.93,W,H*.97),fill=x)
    return f
def kcua(nen='#a5492a',v='#e8b840'):
    def f(d,W,H):
        d.rectangle((0,0,W,H),fill=v); d.polygon([(W*.08,H*.26),(W*.5,H*.02),(W*.92,H*.26)],fill='#f6dc8c'); d.rectangle((W*.14,H*.28,W*.86,H),fill=nen); d.rectangle((W*.485,H*.28,W*.515,H),fill='#4a1c14')
        for i in(0,1):
            for j in range(3): d.rectangle((W*(.19+i*.36),H*(.33+j*.22),W*(.45+i*.36),H*(.50+j*.22)),outline=v,width=max(1,int(W*.02)))
    return f
def canh(s,L,cao=26,R=11,cols=('#4f8035','#649a40','#578a3a','#6a9c42'),k=2,**a):
    """trong cay theo danh sach (x,z[,ti le])"""
    for i,p in enumerate(L): q=p[2] if len(p)>2 else 1.; s.tree(p[0],p[1],cao*q,R*q,cols[i%len(cols)],seed=i*3+int(p[0])%7+3,k=k,**a)
