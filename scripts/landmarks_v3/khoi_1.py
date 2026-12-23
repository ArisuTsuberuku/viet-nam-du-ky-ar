from kit import *
def hue_l2(s):
    """Thap Phuoc Duyen: 7 tang bat giac, gach xam hong, cua vom, mai hien ngoi mong; phia truoc co 4 tru bieu"""
    s.cell('doi',2,13,cau_doi('#efe4cd','#3a4a5c',8,2),9)
    s.use=('contien',); s.cell('cua',4,6,cua_kinh('#5a4a42','#241c1a',2,3,'#33282a'),8)
    g=s.ground('co','#6f9a48'); g.paint(('r',-15,8,15,62),'lat','#c9bda8',16,edge='#9c9284'); g.paint(('c',0,-6,37),'lat','#c4b7a2',14,edge='#978c7d'); g.flowers(('r',-60,30,-24,52),['#e8c84a','#e27a5a','#f4f0e4'],.012); g
    gb='#c49a8a'; gx='#8f8a84'; vi='#d9cdb8'; mai='#8d7766'; Z=-6
    s.loft('da',s.ngon(27),[(0,0),(0,2.6),(-.8,3.2),(-3.2,3.2)],'#b9b0a2',0,0,Z,cap=True,capm='lat',capc='#cabfae',sub=9)
    s.rail(s.ngon(25.6)[5:]+s.ngon(25.6)[:4],0+3.2,4.2,'#cfc6b6',post='#c9bfae') if 0 else None
    s.loft('da',s.ngon(22),[(0,0),(0,3.0),(-1,3.8),(-2.4,3.8)],'#a89f92',0,3.2,Z,cap=True,capm='lat',capc='#bdb2a2',sub=9)
    s.stairs('da',0,0,7,Z+34,Z+20,11,6,'#c6bcac',cheek=2,cc='#b3a898',cm='da')
    y=7.; r=17.2; H=[15.4,13.6,12.6,11.7,10.9,10.1,9.6]
    for t in range(7):
        h=H[t]; ap=r*math.cos(pi/8); sd=2*r*math.sin(pi/8)
        s.loft('vua',s.ngon(r),[(1.0,0),(1.0,1.2),(0,1.8)],vi,0,y,Z,sub=14)
        for i in range(8):
            a=i*45
            with s.at(ap*math.sin(math.radians(a)),y+1.8,Z+ap*math.cos(math.radians(a)),a):
                hb=h-4.6; m='gach'; c=gb if i%2==0 else '#b89184'
                op=[dict(x=0,w=sd*.36 if (t or i) else sd*.44,h=hb*(.40 if t else .50),y=hb*(.16 if t else 0),f=('at','#ffffff','cua'),t=1.6,trim=(.7,.5,vi))] if i%2==0 else []
                s.wall(m,sd,hb,1.8,op,c,sub=12,back=False,rev='#6a5750',seg=4,dau=False)
                if i%2==1 and t<6: s.lathe_x('vua',0,hb*.52,.15,sd*.13,.4,vi,8); s.poly('tron',s.ngon(sd*.085,8),.2,'#4a5f7c') if 0 else s.grid('tron',A([[(0,hb*.52,.3)]*9,[(sd*.09*math.cos(q),hb*.52+sd*.09*math.sin(q),.3) for q in np.linspace(0,2*pi,9)]]),'#4a5f7c')
                for sg in(-1,1): s.quad('vua',(sg*sd*.46-sd*.05,0,.35),(sg*sd*.46+sd*.05,0,.35),(sg*sd*.46+sd*.05,hb,.35),(sg*sd*.46-sd*.05,hb,.35),vi,14)
                s.quad('vua',(-sd*.41,hb-1.3,.35),(sd*.41,hb-1.3,.35),(sd*.41,hb,.35),(-sd*.41,hb,.35),'#7f939e' if t%2 else '#c79a86',14)
        yy=y+h-2.8; s.loft('vua',s.ngon(r),[(0,0),(1.,.7),(2.0,1.7),(2.0,2.3)],vi,0,yy,Z,sub=14)
        r2=r*.905-.15; s.roof(s.ngon(r+3.4),s.ngon(r2+.4),yy+2.2,2.3,mai,m='ngoiong',lift=1.0,cong=1.2,sub=4.5,nv=2,nu0=2,dao=False,z=Z,hip='#cfc4b0',hipr=.5,soffit=None,day=.6,lipc='#7d95a0')
        y+=h+1.2; r=r2
    s.loft('vua',s.ngon(r*.95),[(0,0),(0,1.6),(-1.2,2.2)],vi,0,y-1.0,Z,sub=9); s.roof(s.ngon(r*1.05),s.ngon(.5),y+.9,5.6,mai,m='ngoiong',lift=1.,cong=1.5,sub=3,nv=3,z=Z,hip='#cfc4b0',hipr=.5,soffit=None,day=.5)
    s.lathe('kim',[(1.9,0),(2.1,.8),(1.0,1.6),(2.0,3.2),(2.2,4.4),(1.2,5.6),(.7,6.2),(1.3,7.4),(.9,8.6),(.3,9.6),(0,12.2)],0,y+5.6,Z,10,'#d9b45a')
    # 4 tru bieu + tuong thap
    for x in(-22,-10.5,10.5,22):
        k=1.18 if abs(x)<15 else 1.; s.loft('da',s.rect(4.6,4.6),[(0,0),(0,2.4),(-.6,3)],'#b9b0a2',x,0,44,sub=9); s.box('vua',x,3,44,3.2,17*k,3.2,'#cfc3ad',sub=6); s.loft('vua',s.rect(3.2,3.2),[(0,0),(.9,.6),(.9,1.3),(-.2,1.8),(-.2,3.4),(.8,4),(.8,4.6)],vi,x,3+17*k,44,cap=True); s.lathe('vua',[(.9,0),(1.7,1.2),(1.6,2.2),(.6,3.2),(.9,3.9),(0,5.2)],x,7.6+17*k,44,8,vi)
        s.pic('doi',x,5,45.65,2.0,13*k)
    for x0,x1 in((-46,-24.5),(24.5,46)): s.box('vua',(x0+x1)/2,0,44,x1-x0,6.4,2.2,'#c9bda8',sub=8); s.box('ngoiong',(x0+x1)/2,6.4,44,x1-x0,1.1,3.4,mai,sub=20)
    with s.env():
        for i,(x,z,h,R) in enumerate(((-54,-34,40,15),(52,-38,42,15),(-58,8,30,12),(58,6,31,12),(-30,-50,28,11),(30,-52,27,11))): s.pine(x,z,h,R*.8,'#4d7445',seed=i,tiers=3) if i<2 else s.tree(x,z,h,R,'#5b8b3b',seed=i,k=2,n=9)
        for x in(-13.6,13.6): s.pot(x,30,.9,0,seed=int(x))
def can_tho_l1(s):
    """Nha co Binh Thuy: 5 gian mat tien vom kieu Phap, vua vang, cot chap do nau, cua chop xanh, cau thang doi uon cong, mai ngoi ba nep"""
    s.use=('contien','songsat'); V='#e8c873'; W_='#f3ead6'; DO='#a04a3c'; X='#3f7f78'
    s.cell('chop',6,12,cua_chop('#3d837a','#2a5f58','#5da59b',2),9)
    def hoavan(d,W,H):
        d.rectangle((0,0,W,H),fill='#e2bd62')
        for i in range(7):
            x=(i+.5)*W/7; d.ellipse((x-H*.26,H*.24,x+H*.26,H*.76),outline='#a88a52',width=int(H*.09)); d.ellipse((x-H*.11,H*.39,x+H*.11,H*.61),fill='#8f7a56'); d.arc((x+W/14-H*.3,H*.2,x+W/14+H*.3,H*.8),20,160,fill='#8f7a56',width=int(H*.08))
    s.cell('phu',44,5,hoavan,9)
    def quat(d,W,H):
        d.rectangle((0,0,W,H),fill='#20302e'); c='#86c3cf'
        for i in range(9): a=pi*i/8; d.line([(W/2,H),(W/2-math.cos(a)*W*.5,H-math.sin(a)*H)],fill=c,width=int(W*.03))
        for r in(.35,.68,.97): d.arc((W/2-r*W/2,H-r*H,W/2+r*W/2,H+r*H),180,360,fill=c,width=int(W*.04))
    s.cell('quat',6,3,quat,10)
    g=s.ground('co','#739f49'); g.paint(('r',-52,-40,52,62),'gach','#d0a083',13,edge='#9b8a72'); g.paint(('r',-9,30,9,62),'lat','#d9cdb4',10); g.flowers(('r',-50,36,-30,52),['#d8323c','#ea5a7a'],.05); g.flowers(('r',30,36,50,52),['#d8323c','#ea5a7a'],.05)
    y0=7.; Zf=12.; wd=88.; dp=40.
    s.box('da',0,0,Zf-dp/2,wd+6,y0-1,dp+6,'#a99c86',sub=10); s.loft('vua',s.rect(wd+6,dp+6),[(0,0),(1.2,.3),(1.2,1.0)],W_,0,y0-1,Zf-dp/2,cap=True,capm='lat',capc='#c98f70')
    H=27.
    with s.at(0,y0,Zf):
        xs=[-35,-17.6,0,17.6,35]; ops=[]
        for x in xs: ops.append(dict(x=x,w=8.6 if x else 9.6,h=14.5,k='vom',t=2.6,trim=(1.0,.9,W_)))
        s.wall('vua',wd,H,2.6,ops,V,sub=6,back=False)
        for x in xs:
            w=8.6 if x else 9.6; s.pic('chop',x,0,-2.2,w,14.4); a=s.uv('quat'); 
            th=np.linspace(0,pi,11); X_=np.stack([np.stack([x-np.cos(th)*w/2,np.full_like(th,14.4),th*0-2.0],1),np.stack([x-np.cos(th)*w/2,14.4+np.sin(th)*w/2,th*0-2.0],1)],1); u=(1-np.cos(th))/2; U=np.stack([np.stack([a[0]+(a[2]-a[0])*u,u*0+a[3]],1),np.stack([a[0]+(a[2]-a[0])*u,a[3]-(a[3]-a[1])*np.sin(th)],1)],1); s.grid('at',X_,'#ffffff',U)
            for sg in(-1,1):
                X1=x+sg*(w/2+1.6); s.box('vua',X1,0,.5,1.7,1.6,1.7,W_,sub=30); s.box('vua',X1,1.6,.4,1.3,11.2,1.3,DO,sub=6); s.loft('vua',s.rect(1.3,1.3),[(0,0),(.5,.3),(.2,.8),(.7,1.9),(.7,2.4)],'#8b9196',X1,12.8,.4,cap=True)
            with s.at(x,14.5+w/2+1.5,.9): s.silh('vua',[(-2.2,-.9),(2.2,-.9),(2.8,.6),(1.6,.9),(1.0,2.1),(0,2.8),(-1.0,2.1),(-1.6,.9),(-2.8,.6)],'#9aa0a0',.9)
        for x in(-43.2,-26.3,-8.8,8.8,26.3,43.2): s.box('vua',x,0,.5,2.4,H-4.4,1.2,'#f0d68f',sub=7); s.box('vua',x,0,.8,3.0,2.2,1.8,W_,sub=30)
        for i,x in enumerate((-34.8,-17.6,0,17.6,34.8)): s.pic('phu',x,H-7.0,.12,14.4,2.6)
        s.loft('vua',s.rect(wd,.01),[(0,0),(1.4,.4),(1.4,1.2),(2.2,1.8),(2.2,2.6)],W_,0,H-3.2,-.6,sub=12)
        s.box('vua',0,H-1.0,-.6,wd+2,2.2,2.4,V,sub=12); s.loft('vua',s.rect(wd+2,2.4),[(0,0),(1,.4),(1,1.1)],W_,0,H+1.2,-.6,cap=True,sub=14)
        with s.at(0,H+2.2,-.4): s.silh('vua',[(-9,0),(9,0),(9,1.8),(6.4,2.2),(5.2,4.6),(2.6,5.2),(0,7.4),(-2.6,5.2),(-5.2,4.6),(-6.4,2.2),(-9,1.8)],W_,1.4); s.lathe_x('vua',0,3.0,.8,1.9,.5,'#8b9196'); s.lathe_x('vua',0,3.0,1.05,1.3,.4,V)
        for x in(-43.4,-26.3,26.3,43.4): s.lathe('vua',[(1.1,0),(1.2,.6),(.5,1.0),(1.25,2.2),(.9,3.2),(.3,3.8),(0,4.8)],x,H+2.3,-.6,8,W_)
        # tuong hoi, tuong sau
        for sg in(-1,1):
            with s.at(sg*wd/2,0,-dp/2,90*sg): s.wall('vua',dp-1,H-1,2,[dict(x=x,w=6,h=11,y=1.5,k='vom',f=('at','#ffffff','chop'),t=1.4,trim=(.8,.6,W_)) for x in(-11,3)],V,sub=8,back=False); s.loft('vua',s.rect(dp,.01),[(0,0),(1.2,.4),(1.2,1.4)],W_,0,H-3,.1,sub=14)
        with s.at(0,0,-dp,180): s.wall('vua',wd,H-1,2,[dict(x=x,w=6,h=11,y=1.5,k='vuong',f=('at','#ffffff','chop'),t=1.4) for x in(-30,-10,10,30)],V,sub=10,back=False)
    # mai: hai nep song song nhu nha 5 gian ngoi vay ca
    for zc in(Zf-12.5,Zf-29.5):
        s.roof([(-46.5,-9.4),(46.5,-9.4),(46.5,9.4),(-46.5,9.4)],[(-36,-.05),(36,-.05),(36,.05),(-36,.05)],y0+H-.6,9.2,'#b4593c',m='ngoi',lift=.9,cong=1.12,sub=6,nv=5,z=zc,hip='#d8b7a0',hipr=.7,soffit=None,day=.7,dao=False); s.ridge(72,y0+H+8.9,zc,'#e3cdb6',.9,.5,'')
    # cau thang doi
    s.box('vua',0,0,Zf+7.4,15,y0,8.8,W_,sub=8,topm='lat',topc='#c98f70')
    for sg in(-1,1):
        n=8; L=[]
        for i in range(n):
            a0,a1=[math.radians(8+82*k/n) for k in(i,i+1)]; y1=y0*(1-(i+.35)/n); R0,R1=9.5,18.; cx,cz=7.5,Zf+7.4+4.4+ -0.; c0=lambda a,R:(sg*(7.5+R*0+math.sin(a)*13.),Zf+11.8-13.+math.cos(a)*13.)
            f=lambda a,R:(sg*(7.4+math.sin(a)*R),Zf+3.0+math.cos(a)*R*.95); q=[f(a0,1.2+0),f(a0,13.6),f(a1,13.6),f(a1,1.2)]
            q=[(sg*7.4,Zf+3),f(a0,14.6),f(a1,14.6)] ; s.poly('vua',q,y1,'#dcc9a4',sub=12); p0,p1=q[1],q[2]
            a,b=(p0,p1) if sg>0 else (p1,p0); s.quad('vua',(a[0],0,a[1]),(b[0],0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]),V,8); L.append((p0,y1))
            u=s.uv('contien'); s.quad('atm',(a[0],y1,a[1]),(b[0],y1-(.0),b[1]),(b[0],y1+4.4,b[1]),(a[0],y1+4.4,a[1]),W_,99,uv=u,both=True)
        pt=[(p[0],y+4.9,p[1]) for p,y in L]+[(sg*(7.4+14.6),5.6,Zf+3.2)]; s.tube('vua',pt,.85,V,seg=6)
        s.box('vua',sg*22.2,0,Zf+2.6,2.6,7.2,2.6,V,sub=9); s.lathe('vua',[(1.6,0),(1.6,.5),(.7,.9),(1.5,2.2),(1.0,3.2),(0,4)],sg*22.2,7.2,Zf+2.6,8,W_)
    s.rail([(-7.2,Zf+15.6),(7.2,Zf+15.6)],y0,5.2,W_,cell='contien') if 0 else None
    s.stairs('vua',0,0,y0,Zf+19,Zf+11.8,9,6,'#dcc9a4',cheek=1.6,cc=V,ch=3.4)
    with s.env():
        for x in(-33,-13,13,33): s.box('vua',x,0,55,3.4,13,3.4,'#efe0b8',sub=7); s.loft('vua',s.rect(3.4,3.4),[(0,0),(.8,.4),(.8,1.2),(0,1.8)],W_,x,13,55,cap=True); s.lathe('vua',[(1,0),(1.1,.4),(.5,.9),(1.4,2.2),(1,3.2),(0,4.4)],x,14.8,55,8,'#8b9196')
        for a,b in((-31,-15),(15,31)): s.box('vua',(a+b)/2,0,55,b-a,3,1.6,'#e6d29c',sub=9); s.rail([(a,55),(b,55)],3,8,'#ffffff',cell='songsat',cap=False)
        for x0,x1 in((-52,-35),(35,52)): s.box('vua',(x0+x1)/2,0,55,x1-x0,3,1.6,'#e6d29c',sub=9); s.rail([(x0,55),(x1,55)],3,7,'#ffffff',cell='songsat',cap=False)
        s.cau(-60,18,44,1); s.cau(-66,4,38,2); s.cau(62,-6,42,3); s.tree(64,34,30,13,'#5f913c',seed=4); s.tree(-62,-36,32,14,'#578738',seed=5); s.tree(60,-40,28,12,'#669a40',seed=6)
        for i,(x,z) in enumerate(((-40,44),(-34,38),(40,44),(33,40))): s.bush(x,z,4.6,'#c93a55' if i%2 else '#5f9440',seed=i)
        for i,x in enumerate((-46,-26,26,46)): s.pot(x,24,1.0,0,seed=i,col='#8a4a30')
def thanh_hoa_l3(s):
    """Cong Nam Thanh Nha Ho: khoi da lon 3 vom, vom giua cao hon, da xep vanh khan, tren dinh co lo cot vong lau, tuong thanh hai ben"""
    s.cell('bia',9.4,4.4,bien('THÀNH NHÀ HỒ\nCỔNG NAM','#6d6860','#f1ead9','#c9c0ac'),14)
    D='#8d8b88'; D2='#77757a'
    g=s.ground('co','#6f9a45'); g.paint(('p',[(-26,62),(-20,14),(20,14),(26,62)]),'dat','#c9ab7c',rough=.8); g.paint(('r',-30,8,30,16),'lat','#b9b0a0',13,rough=.3)
    for i in range(9): g.paint(('path',[(-78,20+i*6),(-30,22+i*6)],.5),'mau','#567c36',al=.6); g.paint(('path',[(30,22+i*6),(78,20+i*6)],.5),'mau','#567c36',al=.6)
    Zf=10.; w=88.; h=33.; dp=30.
    r=np.random.default_rng(5)
    def vanh(x,ww,hh,z,n):
        """vom da: cac vien hinh nem xep quanh vom"""
        for i in range(n):
            a0,a1=pi*i/n,pi*(i+1)/n; g_=.018; R0,R1=ww/2,ww/2+3.4+(.7 if i%2 else 0); p=[(x-math.cos(a)*R,hh+math.sin(a)*R) for a,R in((a0+g_,R0),(a1-g_,R0),(a1-g_,R1),(a0+g_,R1))]; t=r.uniform(.7,1.2)
            with s.at(0,0,z): s.silh('datho',p,hx('#98948d')*r.uniform(.86,1.1),t)
    ops=[dict(x=-27,w=13,h=12.5,t=dp,rc='#6d6a68'),dict(x=0,w=15.5,h=14.6,t=dp,rc='#6d6a68'),dict(x=27,w=13,h=12.5,t=dp,rc='#6d6a68')]
    with s.at(0,0,Zf): s.wall('da',w,h,dp,ops,D,sub=6)
    with s.at(0,0,Zf):
        for o in ops: vanh(o['x'],o['w'],o['h'],.25,15 if o['x'] else 17)
    with s.at(0,0,Zf-dp,180):
        for o in ops: vanh(o['x'],o['w'],o['h'],.25,15 if o['x'] else 17)
    # cac khoi da lon nho ra cho mat da co khoi (khong dam vao vom)
    for f,zz in((1,Zf),(-1,Zf-dp)):
        y=0; 
        for row in range(6):
            hh=[7,6,5.6,5.2,4.8,4.4][row]; x=-w/2+(3 if row%2 else 0)
            while x<w/2-3:
                L=min(r.uniform(6,12),w/2-x); cx=x+L/2; ok=all(not(abs(cx-o['x'])<o['w']/2+L/2+(3.9 if y+hh>o['h']-1 else .4) and y<o['h']+o['w']/2+3.6) for o in ops)
                if ok and r.random()<.62: s.box('datho',cx,y+.15,zz+f*.1,L-.5,hh-.4,r.uniform(.8,1.8),hx(D)*r.uniform(.82,1.14),sub=7)
                x+=L
            y+=hh
    for sg in(-1,1):
        y=0
        for row in range(6):
            hh=[7,6,5.6,5.2,4.8,4.4][row]; z=Zf-dp+(2 if row%2 else 0)
            while z<Zf-3:
                L=min(r.uniform(6,11),Zf-z)
                if r.random()<.7: s.box('datho',sg*w/2,y+.15,z+L/2,1.4,hh-.4,L-.5,hx(D)*r.uniform(.84,1.12),sub=7)
                z+=L
            y+=hh
    s.poly('co',[(-w/2,Zf-dp),(w/2,Zf-dp),(w/2,Zf),(-w/2,Zf)],h,'#8c9a62',sub=9)
    # gờ da tren dinh, mat co
    x=-w/2
    while x<w/2-2:
        L=min(r.uniform(7,13),w/2-x)
        for zz in(Zf-1.7,Zf-dp+1.7): s.box('datho',x+L/2,h,zz,L-.4,r.uniform(1.0,2.6),3.2,hx(D)*r.uniform(.88,1.14),sub=9)
        x+=L
    for x_ in(-30,-10,10,30):
        for zz in(Zf-9,Zf-dp+9): s.box('datho',x_,h,zz,3.2,.9,3.2,'#6f6a64',sub=9); s.box('tron',x_,h+.92,zz,1.6,.05,1.6,'#2a2622',sub=9)
    # tuong thanh hai ben dap dat, mat ngoai da
    for sg in(-1,1):
        x0,x1=w/2,HX
        s.box('da',sg*(x0+x1)/2,0,Zf-dp/2-1,x1-x0,17,dp-10,hx(D)*.95,sub=7,topm='co',topc='#6f9a45'); 
        for i in range(5): xx=sg*(x0+3+i*7); s.box('datho',xx,.2,Zf-6.2,6.4,r.uniform(5,8),1.4,hx(D)*r.uniform(.85,1.1),sub=7); s.box('datho',xx+sg*2,8.2,Zf-6.1,6.4,r.uniform(4,7),1.2,hx(D)*r.uniform(.85,1.1),sub=7)
        for i in range(4): s.bush(sg*(x0+5+i*8),Zf-dp/2-2+r.uniform(-4,4),r.uniform(3,4.6),'#5e8a3a',seed=i+5,y=16.5)
    for i,(x_,z) in enumerate(((-38,Zf-6),(-18,Zf-14),(14,Zf-20),(36,Zf-10),(40,Zf-24),(-36,Zf-24))): s.bush(x_,z,2.6+i%3,'#6a9440',seed=i+20,y=h-.5)
    # la leo ria vom
    for i in range(7): s.quad('lanho',(18+i*3.4,h-7-i%3*1.4,Zf+1.4),(25+i*3.4,h-7-i%3,Zf+1.4),(25+i*3.4,h+1,Zf+1.1),(18+i*3.4,h+1,Zf+1.1),hx('#5a8438')*r.uniform(.8,1.1),99,uv=(0,0,1,1),ao=.4)
    with s.env():
        for i,(x_,z) in enumerate(((-52,34),(-34,44),(36,40),(56,32))):   # cay tan tron cat tia truoc cong
            s.tree(x_,z,17,7.5,'#5f9a35',m='lanho',seed=i,k=0,tr=.8,n=18,sq=.9)
        s.tree(-64,-44,34,14,'#4f7d38',seed=11); s.tree(62,-46,32,14,'#588a3a',seed=12); s.tree(-20,-50,26,11,'#5d9140',seed=13); s.tree(24,-52,25,11,'#548339',seed=14)
        s.box('datho',48,0,50,13,1,5,'#8a857c'); s.box('da',48,1,50,11,6.4,1.8,'#a8a196',sub=8); s.pic('bia',48,2,51,9.4,4.4)
        for i,(x_,z) in enumerate(((-60,54),(-55,57),(64,54))): s.rock(x_,z,3.4-i*.5,seed=i)
