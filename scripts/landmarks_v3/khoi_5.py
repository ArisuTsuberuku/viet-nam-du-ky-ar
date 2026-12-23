from kit import *
from khoi_3 import mainho
def lao_cai_l1(s):
    """Nha tho da Sa Pa: thap chuong cao co khe la sach dai, mai nhon, than doc chu thap bang da deo, mai ngoi do, thong va suon nui"""
    D='#d8c49a'; T='#e6d8b6'; M='#b4573a'
    s.cell('khe',4,20,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#c9b88f')]+[d.rectangle((W*x0,0,W*x1,H),fill='#3a332c') for x0,x1 in((.04,.30),(.37,.63),(.70,.96))]+[d.rectangle((W*x0,H*j/26,W*x1,H*(j+.35)/26),fill='#6d6252') for j in range(26) for x0,x1 in((.04,.30),(.37,.63),(.70,.96))],8)
    def kinh(d,W,H):
        d.rectangle((0,0,W,H),fill='#2b2a35'); C=['#3f6ea5','#b8443a','#d9a83a','#4a8a5a','#7a4a8f']
        for i in range(3):
            for j in range(7): d.rectangle((W*(i+.08)/3,H*(j+.08)/7,W*(i+.92)/3,H*(j+.92)/7),fill=C[(i*2+j)%5])
    s.cell('kinh',4,8,kinh,8); s.cell('cua',6,9,cua_ban(2,'#5d3a26','#3f2618','#7d5236',False),9)
    g=s.ground('co','#5f9040'); g.paint(('r',-78,34,78,62),'lat','#c3bcb0',12); g.paint(('r',-46,-40,52,36),'da','#bfb299',16,edge='#9a917f'); g.paint(('r',-14,30,14,40),'lat','#cfc6b6',9)
    # suon nui phia sau
    s.terrain(lambda X,Z:np.maximum(0,(-Z-36)*.95+np.sin(X*.07)*4+np.sin(X*.19+Z*.2)*1.8)*np.clip((-Z-34)/8,0,1),lambda X,Z,Y,sl:np.broadcast_to(hx('#547f38'),X.shape+(3,))*(1+.1*np.sin(X*.4)*np.cos(Z*.5))[...,None],26,8,z0=-HZ,z1=-34,base=0,m='co',skirt='#7d6b4c')
    Z=16.; y0=2.
    s.box('da',-2,0,-6,40,y0,54,'#b3a88f',sub=12); s.box('da',2,0,-14,76,y0,26,'#b3a88f',sub=12)
    # thap chuong
    w=17.; h=62.; d=13.
    with s.at(-4,y0,Z):
        s.wall('da',w,h,2.2,[dict(x=0,w=9.4,h=43,y=11,k='vom',t=2.2,trim=(.8,.5,T))],D,sub=7,back=False); s.pic('khe',0,16,-1.9,8.2,37); s.grid('da',A([[[-4.7,11,-2.1],[-4.7,60,-2.1]],[[4.7,11,-2.1],[4.7,60,-2.1]]]),hx(D)*.82,A([[[0,0],[0,-49]],[[9.4,0],[9.4,-49]]]))
        for sg in(-1,1): s.quad('da',*[(sg*w/2,yy,zz) for yy,zz in(((0,0),(0,-d),(h,-d),(h,0)) if sg>0 else ((0,-d),(0,0),(h,0),(h,-d)))],D,7,uo=(3,0)); s.loft('da',s.rect(3.0,4),[(0,0),(0,44),(-1.0,48),(-1.0,54),(-1.4,56)],T,sg*(w/2+.2),0,.2,sub=9,cap=True)
        s.quad('da',(w/2,0,-d),(-w/2,0,-d),(-w/2,h,-d),(w/2,h,-d),D,8)
        for sg in(-1,1): 
            with s.at(sg*w/2,0,-d/2,90*sg): s.pic('khe',0,38,.1,5,16); s.box('vua',0,37,.2,6.4,.9,1,T)
        # mai nhon hai doc co dau hoi
        g_=[(-w/2-1,h-1.),(0,h+13),(w/2+1,h-1.)]
        for zz,fl in((0.,0),(-d,1)): P=A([[(-w/2,h,zz),(w/2,h,zz),(0,h+11.6,zz)]],float); P=P[:,::-1] if fl else P; s.add('da',P,np.broadcast_to(A([0,0,-1. if fl else 1.]),P.shape),P[...,[0,1]]*A([1,-1]),D)
        for sg in(-1,1): a=[(sg*(w/2+1.4),h-1.6,1.4),(sg*(w/2+1.4),h-1.6,-d-1.4),(0,h+12.4,-d-1.4),(0,h+12.4,1.4)]; a=a if sg>0 else [a[1],a[0],a[3],a[2]]; s.quad('ngoi',*a,M,7); b=[(p[0],p[1]-1.1,p[2]) for p in a][::-1]; s.quad('go',b[1],b[0],b[3],b[2],'#6d4a34',14); s.bar('vua',(sg*(w/2+1.6),h-1.8,1.5),(0,h+12.4,1.5),1.,T,h=1.4,sub=9)
        s.bar('vua',(0,h+12.6,1.6),(0,h+12.6,-d-1.6),1.,T); s.box('vua',0,h+12.6,0,.9,8,.9,'#efe9da',sub=20); s.box('vua',0,h+17,0,4.4,.9,.9,'#efe9da',sub=20); s.lathe_x('vua',0,h+5,.2,1.9,.6,'#6d5f4a',12); s.lathe_x('vua',0,h+5,.5,1.3,.3,'#2f2a26',12)
    # tien sanh co cua vom nhon
    with s.at(-4,y0,Z+8):
        s.wall('da',18,12,8,[dict(x=0,w=8,h=7.4,k='nhon',t=2,trim=(1.1,.8,T),f=('at','#ffffff','cua'))],D,sub=6,back=False); P=A([[(-9,12,0),(9,12,0),(0,20.6,0)]],float); s.add('da',P,np.broadcast_to(A([0,0,1.]),P.shape),P[...,[0,1]]*A([1,-1]),D)
        for sg in(-1,1): a=[(sg*10.6,10.8,1.2),(sg*10.6,10.8,-8),(0,21,-8),(0,21,1.2)]; a=a if sg>0 else [a[1],a[0],a[3],a[2]]; s.quad('ngoi',*a,M,7); s.bar('vua',(sg*10.8,10.7,1.3),(0,21,1.3),.9,T,h=1.2)
        s.box('vua',0,21,1,.6,3.4,.6,'#efe9da'); s.box('vua',0,22.8,1,2,.6,.6,'#efe9da'); s.stairs('da',0,-2,0,5,1.4,14,3,'#c9bd9f')
    # than doc sau thap + canh ngang ben phai (mai ngoi do)
    def nha(x,z,w,L,h,hm,r,cs,back=True):
        with s.at(x,y0,z,r):
            with s.at(0,0,L/2): s.wall('da',w,h,1.6,[dict(x=0,w=w*.24,h=h*.55,y=h*.22,k='nhon',f=('at','#ffffff','kinh'),t=1.2,trim=(.8,.5,T))],D,sub=7,back=False); P=A([[(-w/2,h,0),(w/2,h,0),(0,h+hm,0)]],float); s.add('da',P,np.broadcast_to(A([0,0,1.]),P.shape),P[...,[0,1]]*A([1,-1]),D); s.lathe_x('vua',0,h+hm*.36,.2,w*.09,.6,T,12); s.lathe_x('tron',0,h+hm*.36,.5,w*.06,.3,'#2f2a35',12)
            with s.at(0,0,-L/2,180): s.wall('da',w,h,1.6,[],D,sub=9,back=False); P=A([[(-w/2,h,0),(w/2,h,0),(0,h+hm,0)]],float); s.add('da',P,np.broadcast_to(A([0,0,1.]),P.shape),P[...,[0,1]]*A([1,-1]),D)
            for sg in(-1,1):
                with s.at(sg*w/2,0,0,90*sg): s.wall('da',L,h,1.6,[dict(x=c*L,w=3.6,h=h*.42,y=h*.24,k='nhon',f=('at','#ffffff','kinh'),t=1.1,trim=(.6,.4,T)) for c in cs],D,sub=8,back=False); [s.loft('da',s.rect(2,2.4),[(0,0),(0,h*.62),(-.7,h*.8)],T,c2*L,0,.6,sub=9,cap=True) for c2 in(-.36,0,.36)]
                a=[(sg*(w/2+1.6),h-1.4,L/2+1.2),(sg*(w/2+1.6),h-1.4,-L/2-1.2),(0,h+hm+.6,-L/2-1.2),(0,h+hm+.6,L/2+1.2)]; a=a if sg>0 else [a[1],a[0],a[3],a[2]]; s.quad('ngoi',*a,M,8); s.bar('vua',(sg*(w/2+1.8),h-1.6,L/2+1.3),(0,h+hm+.6,L/2+1.3),.9,T,h=1.3)
            s.bar('vua',(0,h+hm+.7,L/2+1.4),(0,h+hm+.7,-L/2-1.4),1.,'#c98a6a')
    nha(-4,-15,26,38,17,14,0,(-.2,.2)); nha(18,-14,18,34,14,11,90,(-.18,.18)); nha(-24,-14,18,18,14,11,-90,(0,))
    with s.env():
        for i,(x,z,h_) in enumerate(((-60,-20,40),(-48,-34,46),(56,-34,46),(66,-16,38),(-66,8,30),(66,10,30),(40,-48,42),(-30,-52,44),(8,-56,44))): s.pine(x,z,h_*.82,10,('#5b8f56','#6a9d5c')[i%2],seed=i,y=max(0,(-z-38)*.9) if z<-38 else 0,tiers=5)
        for sg in(-1,1): s.pine(sg*22-4,32,15,5.4,'#4c7d48',seed=20+sg,tiers=4); s.lamp(sg*34,44,15,two=True); s.hedge(sg*20-4,40,sg*40-4,40,2.4,2.4); s.bush(sg*52,30,4,'#d9507a',seed=30+sg); s.bush(sg*46,26,3.4,'#e8c23a',seed=33+sg)
        for i in range(6): s.box('da',-70+i*28,0,58,4,1.6,2.6,'#a9a294')
def thai_nguyen_l1(s):
    """Bao tang Van hoa cac dan toc: mat tien da hong co hang tru vuong, hai khoi thap hai ben, bac thang rong, cay canh cat tia, co"""
    s.cell('bien1',40,2.6,bien('BẢO TÀNG VĂN HÓA CÁC DÂN TỘC VIỆT NAM','#cfa596','#7a3a30',None,lh=.7),9); s.cell('bang',30,2.4,bien('ĐOÀN KẾT CÁC DÂN TỘC VIỆT NAM','#c8202a','#ffe06a',None,lh=.72,serif=False),9); s.cell('cua',7,14,cua_ban(4,'#7a2f22','#57201a','#9c4a34',True),8)
    def tho(d,W,H):
        d.rectangle((0,0,W,H),fill='#8a2f35'); C=['#e8c23a','#f3ead2','#3f8a5a','#e07a3a']; n=5
        for j in range(8):
            for i in range(n): x=(i+.5)*W/n; y=(j+.5)*H/8; q=W/n*.42; d.polygon([(x-q,y),(x,y-q*.9),(x+q,y),(x,y+q*.9)],fill=C[(i+j)%4]); q*=.45; d.polygon([(x-q,y),(x,y-q),(x+q,y),(x,y+q)],fill='#5a1f2a')
    s.cell('tho',7,12,tho,9)
    P_='#dcb3a2'; T='#ecd0c2'; D='#c69887'
    g=s.ground('co','#6f9f48'); g.paint(('r',-26,20,26,62),'lat','#c7c0b6',12,edge='#a49c90'); g.paint(('r',-78,50,78,62),'lat','#b9b2a8',9); g.paint(('r',-60,-50,60,14),'lat','#cbb8aa',13)
    Z=2.; y0=12.; s.loft('da',s.rect(122,56),[(1,0),(0,y0-1.2),(.8,y0-.9),(.8,y0)],'#cfae9f',0,0,-24,sub=11,cap=True,capm='lat',capc='#d9c3b6'); s.stairs('lat',0,0,y0,46,5,42,14,'#d8d0c6',cheek=5,cc=T,cm='vua',ch=3.2)
    for sg in(-1,1): s.rail([(sg*31,3),(sg*60,3)],y0,4.6,T,cell='hoachanh',post=T,every=10,pw=2); s.box('vua',sg*23.5,0,47.5,6.4,4.6,4,T,sub=9)
    W_,H,D_=74.,30.,34.
    with s.at(0,y0,-6):
        s.box('vua',0,H-7.6,-2.4,W_,7.6,4.8,P_,sub=10); s.loft('vua',s.rect(W_,4.8),[(0,0),(1.2,.5),(1.2,1.6),(.2,1.8)],T,0,H,-2.4,cap=True); s.pic('bien1',0,H-5.4,.1,56,3.6)
        s.box('vua',0,H-9.2,-2.6,W_-8,1.6,5.4,T,sub=14)
        for x in(-30,-18,-6,6,18,30): s.box('vua',x,0,-2.2,4.0,H-9,4.0,P_,sub=8); s.box('vua',x,0,-2.2,5,1.8,5,D); s.box('vua',x,H-11,-2.2,4.8,1.6,4.8,T); [s.box('vua',x+dx,2.4,-.1,.5,H-14.6,.4,D,sub=20) for dx in(-1,0,1)]
        with s.at(0,0,-9): s.wall('vua',W_,H-9,1.4,[dict(x=x,w=8,h=17,k='vuong',f=('at','#ffffff','cua'),t=1.2,trim=(.7,.5,T)) for x in(-24,-12,0,12,24)],hx(P_)*.95,sub=11,back=False)
        s.pic('bang',0,H-12.6,.35,30,2.4); s.box('vua',0,0,-22,W_,H-3,24,P_,sub=11,topm='lat',topc='#cdbfb4')
        for sg in(-1,1):   # khoi thap hai ben
            x=sg*46; s.box('da',x,0,-12,22,H+3,30,P_,sub=9); s.loft('vua',s.rect(22,30),[(0,0),(1.4,.6),(1.4,2),(0,2.2)],T,x,H+3,-12,cap=True); s.box('vua',x,H+5.2,-12,17,3.6,25,P_,sub=9); s.loft('vua',s.rect(17,25),[(0,0),(1.8,.8),(1.8,2.2),(.4,2.6)],T,x,H+8.8,-12,cap=True)
            s.box('vua',x,5,3.1,10.4,19,.8,T,sub=12); s.pic('tho',x,6,3.55,8.8,17); [s.box('vua',x+dx,0,3.2,1.6,H+3,1,T,sub=10) for dx in(-9.6,9.6)]
            with s.at(sg*57,0,-12,90*sg): s.pic('tho',0,6,.1,8.8,17); s.box('vua',0,24,.3,10.4,1.2,1,T); s.box('vua',0,4.6,.3,10.4,1.2,1,T)
            s.flag(sg*9,H+1.8,-3,19,9,ph=sg)
    for i,c in enumerate(('#e8c23a','#d8404a','#3f8a5a','#3f78b8','#e8c23a','#d8404a','#3f8a5a','#3f78b8')): s.flag(-31.5+i*9,y0+31.8,-8.2,8,4.2,col=c,star=False,ph=i)
    with s.env():
        for sg in(-1,1):
            s.tree(sg*64,28,32,14,'#4f8035',seed=2+sg,k=4,tr=1.6); s.tree(sg*66,-44,36,14,'#578a3a',seed=5+sg,k=3); 
            for j,z in enumerate((42,30,18)): s.tree(sg*36,z,13-j,5.6,'#4c7f36',m='lanho',seed=j+sg*4+10,k=0,tr=.7,n=14,sq=1.); 
            for j in range(3): s.crown(sg*46,3+j*4.6,40,4.6-j*1.1,'#4f8038','lanho',10,seed=j+sg+30,sq=.55,core=.8)
            s.hedge(sg*31,49,sg*76,49,3,3.2); s.pot(sg*16,-1,1.2,y0,seed=sg+3)
def tp_hcm_l2(s):
    """Dinh Doc Lap: khoi nha hinh chu T, rem be tong dot truc truoc hien, san thuong co lau tu giac, bai co bau duc voi dai phun nuoc"""
    def rem(d,W,H):
        d.rectangle((0,0,W,H),fill='#4a4640'); n=9
        for i in range(n):
            x=(i+.5)*W/n; q=W/n*.22; d.rectangle((x-q*.6,0,x+q*.6,H),fill='#efe9da')
            for t in(.0,.25,.5,.75,1.): d.rectangle((x-q*1.25,H*t-H*.035,x+q*1.25,H*t+H*.035),fill='#fbf7ec')
        d.rectangle((0,0,W,H*.03),fill='#fbf7ec'); d.rectangle((0,H*.97,W,H),fill='#fbf7ec')
    s.cell('rem',12,12,rem,10); s.cell('kinh',9,5,cua_kinh('#e9e3d4','#3a464a',5,2,'#566468'),9)
    def loc(d,W,H):
        d.rectangle((0,0,W,H),fill='#cfc6b2'); 
        for i in range(12):
            for j in range(3): d.rectangle((W*(i+.18)/12,H*(j+.15)/3,W*(i+.82)/12,H*(j+.85)/3),fill='#5a544a')
    s.cell('loc',18,4,loc,9)
    V='#eee7d6'; T='#fbf7ec'; g=s.ground('co','#6da044'); g.paint(None,'nhua','#8f9094'); g.paint(('c',0,32,46,.52),'co','#78b04a',edge='#e6e1d4',ew=1.); g.paint(('r',-78,-62,-62,62),'co','#6da044'); g.paint(('r',62,-62,78,62),'co','#6da044'); g.paint(('c',0,32,7.4,1.),'lat','#d9d2c4',8,edge='#e6e1d4'); g.flowers(('ring',0,32,7.6,10),['#e0506a','#f0c23a','#f4f0e6'],.16)
    Z=-20.; W_=116.; D_=26.
    s.box('vua',0,0,Z,W_+4,2.4,D_+6,'#cfc8b8',sub=14); H=[8.4,9.4,9.4,7.]; y=2.4
    for t,h in enumerate(H):
        s.box('vua',0,y,Z,W_-4,h,D_-6,hx(V)*.92,sub=12,top=False)
        for zz,r in((Z+D_/2-3,0),(Z-D_/2+3,180)):
            with s.at(0,y,zz,r):
                n=12; 
                for i in range(n): s.pic('kinh',-W_/2+2+(i+.5)*(W_-4)/n,.9,.1,(W_-4)/n*.9,h*.72)
        y+=h; s.box('vua',0,y-1.,Z,W_,1.6,D_,T,sub=14,bot=True); y+=.6 if t<3 else 0
    # rem dot truc hai tang giua, hai ben la tuong dac
    ya=2.4+H[0]+.6; hh=H[1]+H[2]+.6
    for zz,r in((Z+D_/2-.4,0),(Z-D_/2+.4,180)):
        with s.at(0,ya,zz,r):
            for i in range(-4,5):
                if i: s.pic('rem',i*9.6+(2.4 if i>0 else -2.4),.6,0,9.2,hh-1.6,m='at'); s.box('vua',i*9.6+(2.4 if i>0 else -2.4)-(4.8 if i>0 else -4.8),0,.2,.7,hh-.6,1.4,T,sub=14)
            for sg in(-1,1): s.box('vua',sg*51,0,-.4,12.4,hh-.6,1.6,V,sub=9); [s.box('tron',sg*51,1.6+k*3.6,.5,8.4,1.8,.3,'#4a4640') for k in range(5)]
    # khoi giua: sanh, ban cong ba tang, cot
    with s.at(0,0,Z+D_/2):
        s.box('vua',0,9.6,4.6,34,1.6,10,T,sub=10,bot=True); [s.col('vua',x,2.4,7.6,.8,7.4,T,8) for x in(-14,-5,5,14)]; s.stairs('da',0,0,2.4,15,9.4,26,3,'#d9d2c4')
        for k,yy in enumerate((ya+.2,ya+H[1]+.8)): s.box('vua',0,yy-.8,2,15-k*1.5,1.2,5.4,T,sub=9,bot=True); s.box('vua',0,yy+.4,4.4,15-k*1.5,2.2,.6,V,sub=9)
        [s.box('vua',x,ya,3.4,1.1,hh,1.2,T,sub=12) for x in(-6.4,6.4)]
    # lau thuong + co
    y-=.0; s.box('vua',0,y+.6,Z,52,4.4,15,hx(V)*.9,sub=12); s.pic('loc',0,y+1,Z+7.6,50,3.4); s.box('vua',0,y+5,Z,58,1.3,20,T,sub=12,bot=True); s.box('vua',0,y+6.3,Z,22,4,10,V,sub=9); s.box('vua',0,y+10.3,Z,28,1.2,14,T,sub=12,bot=True); s.flag(0,y+11.5,Z+3,16,10.5)
    for sg in(-1,1): [s.crown(sg*(34+k*5.4),y+2.,Z+9,1.6,'#4f8038','lanho',6,seed=k+sg+3,sq=.9,core=.8) for k in range(5)]
    s.box('vua',0,0,Z-26,40,30,28,hx(V)*.97,sub=11,topm='lat',topc='#d9d2c4'); s.box('vua',0,30,Z-26,43,1.4,30,T,sub=12); [s.pic('kinh',sg*20.1,5+k*8,Z-26,20,5,r=90*sg) for sg in(-1,1) for k in range(3)]
    # dai phun
    s.lathe('vua',[(6.4,0),(6.4,1.5),(5.8,1.5),(5.8,.8)],0,0,32,24,'#e6e1d4'); s.poly('nuoc',s.ngon(5.9,16),1.0,'#7fc4cf') if 0 else s.poly('nuoc',[(x,z+32) for x,z in s.ngon(5.9,16)],1.0,'#7fc4cf',ao=.4); s.lathe('vua',[(1.6,0),(1.0,1.6),(2.4,2.4),(0,2.4)],0,.8,32,12,'#e6e1d4')
    for i in range(10): a=2*pi*i/10; t=np.linspace(0,1,6); r_=3.8*t; s.tube('bong',np.stack([np.cos(a)*r_,2.8+7*t*(1-t)*1.9*(1 if i%2 else .7)-1.6*t,32+np.sin(a)*r_],1),[.3,.26,.24,.2,.16,.1],'#e4f4f6',seg=4,cap=False,ao=0)
    s.tube('bong',[(0,3,32),(0,8,32),(0,11.5,32)],[.5,.35,.1],'#e4f4f6',seg=5,ao=0)
    with s.env():
        for sg in(-1,1):
            for i in range(4): s.flag(sg*(30+i*8),0,8.6-i*0,17,6.6,ph=i+sg)
            for i,(x,z,h) in enumerate(((68,-44,42),(70,-14,46),(68,16,42),(70,44,38),(54,-54,38))): s.tree(sg*x,z,h,11.5,('#4c7a34','#578a3a','#649a40')[i%3],seed=i+sg*5+6,k=3,tr=1.3)
            for i in range(3): s.bush(sg*(22+i*12),-2,2.6,'#5f9440',seed=i+sg+4)
def son_la_l2(s):
    """Nha tu Son La: tuong gach da do nat, tuong bao da, nha linh canh mai ngoi co hien lan can, thap canh, cay dao To Hieu no hoa"""
    s.cell('cua',5,8,cua_ban(2,'#4a3a30','#2f241d','#6b5647',False),8); s.cell('so',3,4,cua_kinh('#8d8577','#2b2723',2,2,'#3a342e'),8); s.cell('bien1',11,2.2,bien('DI TÍCH NHÀ TÙ SƠN LA','#6d5d4d','#f0e4c8',None),13)
    G='#b5613f'; D='#8f8b82'; V='#d3ccbc'; M='#a85a40'
    g=s.ground('dat','#b08d62'); g.paint(('r',-78,40,78,62),'co','#74a04a',rough=.7); g.paint(('r',-78,-62,-64,62),'co','#74a04a',rough=.7); g.paint(('r',64,-62,78,62),'co','#74a04a',rough=.7); g.paint(('path',[(0,62),(0,30),(-6,8),(4,-20)],9),'dat','#cbaa7c',rough=.6); g.paint(('r',-30,-22,-8,-8),'lat','#a89f8f',11,rough=.4); g.paint(('r',12,-6,34,10),'gach','#b98063',11,rough=.4)
    r=s.r
    def nat(x0,z0,x1,z1,h,m='gach',c=G,t=2.4,seg=None,lo=.35,vua=True,seed=0):
        """tuong do nat: tung doan cao thap, mep tren rang cua"""
        q=np.random.default_rng(seed); a,b=A([x0,z0],float),A([x1,z1],float); L=np.linalg.norm(b-a); n=seg or max(3,int(L/2.6)); rr=math.degrees(math.atan2(-(b-a)[1],(b-a)[0])); hs=nd.gaussian_filter1d(q.uniform(lo,1.05,n+4),1.)[2:-2]; hs=(hs-hs.min())/(np.ptp(hs)+1e-6)*(1-lo)+lo
        with s.at((a+b)[0]/2,0,(a+b)[1]/2,rr):
            for i in range(n):
                H=round(h*hs[i]/1.3)*1.3+.4; x=-L/2+(i+.5)*L/n; s.box(m,x,0,0,L/n,H,t,hx(c)*q.uniform(.88,1.08),sub=6)
                if vua and q.random()<.6: s.box('vuacu',x,0,0,L/n*.98,H*q.uniform(.25,.62),t+.5,V,sub=9)
    for i,(x0,z0,x1,z1,h,m) in enumerate(((-44,26,-14,26,8,'gach'),(14,26,46,26,9,'gach'),(-44,26,-44,-6,8,'datho'),(46,26,46,-4,9,'gach'),(-44,8,-24,8,6,'gach'),(-24,26,-24,12,6,'gach'),(22,8,46,8,6.4,'datho'),(30,26,30,14,5.4,'gach'),(-36,-12,-18,-12,4,'datho'))): nat(x0,z0,x1,z1,h,m,G if m=='gach' else D,seed=i)
    for x,z,h in((-44,26,22),(46,-4,17)): # tru tuong con sot
        for k in range(int(h/2)): w=4.6-.10*k+r.uniform(-.3,.3); s.box('gach',x+r.uniform(-.2,.2),k*2,z,w,2.02,3.4+r.uniform(-.3,.3),hx(G)*r.uniform(.9,1.1),sub=12)
    for i in range(20): s.box('gach',r.uniform(-42,44),0,r.uniform(-4,24),r.uniform(1.2,2.8),r.uniform(.7,1.4),r.uniform(1,1.8),hx(G)*r.uniform(.85,1.1),sub=30)
    # cong nha tu
    with s.at(0,0,32): s.wall('datho',30,15,3.4,[dict(x=0,w=8.4,h=7.6,t=3.4,trim=(1.1,.7,'#cfc8b8'))],'#a39e93',sub=6); s.pic('bien1',0,12.2,.15,11,2.2); s.box('vua',0,15,-1.7,31,1.,4.6,'#cfc8b8',sub=12); s.pic('cua',-6.2,0,-2,4.4,10.4,r=64,both=True)
    for sg in(-1,1): s.box('datho',sg*46,0,31,62,9.4,3,'#a39e93',sub=8); s.box('vua',sg*46,9.4,31,62,.8,4,'#cfc8b8',sub=20)
    for x0,z0,L,rr in((-76,-14,92,90),(76,-14,92,90)): s.box('datho',x0,0,z0,3,11,L,'#a39e93',sub=9); s.box('vua',x0,11,z0,4,.8,L,'#cfc8b8',sub=20)
    # nha linh canh hai tang co hien, hai canh
    Z=-38; s.box('da',0,0,Z,120,1.6,24,'#aaa293',sub=12)
    for sg in(-1,1):
        with s.at(sg*37,1.6,Z+9): s.wall('vuacu',46,13,1.4,[dict(x=x,w=4.2,h=6.4,y=3.4,k='vuong',f=('at','#ffffff','so'),t=1.,trim=(.6,.4,'#b9b2a2')) for x in(-16,-5,6,17)],V,sub=9,back=False)
        s.box('vuacu',sg*37,1.6,Z-9,46,13,1.4,V,sub=11); s.box('vuacu',sg*59.6,1.6,Z,1.4,13,18,V,sub=9)
        s.roof(s.rect(50,24),[(-18,-.05),(18,-.05),(18,.05),(-18,.05)],14.4,8.4,M,m='ngoi',lift=.2,cong=1.03,sub=7,nv=4,x=sg*37,z=Z,hip='#b98a70',hipr=.7,dao=False,lipc='#8a4c36'); s.ridge(36,23,Z,'#b98a70',.8,.2,'',x=sg*37)
    with s.at(0,0,Z+4):
        for x in(-11,-3.8,3.8,11): s.box('vua',x,1.6,9,2,11.4,2,V,sub=8)
        s.box('vuacu',0,1.6,-4,26,24,14,V,sub=9); s.pic('cua',0,1.6,3.1,6,9.4); [s.pic('cua',x,1.6,3.1,4.6,9) for x in(-8.4,8.4)]
        s.box('vua',0,13,4.4,27,1.6,12,V,sub=9,bot=True); s.rail([(-13,5),(-13,9.8),(13,9.8),(13,5)],14.6,4.4,V,post=V,every=6.5,pw=1.5,knob=False); [s.pic('cua',x,14.6,3.1,4.6,8.4) for x in(-8,0,8)]
        for x in(-12.6,-4.2,4.2,12.6): s.box('go',x,14.6,9.6,1.1,10,1.1,'#5f4534',sub=9)
        s.roof(s.rect(33,28),[(-7,-.05),(7,-.05),(7,.05),(-7,.05)],24.6,9,M,m='ngoi',lift=.3,cong=1.05,sub=6,nv=4,z=0,hip='#b98a70',hipr=.8,dao=False,lipc='#8a4c36'); s.ridge(14,33.6,0,'#b98a70',.9,.2,'')
    # thap canh goc
    s.box('datho',-64,0,18,11,20,11,'#a39e93',sub=8); s.box('vua',-64,20,18,13,1.2,13,'#cfc8b8',sub=12); [s.box('go',-64+a,21.2,18+b,1,7,1,'#5f4534') for a in(-4.6,4.6) for b in(-4.6,4.6)]; s.roof(s.rect(17,17),s.rect(.4,.4),28,6,M,m='ngoi',lift=.3,cong=1.05,sub=5,nv=3,x=-64,z=18,hip='#b98a70',hipr=.6,dao=False)
    # cay dao To Hieu
    x,z=6,8; s.lathe('datho',[(6.4,0),(6.4,1.6),(5.6,1.6),(5.4,1.)],x,0,z,14,'#b5aea0'); s.tube('go',[(x,.6,z),(x+.4,6,z),(x-.6,10,z),(x-.2,13,z)],[1.5,1.1,.9,.5],'#5a3d30',7,cap=False)
    for i,(dx,dy,dz,R) in enumerate(((0,17,0,6.2),(-6,14,2,5),(6,14.6,-1.6,5.2),(1.6,13.6,5.6,4.6),(-1.6,14.2,-5.4,4.6))): s.tube('go',[(x,8,z),(x+dx*.5,dy*.72,z+dz*.5),(x+dx,dy,z+dz)],[.7,.5,.2],'#5a3d30',5,cap=False); s.crown(x+dx,dy,z+dz,R,('#f29ab6','#f7b3c8','#ee86a8')[i%3],'lanho',11,seed=i,sq=.8,core=.5,cc='#c9617f')
    s.box('da',18,0,14,5,5,1.4,'#c9c2b3',sub=9)
    with s.env():
        for i,(xx,zz,h) in enumerate(((-70,50,28),(70,50,28),(-68,-54,34),(68,-56,34),(-40,-56,36),(38,-57,36))): s.tree(xx,zz,h,12.5,('#578a3a','#649a40')[i%2],seed=i+4,k=3)
        for i in range(9): s.bush(-60+i*15,46+3*math.sin(i*2),3+i%3*.5,('#6a9c42','#d9507a','#7da646')[i%3],seed=i+50)
def quang_tri_l2(s):
    """Nghia trang Truong Son: dai to quoc ghi cong, dai lua do, nha bia mai cong, hang mo trang trong rung thong, bac thang"""
    s.cell('bien1',13,3,bien('TỔ QUỐC GHI CÔNG','#a8202a','#ffe06a',None),14); s.cell('sao',4,4,lambda d,W,H:d.polygon([(W/2+(W*.48 if i%2==0 else W*.19)*math.cos(-pi/2+i*pi/5),H/2+(W*.48 if i%2==0 else W*.19)*math.sin(-pi/2+i*pi/5)) for i in range(10)],fill='#ffd23a'),12)
    T='#eeeae0'; D='#b9b4aa'; g=s.ground('co','#628f40'); g.paint(('r',-12,-20,12,62),'lat','#cdc6ba',12,edge='#9c958a'); g.paint(('r',-40,-46,40,-14),'lat','#cdc6ba',13,edge='#9c958a')
    for z in(-4,10,24,38,52): g.paint(('r',-74,z-3.2,-15,z+3.2),'lat','#c3bdb2',9); g.paint(('r',15,z-3.2,74,z+3.2),'lat','#c3bdb2',9)
    # le dai
    for k,(w,d,y) in enumerate(((66,34,2.4),(52,28,4.8),(38,22,7.2))): s.box('da',0,(k)*2.4,-34,w,2.4,d,(D,'#c5c0b6','#d3cec4')[k],sub=11,topm='lat',topc='#d9d3c8')
    s.stairs('da',0,0,7.2,-8,-23,16,8,'#d9d3c8',cheek=2.4,cc=T,cm='vua')
    # dai: ba canh da trang vuon len om ngoi sao
    s.box('vua',0,7.2,-36,17,3,11,D,sub=9)
    for sg in(-1,1): s.loft('vua',[(sg*1.4,-40.5),(sg*7.6,-38.5),(sg*6.4,-33),(sg*1.4,-32)],[(0,0),(-.6,26),(-1.2,52)],T,0,10.2,0,sub=9,cap=True); s.box('vua',sg*4.6,20,-32.4,1.,26,1,'#d9d3c8',sub=12)
    s.box('vua',0,10.2,-37,3.4,42,3,'#d9d3c8',sub=10); s.pic('bien1',0,12.4,-31.7,13.6,3.4)
    with s.at(0,56,-34.6): P=[(4.6*(1 if i%2==0 else .4)*math.cos(pi/2+i*pi/5),4.6*(1 if i%2==0 else .4)*math.sin(pi/2+i*pi/5)) for i in range(10)]; s.silh('son',P,'#e8b83a',1.6)
    s.lathe('son',[(2.4,0),(2.,.6),(3.6,2),(3.8,3.6),(2.8,5),(3.3,5.7),(2.6,5.7),(0,5)],0,7.2,-25.6,14,'#a8803a')
    for sg in(-1,1): s.lathe('vua',[(2,0),(1.4,1),(1,5),(2.2,6),(2.4,7)],sg*13,7.2,-26,10,T); s.lathe('den',[(1.6,0),(1.8,1.2),(.9,3.2),(0,5)],sg*13,14.0,-26,8,'#ff9a3a',ao=0)
    # dai lua do uon qua nha bia
    t=np.linspace(0,1,17); X=-46+92*t; Y=3+22*np.sin(t*pi)**.8+4*np.sin(t*pi*2.); rib=np.stack([np.stack([X,Y+w_,-44+4*np.sin(t*7)],1) for w_ in(-2.6,2.6)],1); 
    for zz,f in((0,False),(1.0,True)): s.grid('tron',rib-A([0,0,zz]),'#cf2f33',None,smooth=True,flip=f)
    for w_ in(0,1): s.grid('tron',np.stack([rib[:,w_],rib[:,w_]-A([0,0,1.])],1),'#a8242a',None,flip=(w_==0))
    # hai nha bia mai cong hai tang
    for sg in(-1,1):
        x=sg*52; z=-34; s.box('da',x,0,z,20,2.4,20,'#c5c0b6',sub=9); [s.col('vua',x+a,2.4,z+b,.9,10,'#c2483c',8,T) for a in(-6.4,6.4) for b in(-6.4,6.4)]; s.box('da',x,2.4,z,7,7.6,1.6,'#7d8086',sub=8)
        s.roof(s.rect(23,23),s.rect(10,10),12.4,4,'#cf5a4a',m='ngoiong',lift=3,cong=1.35,sub=5,nv=3,x=x,z=z,hip='#f0d9c8',hipr=.65,soffit='#e0a090',sofm='vua'); s.box('vua',x,16,z,9.4,3.6,9.4,'#c2483c',sub=9); mainho(s,x,19.4,z,16,16,6,'#cf5a4a',noc=2,r=.7,lift=2.8,bo='#f0d9c8')
    # hang mo
    def mo(x,z):
        s.box('vua',x,0,z,3.6,1.3,5.6,'#d3cdc0',sub=30); s.box('bong',x,1.3,z+.4,2.7,.35,3.8,'#8d9196',sub=30); s.box('vua',x,1.3,z-2.2,2.3,2.7,.7,'#f4f1e8',sub=30); s.pic('sao',x,2.5,z-1.8,1.1,1.1); s.lathe('tron',[(.32,0),(.36,.8),(0,.8)],x,1.6,z+1.8,5,'#c8323a')
    for z in(-4,10,24,38,52):
        for i in range(7):
            for sg in(-1,1): mo(sg*(19+i*8.2),z)
    with s.env():
        for i,(x,z,h) in enumerate(((-70,-52,44),(-36,-56,48),(36,-56,48),(70,-52,44),(-72,-14,36),(72,-14,36),(-12,-58,46),(14,-58,44))): s.pine(x,z,h,9.5,('#466f3c','#547f45')[i%2],seed=i,tiers=5)
        for sg in(-1,1):
            for i,z in enumerate((3,17,31,45)): s.tree(sg*(15 if i%2 else 76),z,15,5.6,'#649a40',m='lanho',seed=i+sg*3+5,k=0,tr=.6,n=12)
def quang_ngai_l2(s):
    """Dao Ly Son: Cong To Vo bang nham thach den bac cau tren mat nuoc, doi nui lua phu co va vach lop, hai dang, ruong hanh toi"""
    s.cell('cua',2.2,4,cua_ban(1,'#4a5a62','#36434a','#6b7d86',False),9)
    f=lambda X,Z:np.sin(X*.13+Z*.07)*.5+np.sin(X*.27-Z*.23+1)*.35+np.sin(Z*.41+X*.33+2)*.25
    def dao(X,Z): return 1-np.hypot((X-30)/50,(Z+16)/44)+.10*f(X,Z)
    s.sea('#2f8fb0','#9fe0d8',lambda X,Z:np.clip(1.15+dao(X,Z)*2.4,0,1)*.9+np.clip(1-np.hypot(X+38,(Z-24)*1.3)/26,0,1)*.6,'#1f6f8a',nx=22,nz=18)
    def H(X,Z):
        d=np.clip(dao(X,Z),-1,1); b=np.clip(d*7,0,1)*3.2; r=np.hypot(X-44,Z+34); nui=26*np.clip(1.15-r/34,0,1)**.8; mi=9*np.clip(1-r/11,0,1); return np.where(d<=-.02,-1.2,b+nui-mi*1.25+f(X,Z)*1.1*(b>1))
    def mau(X,Z,Y,sl):
        c=hx('#6f9f45')*np.ones(X.shape+(3,)); d=dao(X,Z); cat=np.clip(1-(d-.02)*9,0,1)[...,None]; k=np.clip((sl-.85)*1.6,0,1)[...,None]; c=c*(1-k)+hx('#7a5f4a')*(1+.22*np.sin(Y*2.4))[...,None]*k; return c*(1-cat)+hx('#ecdcb4')*cat
    cao=s.terrain(H,mau,46,36,x0=-30,x1=HX,z0=-HZ,z1=36,base=0,sides='rb',skirt='#8a6a4c')
    # ruong toi: o vuong xanh trang
    for i in range(3):
        for j in range(3): x,z=16+i*10,-6+j*8.4; y=cao(x,z)+.4; s.box('tron',x,y-.8,z,8.6,1.1,7,'#e3d3ac',sub=9,ao=.4); [s.box('tron',x,y+.3,z-2.5+k*1.7,7.8,.7,.7,'#7fb050',sub=30,ao=.3) for k in range(4)]
    # hai dang
    x,z=60,2; y=cao(x,z)-.6; s.lathe('da',[(6,0),(6,2.4),(5,2.4)],x,y,z,16,'#cfcac0',crease=20); s.poly('lat',[(x+a,z+b) for a,b in s.ngon(5.4,16)],y+2.4,'#d9d3c8'); hh=[(3.7,2.4),(3.3,10),(2.9,18),(2.55,26),(2.3,33)]; s.lathe('vua',[(3.7,2.4),(3.35,9.6)],x,y,z,16,'#f7f5ef')
    for k in range(5): a=2.4+k*7.2; r0=3.7-.21*k*1.2; s.lathe('vua',[(r0,a),(r0-.25,a+7.2)],x,y,z,16,'#f7f5ef' if k%2==0 else '#c9382f')
    s.lathe('vua',[(2.4,38.4),(3.8,39.4),(3.8,40.4),(2,40.4)],x,y,z,16,'#f0ede4'); s.lathe('son',[(3.6,42.6),(3.6,43)],x,y,z,16,'#3f464c'); [s.box('son',x+3.6*math.cos(a),y+40.4,z+3.6*math.sin(a),.25,2.6,.25,'#3f464c') for a in np.linspace(0,2*pi,11)[:-1]]
    s.lathe('den',[(1.7,40.4),(1.7,44.6)],x,y,z,12,'#ffe9a8',ao=0); [s.box('son',x+1.8*math.cos(a),y+40.4,z+1.8*math.sin(a),.25,4.3,.25,'#3f464c') for a in np.linspace(0,2*pi,9)[:-1]]; s.lathe('son',[(2.6,44.6),(2.2,45.4),(.6,47.6),(.3,48),(.5,48.7),(0,49.6)],x,y,z,12,'#a8362c'); s.pic('cua',x,y+2.4,z+3.75,2.2,4)
    s.box('vua',48,cao(48,6)-.4,8,8,5,6,'#f0ead9',sub=9); s.roof(s.rect(11,9),[(-2.4,-.05),(2.4,-.05),(2.4,.05),(-2.4,.05)],cao(48,6)+4.6,3.4,'#b9593d',m='ngoi',lift=.1,cong=1.,sub=5,nv=3,x=48,z=8,soffit=None,day=.5,dao=False,hip='#d9b8a0',hipr=.4)
    # cong To Vo: ong da go ghe
    n,m=26,12; t=np.linspace(0,1,n); cx=-40; cz=22; P=np.stack([cx-27+54*t,np.where(t<.5,1,1)*0+25*np.clip(np.sin(np.clip(t,0,1)*pi),0,1)**.62-3,cz+3*np.sin(t*3)],1); T_=nrm(np.gradient(P,axis=0)); q=np.random.default_rng(4); R=6.8+4.6*np.abs(t-.5)**1.2*2.2+(t>.6)*2.0*(t-.6)*4; th=np.linspace(0,2*pi,m+1); K=q.uniform(-1,1,(7,3))*A([.16]*3+[.42]*4)[:,None]; ph=q.uniform(0,6,7); X=np.zeros((n,m+1,3))
    for i in range(n):
        u=nrm(np.cross([0,0,1.],T_[i])); v=np.cross(T_[i],u); 
        for j in range(m+1): p=P[i]+(u*math.cos(th[j])*.86+v*math.sin(th[j])*1.15)*R[i]; d=(np.sin(K@p+ph)@A([1.2]*3+[.7]*4)); X[i,j]=p+(u*math.cos(th[j])+v*math.sin(th[j]))*d*.62
    N=None; C=hx('#57524d')*(1+.25*np.sin(X[...,1:2]*1.3+X[...,0:1]*.3)); top=np.clip(X[...,1:2]-23,0,3)/3; C=C*(1-top*.5)+hx('#7a8a52')*top*.5; s.grid('datho',X,C,np.stack([np.broadcast_to(t[:,None]*70,X.shape[:2]),np.broadcast_to(th*7,X.shape[:2])],2),smooth=True,flip=True)
    for i,(x,z,r) in enumerate(((-68,28,6),(-62,16,5),(-14,30,6),(-10,18,5),(-22,36,3.6),(-58,34,3.4),(-30,40,2.6),(-52,42,2.4),(4,38,3),(-70,4,3))): s.rock(x,z,r,-1.4,'#5f5a55',seed=i,sq=.6)
    with s.env():
        s.boat(-46,50,17,20,.1,'#2f6f9a','cho','#e8d9b0'); s.boat(-60,-30,15,-35,.1,'#b8443a','cho','#d9c9a0'); s.boat(8,54,13,-10,.1,'#3f8a6a',None)
        for i,(x,z,h) in enumerate(((8,-16,20),(4,-30,22),(24,-44,20),(34,22,17),(70,20,18))): s.palm(x,z,h,8.4,seed=i,y=cao(x,z)-.5)
        r=s.r
        for i in range(9): x,z=r.uniform(28,72),r.uniform(-52,-14); s.bush(x,z,r.uniform(2.4,4),'#5f9440',seed=i,y=cao(x,z)-.6)
