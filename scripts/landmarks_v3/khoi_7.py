from mau import *
def an_giang_l2(s):
    """Mieu Ba Chua Xu Nui Sam: dien vuong mai ngoi ong xanh ba tang, tuong da va vang, cong nho, nui Sam phia sau"""
    M='#3f9a7a'; s.cell('cua',6,9,cua_ban(4,'#8a4a28','#6a3218','#b0703f'),8); s.cell('song',20,3,song,6); s.cell('bien1',30,3.4,bien('MIẾU BÀ CHÚA XỨ NÚI SAM','#b5241c','#ffe28a','#e0b04a',lh=.62),9); s.cell('doi',2,12,cau_doi('#b5241c','#ffe28a',7,3,'#e0b04a'),7)
    s.cell('tron1',5,5,lambda d,W,H:[d.ellipse((0,0,W-1,H-1),fill='#d9a53a'),d.ellipse((W*.1,H*.1,W*.9,H*.9),fill='#6a2a1c')]+[d.line((W*(.2+.2*i),H*.12,W*(.2+.2*i),H*.88),fill='#d9a53a',width=int(W*.05)) for i in range(4)]+[d.line((W*.12,H*(.2+.2*i),W*.88,H*(.2+.2*i)),fill='#d9a53a',width=int(W*.05)) for i in range(4)],10)
    g=s.ground('co','#6d9a45'); g.paint(('r',-78,-30,78,62),'gach','#c48f72',12); g.paint(('r',-13,30,13,62),'lat','#d3c6b2',11)
    f=lambda X,Z:np.sin(X*.08+1)*.5+np.sin(X*.19+Z*.2)*.3
    s.terrain(lambda X,Z:34*np.clip((-Z-26)/36,0,1)**.8*np.clip(1.15-np.abs(X-14)/80,0,1)*(1+.18*f(X,Z)),lambda X,Z,Y,sl:hx('#548038')*(1+.2*f(X,Z))[...,None]*np.clip(1.25-sl,.55,1)[...,None]+hx('#8a8577')*np.clip(sl-.9,0,.6)[...,None],22,8,z0=-HZ,z1=-26,base=0,m='co')
    s.loft('da',s.rect(88,60),[(.8,0),(.8,.8),(0,1.2),(0,5),(.6,5.4),(.6,6)],'#b9ae9f',0,0,4,sub=9,cap=True,capm='lat',capc='#cfc0aa'); s.stairs('da',0,0,6,45,34,20,7,'#d6cbb9',cheek=2.4,cc='#e6d9bb',cm='vua'); [s.rail([(sg*13.4,33.4),(sg*43.4,33.4)],6,4,'#e6d2a0',cell='hoachanh',post='#e6d2a0',every=15,pw=1.5,knob=False) for sg in(-1,1)]
    with s.at(0,6,2):
        s.box('datho',0,0,-1,66,4.6,42,'#a89c88',sub=9); s.box('vua',0,4.6,-1,64.6,9.4,40.6,'#e8c878',sub=10,top=False)
        for zz,r,W in((19.4,0,64),(-21.4,180,64),(32.4,90,40),(-32.4,-90,40)):
            with s.at(zz if r%180 else 0,0,zz if r%180==0 else -1,r):
                n=7 if W>50 else 4
                for i in range(n): x=-W/2+(i+.5)*W/n; (s.pic('cua',x,0 if r==0 and i in(2,3,4) else 3.6,.1,W/n*.78,13.4 if r==0 and i in(2,3,4) else 9) if (i%3 or r==0) else s.pic('tron1',x,6,.1,6.4,6.4))
                for i in range(n+1): s.box('vua',-W/2+i*W/n,0,.2,1.5,14,1.2,'#c23a2a',sub=12)
        s.box('vua',0,13.2,-1,68,1.6,44,'#d8b45a',sub=14); kk=dict(m='ngoiong',hip='#7fc0a4',hipr=.8,soffit='#b5563a',lipc='#2f7a60')
        s.roof(s.rect(80,56),s.rect(44,28),14.6,7.6,M,lift=3.4,cong=1.35,sub=7,nv=3,z=-1,**kk); s.box('vua',0,21.4,-1,43,5,27,'#e8c878',sub=12,top=False); [s.pic('song',a,22.4,b,w_,3.4,r=r) for a,b,w_,r in((0,12.7,40,0),(0,-14.7,40,180),(21.7,-1,24,90),(-21.7,-1,24,-90))]
        s.roof(s.rect(56,40),s.rect(28,16),26.2,6,M,lift=3.,cong=1.35,sub=7,nv=3,z=-1,**kk); s.box('vua',0,31.4,-1,27,4.6,15,'#e8c878',sub=12,top=False); [s.pic('song',a,32.2,b,w_,3.2,r=r) for a,b,w_,r in((0,6.7,25,0),(0,-8.7,25,180),(13.7,-1,13,90),(-13.7,-1,13,-90))]
        s.roof(s.rect(39,27),s.rect(.6,.6),35.8,11,M,lift=2.8,cong=1.45,sub=6,nv=4,z=-1,**kk); s.lathe('kim',[(1.8,0),(2.1,1),(1,2),(1.8,3.4),(.5,4.6),(0,7)],0,46.4,-1,9,'#e0b03a')
        s.pic('bien1',0,14.9,22.6,31,3.6); s.box('go',0,14.5,22.2,33,4.4,.6,'#8a2018')
        for x in(-14,14): s.box('vua',x,0,28,2.4,14,2.4,'#c23a2a',sub=9); s.pic('doi',x,1.4,29.3,2.,11.5)
        mainho(s,0,13.4,27,36,12,5,M,noc=22,r=.8,lift=2.6,mid='nguyet',m='ngoiong',bo='#7fc0a4',sub=7,nv=3)
    s.lathe('kim',[(1.6,0),(1.2,1),(1.6,2),(3.2,3.4),(3.4,5),(2.6,5),(0,4.6)],0,0,52,10,'#a8803a')
    with s.env():
        [s.pot(sg*x,z,1.1,0,seed=int(x)) for sg in(-1,1) for x,z in((19,50),(33,48))]; [s.palm(sg*66,z,24,9,seed=int(z)+sg) for sg in(-1,1) for z in(44,8)]; canh(s,[(-64,-30,1.),(64,-34,1.1),(-70,-12,.8)],27,12)
        for i,c in enumerate(('#e8c23a','#d8404a','#3f8a5a','#3f78b8')): s.flag(-52+i*4.5,0,56,14,4.6,col=c,star=False,ph=i); s.flag(38+i*4.5,0,56,14,4.6,col=c,star=False,ph=i)
def bac_ninh_l1(s):
    """Chua Vinh Nghiem: cac nep nha dai mai ngoi nau thap, gac chuong hai tang tam mai, san gach, thong gia, cay canh"""
    M='#8d4f38'; s.cell('cua',5,8,cua_ban(4,'#5f3a26','#452818','#7d5236'),8); s.cell('song',20,3,song,6); g=s.ground('co','#5f8a3f'); g.paint(('r',-58,-46,58,40),'gach','#b9866a',12,rough=.15); g.paint(('r',-7,36,7,62),'gach','#c79678',10); g.paint(('r',-78,-62,78,-48),'co','#527a37')
    with s.at(0,0,-30): den(s,92,20,10.5,12,M,n=8,noc=66,r=.8,lift=2.4,sub=8.5,nv=3,cs=6)
    with s.at(-44,0,2,90): den(s,38,15,9,9,M,n=4,noc=28,r=.7,lift=1.8,mid=0,ov=3,sub=8,nv=3,cs=6)
    with s.at(44,0,2,-90): den(s,38,15,9,9,M,n=4,noc=28,r=.7,lift=1.8,mid=0,ov=3,sub=8,nv=3,cs=6)
    # gac chuong
    s.loft('da',s.rect(27,27),[(.6,0),(.6,.8),(0,1.2),(0,3)],'#aaa294',0,0,6,sub=9,cap=True,capm='gach',capc='#b9866a'); s.stairs('da',0,0,3,23.6,19.4,9,4,'#c5bbab',cheek=1.2,cc='#b5ab9b')
    with s.at(0,3,6):
        [s.col('go',a*8,0,b*8,1.,14,'#6a3d28',8,'#b0a798') for a in(-1,-.33,.33,1) for b in(-1,1)]; [s.col('go',a*8,0,0,1.,14,'#6a3d28',8,'#b0a798') for a in(-1,1)]; s.box('go',0,11.6,0,19,1.4,19,'#6a3d28',sub=12,bot=True)
        s.roof(s.rect(29,29),s.rect(15,15),13,6,M,lift=3.4,cong=1.35,sub=6,nv=4,hip='#d8cdb8',hipr=.75); [s.col('go',a*6.6,18,b*6.6,.8,8,'#6a3d28',7) for a in(-1,1) for b in(-1,1)]; s.box('go',0,18.4,0,14,1,14,'#7a4a30',sub=12); s.rail([(-7,7),(7,7),(7,-7),(-7,-7)],19.4,2.6,'#7a4a30',closed=True,cell='contien',knob=False,pm='go')
        s.lathe('kim',[(2.6,0),(2.5,.6),(2.,3),(1.7,4.4),(0,5)],0,20.6,0,12,'#8a7a3a'); mainho(s,0,25.6,0,24,24,9,M,noc=6,r=.8,lift=3.2,m='ngoi',mid='nguyet',bo='#d8cdb8',sub=6,nv=4)
    with s.env():
        [s.pine(x,z,h,8.6,('#4a7a45','#5b8a4c')[i%2],seed=i,tiers=5) for i,(x,z,h) in enumerate(((-24,34,34),(26,32,36),(-66,-52,40),(66,-52,38),(20,-52,34)))]; canh(s,[(-66,38),(66,40,.9),(-70,-14,.8),(70,-16,.9)],26,12)
        [s.pot(sg*x,z,1.05,0,seed=int(x+z)) for sg in(-1,1) for x,z in((13,36),(26,20),(30,-12))]; [s.crown(sg*52,3.4,34,5,'#4f7d35','lanho',12,seed=sg+3,sq=.75,core=.8) for sg in(-1,1)]
        tuongbao(s,-76,58,-12,58,5,'#c5bba6',n=6); tuongbao(s,12,58,76,58,5,'#c5bba6',n=6)
def bac_ninh_l2(s):
    """Thap Hoa Phong chua Dau: thap gach nung ba tang vuong, bon cua vom, nep tien duong dai phia truoc, san gach"""
    G='#a07458'; M='#a0563c'; s.cell('cua',5,8,cua_ban(4,'#5f3a26','#452818','#7d5236'),8); s.cell('song',20,3,song,6); s.cell('bien1',7,2.4,bien('HÒA PHONG THÁP','#c9bda6','#5a3a2a','#8a7a64'),14)
    g=s.ground('co','#6b9546'); g.paint(('r',-66,-50,66,62),'gach','#c08a6c',12); g.paint(('r',-6,14,6,62),'lat','#cdbfa8',10)
    # thap: ba tang thu dan
    with s.at(0,0,-22):
        s.loft('da',s.rect(36,36),[(.8,0),(.8,1),(0,1.4),(0,4)],'#a9a193',sub=9,cap=True,capm='gach',capc='#b9866a'); s.stairs('da',0,0,4,23,18,9,5,'#c5bbab',cheek=1.4,cc='#b5ab9b'); y=4.; w=26.
        for t,h in enumerate((24.,15.,11.5)):
            for a in range(4):
                with s.at(w/2*math.sin(a*pi/2),y,w/2*math.cos(a*pi/2),a*90):
                    s.wall('gach',w,h,2,[dict(x=0,w=w*.24,h=h*(.40 if t==0 else .36),y=0 if t==0 else h*.16,k='vom',t=2,f=('tron','#1d1714'),trim=(1.1,.5,hx(G)*1.12),rc='#7a5a48')],hx(G)*(1+.05*t),sub=6,back=False,dau=False); [s.box('gach',sg*(w/2-1.1),0,.1,2.4,h,.7,hx(G)*1.1,sub=7,top=False) for sg in(-1,1)]
                    if a==0 and t==1: s.pic('bien1',0,h*.74,.15,9,2.4)
            s.loft('gach',s.rect(w,w),[(0,0),(.9,.6),(.9,1.3),(2.,2.),(2.,3),(3,3.7),(3,4.4)],hx(G)*1.08,0,y+h-.4,0,sub=7,cap=True); s.roof(s.rect(w+6.4,w+6.4),s.rect(w*.8,w*.8),y+h+3.9,2.6,'#8d6a52',m='gach',lift=.5,cong=1.1,sub=8,nv=2,soffit=None,day=.5,hip=hx(G)*1.1,hipr=.5,dao=False); y+=h+6; w*=.80
        s.roof(s.rect(w*1.06,w*1.06),s.rect(.6,.6),y-.2,5.4,'#8d6a52',m='gach',lift=.3,cong=.8,sub=6,nv=4,soffit=None,day=.5); s.lathe('da',[(2,0),(1.4,1),(2,2.4),(1.4,3.8),(.4,4.8),(0,6.4)],0,y+4.6,0,9,'#a59a8a')
    with s.at(0,0,16): den(s,104,17,9,9.6,M,n=11,noc=88,lift=1.2,r=.75,mid=0,ov=3.4)
    with s.env():
        [s.box('da',sg*18,0,40,3,1,6,'#a9a193') or s.rock(sg*18,40,2.4,1,'#9d968a',seed=sg+3) for sg in(-1,1)]; canh(s,[(-58,44,.9),(58,46,.9),(-68,-40,1.2),(68,-38,1.2),(-48,-54),(48,-54)],28,12); [s.pot(sg*x,34,1.1,0,seed=int(x)) for sg in(-1,1) for x in(28,42)]; tuongbao(s,-74,-58,-74,58,5,'#c5bba6',n=6); tuongbao(s,74,58,74,-58,5,'#c5bba6',n=6)
def bac_ninh_l3(s):
    """Den Do va Thuy dinh Quan ho: ho ban nguyet co thuy dinh hai tang mai noi cau da, den chinh chong diem phia sau"""
    M='#b0563a'; s.cell('cua',5,8,cua_ban(4,'#7a3a24','#5a2818','#a5603a'),8); s.cell('song',20,3,song,6); s.cell('bien1',12,2.6,bien('ĐỀN ĐÔ','#7c1a16','#f0cf7a'),12)
    g=s.ground('co','#6b9846'); g.paint(('r',-78,-62,78,-2),'gach','#c79a7e',13); g.paint(('r',-46,-56,46,-2),'lat','#cfc3b0',13)
    with s.at(0,0,-34): den(s,66,26,12,11,M,n=7,ye=4.,hien=5,dbl=(.72,4.),noc=36,r=1.,lift=3.6,ov=5); s.stairs('da',0,0,4,20.4,15,20,5,'#d3c8b6',cheek=1.6,cc='#c5baa8'); s.pic('bien1',0,17.6,18.9 if 0 else 14.2,13,3)
    # ho nuoc
    s.box('vua',0,0,1.2,140,2.6,2,'#cfc4b2',sub=14); s.box('vua',0,0,58,140,2.6,2,'#cfc4b2',sub=14); [s.box('vua',sg*70,0,29.6,2,2.6,58,'#cfc4b2',sub=14) for sg in(-1,1)]; [s.rail(q,2.6,3.6,'#d8cebc',cell='contien',post='#d8cebc',every=17,pw=1.5,knob=False) for q in([(-69,1.2),(-6,1.2)],[(6,1.2),(69,1.2)],[(-69,58),(69,58)],[(-70,58),(-70,1.6)],[(70,1.6),(70,58)])]
    X=np.linspace(-69,69,12); s.grid('nuoc',np.stack([np.stack([X,X*0+.9,X*0+z],1) for z in(57,40,22,2.2)],1),'#3f8a78',ao=.7)
    with s.at(0,0,34):
        s.loft('da',s.rect(27,27),[(.6,0),(.6,2),(0,2.4),(0,5)],'#b0a899',sub=9,cap=True,capm='lat',capc='#cfc3b0'); s.rail([(-13,13),(13,13),(13,-13),(3.4,-13)],5,3.2,'#d8cebc',cell='hoachanh',post='#d8cebc',knob=False,pw=1.4); s.rail([(-3.4,-13),(-13,-13),(-13,13)],5,3.2,'#d8cebc',cell='hoachanh',post='#d8cebc',knob=False,pw=1.4)
        [s.col('go',a*8.4,5,b*8.4,.85,10,'#8a3a26',8,'#b9b0a2') for a in(-1,-.36,.36,1) for b in(-1,1)]; [s.col('go',a*8.4,5,b*3,.85,10,'#8a3a26',8,'#b9b0a2') for a in(-1,1) for b in(-1,1)]; s.box('go',0,13.6,0,19,1.4,19,'#7a3020',sub=12,bot=True)
        s.roof(s.rect(29,29),s.rect(14,14),15,5.4,M,lift=3.4,cong=1.35,sub=6,nv=4,hip='#e0d6c4',hipr=.75); s.box('go',0,19.6,0,13,4.4,13,'#7a3020',sub=12,top=False); [s.pic('song',6.6*math.sin(a),20.4,6.6*math.cos(a),12,3,r=math.degrees(a)) for a in(0,pi/2,pi,-pi/2)]; mainho(s,0,23.6,0,22,22,8,M,noc=5,r=.8,lift=3.,mid='nguyet',m='ngoi',sub=6,nv=4)
    s.box('da',0,3.2,10.6,6.4,1.6,21,'#b9b0a2',sub=10,bot=True); [s.box('da',a,0,z,1.4,3.4,1.4,'#a59c8c') for a in(-2.4,2.4) for z in(5,12,19)]; [s.rail([(sg*3,.6),(sg*3,20.6)] if sg<0 else [(3,20.6),(3,.6)],4.8,3,'#d8cebc',cell='contien',post='#d8cebc',knob=False,pw=1.2) for sg in(-1,1)]
    with s.env():
        r=s.r
        for i in range(16): x=r.uniform(20,62)*(1 if i%2 else -1); z=r.uniform(8,52); s.poly('la',[(x+a,z+b) for a,b in s.ngon(r.uniform(1.6,2.6),8)],1.0,'#5f9a48',ao=.2); s.crown(x+1,2.2,z+.6,1.1,'#f29ab6','lanho',5,seed=i,sq=1.,core=.6) if i%3==0 else 0
        canh(s,[(-62,-20),(62,-20),(-64,-50,1.1),(64,-50,1.1)],26,12); [s.pot(sg*x,-10,1.1,0,seed=int(x)) for sg in(-1,1) for x in(16,30,44)]; s.boat(-40,34,17,20,.9,'#8a4a2c','mui')
def da_nang_l1(s):
    """Cu Lao Cham: chua Hai Tang tua nui, bai cat, cau tau go, thuyen thung, dua, nui xanh"""
    M='#b86a48'; s.cell('cua',5,8,cua_ban(4,'#6a4a30','#4d3320','#8d6844'),8); s.cell('song',20,3,song,6); s.cell('bien1',12,2.2,bien('HẢI TẠNG TỰ','#8a2a1c','#ffe28a'),12)
    f=lambda X,Z:np.sin(X*.09+Z*.05)*.5+np.sin(X*.2-Z*.17+1)*.32+np.sin(Z*.33+X*.13+2)*.2
    bo=lambda X:14+5*np.sin(X*.045+.6)+2*np.sin(X*.13)
    s.sea('#2f97bb','#a5e8dc',lambda X,Z:np.clip(1-(Z-bo(X))/22,0,1),'#1f6f92',nx=22,nz=18)
    def H(X,Z):
        u=bo(X)-Z; nen=np.clip(u/9,0,1)*4.2; nui=np.clip((u-34)/34,0,1)**1.1*34*(1+.25*f(X,Z))*(1-.45*np.exp(-((X)/34)**2)); return np.where(u<-.5,-1.4,nen+nui)
    def mau(X,Z,Y,sl): u=bo(X)-Z; c=np.clip((13-u)/4,0,1)[...,None]; k=np.clip((sl-1.1)*1.2,0,1)[...,None]*.7; return (hx('#5a8f3f')*(1+.16*f(X,Z))[...,None]*(1-k)+hx('#8d8472')*k)*(1-c)+hx('#f0dfb8')*c
    cao=s.terrain(H,mau,30,24,z1=26,base=0,m='co',sides='lrb',skirt='#8a6a4c')
    with s.at(-6,3.6,-22): s.box('gach',0,0,15,60,.7,14,'#c79678',sub=11); den(s,46,20,10,10,M,tw='#e8c063',n=5,noc=32,lift=2.4,r=.9,tm='vua'); s.pic('bien1',0,10.6,14.4,12,2.4); [s.box('vua',sg*30,0,20,2.6,10,2.6,'#e8c063',sub=9) or s.lathe('vua',[(1,0),(1.6,1),(1.2,2.4),(0,4)],sg*30,10,20,8,'#e0d6c4') for sg in(-1,1)]; tuongbao(s,-28,20,-8,20,3.6,'#e8c98a',n=2); tuongbao(s,8,20,28,20,3.6,'#e8c98a',n=2); s.lathe('kim',[(1.5,0),(1.2,1),(2.6,2.6),(2.8,4),(0,3.6)],0,.7,17,9,'#a8803a')
    # cau tau go
    s.box('go',44,3.2,30,8,.8,56,'#a87c50',sub=9,bot=True); s.box('go',44,3.2,56,20,.8,8,'#a87c50',sub=9,bot=True); [s.box('go',44+a,-2,z,1,7.4,1,'#6f5034',sub=12) for a in(-3.8,3.8) for z in(16,26,36,46,58)]; [s.box('go',44+a,-2,58,1,7.4,1,'#6f5034') for a in(-9,9)]
    with s.env():
        for i,(x,z) in enumerate(((-20,36),(-34,40),(-10,46),(20,38))): s.lathe('go',[(2.8,.6),(3.4,1.6),(3.5,2.2),(3.1,2.2),(2.4,1.2),(0,1)],x,-.4,z,14,('#a8763f','#8d5f32')[i%2])
        s.boat(8,54,22,14,.1,'#2f6fb0','cho','#e8d9b0'); s.boat(62,44,18,-70,.1,'#c8452f','cho','#e8d9b0'); s.boat(-54,52,18,-12,.1,'#3f8a6a',None)
        for i,(x,z) in enumerate(((-46,8),(-62,4),(30,6),(58,2),(66,-8),(-36,12))): s.palm(x,z,21+i%3*3,9,seed=i,y=cao(x,z)-.4)
        canh(s,[(-46,-20,.8),(38,-18,.9),(54,-24)],22,10); [s.crown(x,cao(x,z)+1,z,5+i%3,('#4a7a34','#5c8f3a')[i%2],'lanho',10,seed=i,sq=.75,core=.8) for i,(x,z) in enumerate(((-60,-40),(-44,-50),(-20,-52),(8,-54),(34,-50),(56,-46),(70,-34),(-72,-24)))]
def da_nang_l3(s):
    """Chua Cau Hoi An: cau go mai ngoi cong tren vom da bac qua lach nuoc, hai dau tuong do hong, nha pho vang, den long"""
    M='#8d5540'; R_='#b5584a'; Y_='#e6ad3f'; s.cell('cua',6,9,cua_ban(4,'#4a3a2c','#33271d','#6b5642'),8); s.cell('phoc',10,16,lambda d,W,H:[d.rectangle((0,0,W,H),fill='#e6ad3f')]+[d.rectangle((W*x0,H*y0,W*x1,H*y1),fill=c) for x0,y0,x1,y1,c in((.08,.08,.44,.42,'#5a4030'),(.56,.08,.92,.42,'#5a4030'),(.10,.10,.42,.40,'#4f6f5a'),(.58,.10,.90,.40,'#4f6f5a'),(.05,.50,.95,.54,'#8a5a3a'),(.10,.60,.90,1,'#5a3f2c'),(.14,.63,.38,1,'#3a2a1e'),(.40,.63,.60,1,'#2a1f18'),(.62,.63,.86,1,'#3a2a1e'))],8)
    s.sea('#4f8f7a','#7fae92',lambda X,Z:np.clip((np.abs(X)-22)/10,0,1)*.6,'#3f6f60',nx=8,nz=12,x0=-34,x1=34)
    for sg in(-1,1):
        s.box('datho',sg*56,-DE,0,44,DE+5,124,'#9a9080',sub=10,topm='lat',topc='#c9bda8'); s.box('da',sg*34.6,5,0,1.6,1,124,'#b9b0a2',sub=14)
        for k,z in enumerate((-44,34)): # nha pho
            with s.at(sg*62,5,z,-90*sg if 1 else 0): s.box('vua',0,0,-4,34,17,22,Y_,sub=11,top=False); [s.pic('phoc',x,0,7.1,10.4,16.4) for x in(-11,0,11)]; mainho(s,0,16.6,-4,40,28,8.4,'#8d5540',noc=28,mid=0,r=.7,lift=.4,m='ngoi',bo='#c9b8a0',sub=8,nv=3); s.roof([(-18,7),(18,7),(18,12),(-18,12)][::-1],[(-18,7),(18,7),(18,7.1),(-18,7.1)][::-1],7.4,2.2,'#8d5540',m='ngoi',lift=0,cong=1,sub=9,nv=1,soffit=None,day=.5) if 0 else s.quad('ngoi',(-18,7.4,12),(18,7.4,12),(18,9.6,7),(-18,9.6,7),'#8d5540',9)
    # mo cau vom da: 5 nhip nho
    for zz,r in((8.6,0),(-8.6,180)):
        with s.at(0,-1,zz,r): s.wall('datho',68,9.4,2,[dict(x=x,w=8.6,h=2.6,k='vom',t=2) for x in(-22,-11,0,11,22)],'#a8967e',sub=9,back=False)
    [s.box('datho',x,-1,0,2.4,6.4,16.4,'#8f7f6a',sub=11) for x in(-16.5,-5.5,5.5,16.5)]; s.box('go',0,8,0,76,.9,17.4,'#8a5f3f',sub=9,bot=True)
    with s.at(0,8.9,0):
        for zz in(8,-8): [s.col('go',x,0,zz,.7,11.4,'#5f3a28',7,'#a59c8c') for x in np.linspace(-23,23,8)]; s.box('go',0,10.4,zz,48,1.2,1,'#5f3a28',sub=14); s.rail([(-23,zz),(23,zz)],0,3.4,'#6d4630',cell='contien',knob=False,pm='go',post='#6d4630')
        s.box('go',0,0,-3,48,10.8,.8,'#6a4632',sub=9)
        for sg in(-1,1): # hai dau tuong do hong co cua vom
            with s.at(sg*30,0,0): s.box('vua',0,0,8.4,13,12,1.6,R_,sub=9); s.box('vua',0,0,-8.4,13,12,1.6,R_,sub=9); s.lathe_x('vua',0,6.4,9.3,2.,.5,'#e8dcc6',14); s.lathe_x('tron',0,6.4,9.6,1.5,.3,'#3a2a24',14)
            with s.at(sg*36.6,0,0,90*sg): s.wall('vua',18.4,12,1.6,[dict(x=0,w=8,h=5.6,k='vom',trim=(.8,.5,'#e8dcc6'),t=1.6)],R_,sub=9)
        # mai: than giua cao cong, hai dau thap hon
        for x,w,y,h in((-29.6,19,11.6,6.6),(29.6,19,11.6,6.6)): mainho(s,x,y,0,w,24,h,M,noc=9,r=.8,lift=2.,mid=0,m='ngoiong',bo='#d9d2c4',sub=6,nv=4)
        mainho(s,0,12.2,0,50,25,10.4,M,noc=33,r=1.,lift=2.6,mid='nguyet',m='ngoiong',bo='#d9d2c4',sub=6.5,nv=5)
        for i in range(7): x=-19.8+i*6.6; s.tube('go',[(x,10.4,8.2),(x,9.2,8.2)],.12,'#3a2a24',seg=3,cap=False); s.lathe('den',[(.5,0),(1.2,.7),(1.3,1.5),(.6,2.4)],x,6.9,8.2,8,('#ff7a4a','#ffc04a','#ff5a6a')[i%3],ao=0)
    with s.env():
        for sg in(-1,1): [s.lathe('den',[(.6,0),(1.6,.9),(1.7,2),(.7,3.1)],sg*40,13+i%2,z,8,('#ff7a4a','#ffc04a','#8ac0ff')[i%3],ao=0) for i,z in enumerate((-30,-20,18,28,40,50))]; canh(s,[(sg*42,14,.62),(sg*44,-20,.6)],25,12); [s.crown(sg*52,24-i,z,4,'#d9507a','lanho',9,seed=int(z)+i,sq=.6) for i,z in enumerate((-36,42))]
        s.boat(-10,40,18,72,.1); s.boat(12,-42,16,96,.1,'#3f6f5a','mui'); s.boat(14,34,13,84,.1,'#8a4a2c',None)
def dong_nai_l1(s):
    """Van Mieu Tran Bien: ho nuoc xanh truoc, cong tam quan va nha bia, bai duong mai ngoi xanh chong diem, tuong vang nhat"""
    M='#2f8a5f'; T='#f0e6cf'; s.cell('cua',5,8,cua_ban(4,'#8a3a24','#662818','#b0603a'),8); s.cell('song',20,3,song,6); s.cell('bien1',18,2.8,bien('VĂN MIẾU TRẤN BIÊN','#b5241c','#ffe28a'),11)
    g=s.ground('co','#6fa045'); g.paint(('r',-60,-54,60,18),'gach','#cf9a80',12); g.paint(('r',-9,-10,9,18),'lat','#dccfbb',10)
    s.box('da',0,0,20,150,2.4,2.4,'#cdc2ae',sub=14); X=np.linspace(-74,74,10); s.grid('nuoc',np.stack([np.stack([X,X*0+.5,X*0+z],1) for z in(61,48,34,21)],1),'#4fb09a',ao=.7); [s.box('da',a,0,b,w,1.6,d,'#cdc2ae',sub=14) for a,b,w,d in((0,61,152,1.6),(-75,41,1.6,40),(75,41,1.6,40))]; s.rail([(-73,20),(-11,20)],2.4,3.4,T,cell='contien',post=T,every=16,knob=False); s.rail([(11,20),(73,20)],2.4,3.4,T,cell='contien',post=T,every=16,knob=False)
    kk=dict(m='ngoiong',bo='#e8dcc0',tm='vua',tw=T,cot='#a8402c')
    with s.at(0,0,-36): den(s,74,24,12,11,M,n=7,ye=5.,hien=5,dbl=(.74,4.4),noc=40,r=1.,lift=3.2,ov=5,sub=8.5,nv=3,cs=6,**kk); s.stairs('da',0,0,5,20,13.6,18,6,'#dccfbb',cheek=1.8,cc=T,cm='vua')
    for sg in(-1,1):
        with s.at(sg*52,0,-16,-90*sg): den(s,26,13,8,7,M,n=3,ye=2.4,hien=3,noc=17,r=.7,lift=1.8,mid=0,ov=3,sub=8,nv=3,cs=6,**kk)
    # cong tam quan
    with s.at(0,0,8):
        s.box('da',0,0,0,46,1.4,10,'#cdc2ae',sub=12)
        with s.at(0,1.4,2): s.wall('vua',42,13,4,[dict(x=-14,w=6,h=6,t=4,trim=(.6,.4,'#d8a24a')),dict(x=0,w=9,h=7,t=4,trim=(.8,.5,'#d8a24a')),dict(x=14,w=6,h=6,t=4,trim=(.6,.4,'#d8a24a'))],T,sub=9); s.pic('bien1',0,12.6,.2,17,2.6) if 0 else 0
        [mainho(s,sg*14.5,13.4,0,17,11,4,M,noc=8,r=.6,lift=1.8,mid=0,m='ngoiong',bo='#e8dcc0',sub=7,nv=3,nu0=2) for sg in(-1,1)]; s.box('vua',0,14,0,17,5.4,5,T,sub=10); s.pic('bien1',0,15,2.6,16,3); s.roof(s.rect(22,12),s.rect(13,5),19,3,M,m='ngoiong',lift=2,cong=1.3,sub=6,nv=2,hip='#e8dcc0',hipr=.5); s.box('vua',0,21.4,0,12,2.6,4.4,T,sub=10); mainho(s,0,23.6,0,18,11,5,M,noc=9,r=.7,lift=2.,mid='nguyet',m='ngoiong',bo='#e8dcc0',sub=7,nv=3,nu0=2)
    with s.env():
        canh(s,[(-68,-46,1.1),(68,-46,1.1),(-32,-6,.7),(32,-6,.7),(-68,10,.8),(68,10,.8)],27,12); [s.pot(sg*x,14,1.,0,seed=int(x)) for sg in(-1,1) for x in(27,)]; [s.palm(sg*24,-14,16,6.5,seed=3+sg) for sg in(-1,1)]
        r=s.r
        for i in range(12): x=r.uniform(-68,68); z=r.uniform(28,56); s.poly('la',[(x+a,z+b) for a,b in s.ngon(2,8)],.62,'#5f9a48',ao=.2)
