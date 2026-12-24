"""Bốn sân bay trên bàn cờ: nhà ga kính mái cong, cột chống chạm đúng mặt dưới mái, đài không lưu, máy bay đỗ thẳng ống lồng.
python san_bay.py [sb_noi_bai ...] --out thu_muc.   1 đơn vị = 1 cm, sân đỗ quay về +Z."""
import sys
from mau import *
from khoi_11 import oto
from o_chuc_nang import nguoi
MAT.update({'thanmb':('@at',None,1,.32,.05,''),'kinhat':('@at',None,1,.16,.1,'')})
ZB,ZF=-44.,-16.          # mat sau, mat truoc nha ga
YS=4.4                   # cao do san ong long, bang cua may bay
def nang(f):
    """o chuc nang tinh tu mat ban: nang ca khoi len bang be day khay"""
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+n]); J['nodes'][J['scenes'][0]['nodes'][0]]['translation']=[0,DE*.01,0]; js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); b=d[20+n:]; open(f,'wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+len(b))+struct.pack('<II',len(js),0x4E4F534A)+js+b)
# ---------- may bay
def ve_than(nen,dai,duoi,chu,mau_chu,bung='#dfe4e8'):
    """vo than may bay trai phang: ngang = mui -> duoi, doc = bung - man phai - lung - man trai - bung"""
    def f(d,W,H,im):
        d.rectangle((0,0,W,H),fill=nen); d.rectangle((0,0,W,H*.13),fill=bung); d.rectangle((0,H*.87,W,H),fill=bung)
        for y in(.15,.85): d.rectangle((0,H*(y-.011),W,H*(y+.011)),fill=dai)
        P=[(.70,.5),(.78,.36),(.86,.2),(.93,0),(1,0),(1,1),(.93,1),(.86,.8),(.78,.64)]; d.polygon([(W*a,H*b) for a,b in P],fill=duoi)
        P2=[(.665,.5),(.745,.36),(.825,.2),(.895,0),(.915,0),(.845,.2),(.765,.36),(.685,.5),(.765,.64),(.845,.8),(.915,1),(.895,1),(.825,.8),(.745,.64)]; d.polygon([(W*a,H*b) for a,b in P2],fill=dai)
        for y in(.268,.732):
            for i in range(38): x=W*(.185+i*.0165); d.rounded_rectangle((x-W*.0036,H*(y-.014),x+W*.0036,H*(y+.014)),radius=W*.002,fill='#27343f')
            for x in(.145,.845): d.rectangle((W*(x-.011),H*(y-.062),W*(x+.011),H*(y+.05)),outline='#7f8a94',width=max(1,int(W*.0016))); d.rectangle((W*(x-.004),H*(y-.012),W*(x+.004),H*(y+.012)),fill='#27343f')
        # kinh buong lai
        d.polygon([(W*.052,H*.40),(W*.060,H*.335),(W*.082,H*.325),(W*.078,H*.41),(W*.074,H*.5),(W*.078,H*.59),(W*.082,H*.675),(W*.060,H*.665),(W*.052,H*.60),(W*.050,H*.5)],fill='#1c2730')
        for y in(.41,.5,.59): d.line((W*.048,H*y,W*.084,H*(y+(y-.5)*.12)),fill=nen,width=max(1,int(W*.0025)))
        fn=font(int(H*.085)); w=int(d.textlength(chu,font=fn))+8; t=Image.new('RGBA',(w,int(H*.11)),(0,0,0,0)); ImageDraw.Draw(t).text((w/2,H*.055),chu,font=fn,fill=mau_chu,anchor='mm')
        im.paste(t,(int(W*.30),int(H*.612)),t); t=t.rotate(180); im.paste(t,(int(W*.30),int(H*.278)),t)
    return f
def canhbay(s,m,secs,nd,col,cols=None):
    """canh: secs = [(x mep truoc, y, z, day cung, do day)], nd = huong do day"""
    nd=A(nd,float); T=A([(0,0),(.06,.55),(.25,1.),(.6,.72),(1,.05),(.6,-.5),(.25,-.7),(.06,-.45),(0,0)]); X=A([[A([x-u*c,y,z])+nd*v*t/2 for u,v in T] for x,y,z,c,t in secs]); a=X[-1]
    C=col if cols is None else np.repeat(A([hx(c) for c in cols])[:,None],len(T),1)
    n=np.cross(X[1,2]-X[0,2],X[0,3]-X[0,2]); fl=(n@nd)<0; s.grid(m,X,C,None,smooth=True,flip=bool(fl)); p=a[:-1]; k=A([[p[0],p[j],p[j+1]] for j in range(1,len(p)-1)]); nn=nrm(np.cross(k[:,1]-k[:,0],k[:,2]-k[:,0])); s.add(m,np.concatenate([k,k[:,::-1]]),np.repeat(np.concatenate([nn,-nn])[:,None],3,1),None,col if cols is None else cols[-1])
def maybay(s,x,z,r,cell,duoi,dai,canh_='#e9edf0',dongco='#e9edf0',L=50.):
    """may bay than hep; (x,z) la vi tri mui sat dat, r huong mui (0 = +X)"""
    with s.at(x,0,z,r):
        Y=5.5; R=2.95; t=A([0,.006,.02,.045,.08,.12,.17,.45,.68,.78,.86,.93,.98,1.]); rr=R*A([.02,.26,.50,.73,.90,.98,1,1,1,.93,.74,.47,.24,.10]); yc=Y+A([-.55,-.52,-.44,-.30,-.14,-.04,0,0,0,.18,.62,1.22,1.66,1.84])
        n=18; v=np.linspace(0,1,n+1); X=np.stack([np.stack([np.full(n+1,-q*L),y-np.cos(v*2*pi)*a,np.sin(v*2*pi)*a],1) for q,a,y in zip(t,rr,yc)]); u0,v0,u1,v1=s.uv(cell); U=np.stack(np.broadcast_arrays((u0+(u1-u0)*t)[:,None],(v0+(v1-v0)*v)[None]),2); s.grid('thanmb',X,'#ffffff',U,smooth=True,flip=True,ao=.55)
        s.blob('son',-L*.47,Y-1.9,0,(L*.15,1.75,3.3),'#d3d9de',1,1,2,0)        # bung canh
        for sg in(-1,1):
            with s.at(0,0,0,0,(1,1,sg)):
                canhbay(s,'son',[(-L*.335,Y-1.45,1.,12.6,1.7),(-L*.425,Y-1.05,8.6,7.6,1.1),(-L*.585,Y+.15,21.6,3.3,.5),(-L*.612,Y+.7,22.7,2.5,.34)],(0,1,0),canh_)
                canhbay(s,'son',[(-L*.612,Y+.55,22.5,2.6,.34),(-L*.645,Y+3.2,23.3,1.3,.2)],(0,.25,1),duoi)
                canhbay(s,'son',[(-L*.875,Y+1.3,.4,5.4,.8),(-L*.945,Y+1.9,8.6,2.4,.34)],(0,1,0),canh_)
                with s.at(-L*.375-4.6,Y-2.75,8.2,0,1,R=rz(-90)):
                    s.lathe('son',[(1.15,0),(1.45,.9),(1.74,3.2),(1.72,5.2),(1.5,5.9),(1.05,5.6)],0,0,0,12,dongco,cols=['#c9d0d6',dongco,dongco,'#c9d0d6','#c9d0d6'],ao=.5); s.lathe('nhua',[(1.06,5.1),(0,5.1)],0,0,0,12,'#262d34'); s.lathe('kim',[(.42,5.05),(0,6.1)],0,0,0,8,'#aeb6bd'); s.lathe('kim',[(0,-1.2),(.75,.2)],0,0,0,8,'#7c858d'); s.lathe('nhua',[(0,.15),(1.15,.05)],0,0,0,10,'#2b3238')
                s.box('son',-L*.375-2.6,Y-1.95,8.2,4.2,.9,.55,canh_)                              # gia treo dong co
                s.tube('kim',[(-L*.50,1.0,3.),(-L*.49,Y-1.6,2.7)],.34,'#aab2b9',6); [s.tube('tron',[(-L*.50,1.02,3.+a),(-L*.50,1.02,3.+a+.62)],1.02,'#23272c',10) for a in(-.85,.25)]
        canhbay(s,'son',[(-L*.765,Y+2.2,0,11.6,.9),(-L*.865,Y+6.0,0,7.4,.72),(-L*.935,Y+12.4,0,4.4,.4)],(0,0,1),duoi)
        for sg in(-1,1):
            with s.at(-L*.955,Y+7.6,sg*.34,0 if sg>0 else 180): s.lathe_x('son',0,0,0,1.75,.3,dai,16)
        s.tube('kim',[(-L*.115,.8,0),(-L*.112,Y-2.2,0)],.3,'#aab2b9',6); [s.tube('tron',[(-L*.115,.82,a),(-L*.115,.82,a+.5)],.82,'#23272c',10) for a in(-.62,.12)]
# ---------- nha ga
def ve_kinh(k1='#2f6f86',k2='#8cc3cf',khung='#eef2f3'):
    def f(d,W,H):
        a,b=hx(k1),hx(k2)
        for y in range(int(H)): t=1-y/H; c=a*(1-t**1.3)+b*t**1.3; d.line((0,y,W,y),fill=tuple(int(v*255) for v in c))
        d.rectangle((0,H*.80,W,H),fill='#d9b77a'); d.rectangle((0,H*.80,W,H*.83),fill='#6d5a3c')          # sanh sang den
        for x in(.18,.40,.62,.83): d.ellipse((W*x-W*.035,H*.865,W*x+W*.035,H*.895),fill='#4a3c30'); d.rectangle((W*x-W*.04,H*.895,W*x+W*.04,H*.99),fill='#4a3c30')
        d.polygon([(W*.08,H*.78),(W*.46,0),(W*.66,0),(W*.28,H*.78)],fill=tuple(int(v*255) for v in np.clip(b*.75+a*.25+.05,0,1)))
        w=max(1,int(W*.035)); [d.rectangle((W*x-w,0,W*x+w,H),fill=khung) for x in(0,.5,1)]; [d.rectangle((0,H*y-w*.8,W,H*y+w*.8),fill=khung) for y in(.0,.27,.54,.80,1.)]
    return f
def ve_chu(t,c='#c8202a',c2='#ffffff'):
    def f(d,W,H):
        sz=int(H*.72)                      # chừa chỗ cho dấu chồng (Ấ, Ẵ), nếu không dấu bị cắt mất
        while d.textlength(t,font=font(sz,True))>W*.96: sz=int(sz*.95)
        d.text((W/2,H*.60),t,font=font(sz,True),fill=c,anchor='mm',stroke_width=max(1,int(H*.045)),stroke_fill=c2)
    return f
def nhaga(s,x0,x1,f,mau_mai,sof,cot,tranh,kieu='chu_y',z0=-52.,z1=-7.,nu=36,nv=10,th=1.1,mep='#f4f6f6',colf=None,ne=0,trong=(),zv=None,cn=16):
    """f(x,z) = mat tren mai; tranh = cac x phai chua loi cho ong long; tra ve ham mat duoi mai"""
    duoi=lambda x,z:float(f(A(x*1.),A(z*1.)))-th
    # than nha: chan tuong dac + kinh toi tan mai
    s.box('vua',(x0+x1)/2,0,(ZB+ZF)/2,x1-x0,YS,ZF-ZB,'#e9e7e0',sub=16,top=False); s.loft('vua',[(x0,ZB),(x1,ZB),(x1,ZF),(x0,ZF)],[(0,0),(.7,.3),(.7,1.),(0,1.2)],'#cfd2d0',0,YS-1.2,0,sub=30)
    u0,v0,u1,v1=s.uv('kinh')
    def kinh(a,b,n,k=3):
        a,b=A(a,float),A(b,float)
        for i in range(n):
            q=np.linspace(i/n,(i+1)/n,k+1); P=a+(b-a)*q[:,None]; lo=np.stack([P[:,0],P[:,0]*0+YS,P[:,1]],1); hi=lo.copy(); hi[:,1]=[duoi(*p)+th*.5 for p in P]; w=np.linspace(u0,u1,k+1); s.grid('kinhat',np.stack([lo,hi],1),'#ffffff',np.stack([np.stack([w,w*0+v1],1),np.stack([w,w*0+v0],1)],1),ao=.5)
            s.bar('son',lo[0]+A([0,0,0]),hi[0],.55,'#f2f5f5')
    kinh((x0,ZF),(x1,ZF),cn); kinh((x1,ZF),(x1,ZB),4); kinh((x1,ZB),(x0,ZB),cn); kinh((x0,ZB),(x0,ZF),4)
    # tang tret phia san do: cua hang hoa; phia duong: cua ra vao
    for i in range(cn):
        x=x0+(i+.5)*(x1-x0)/cn
        if i%2==0: s.box('son',x,0,ZF+.1,4.6,3.,.3,('#8b969d','#5d7f8f')[i//2%2],sub=30)
        if i%3==1: s.box('bong',x,.3,ZB-.1,5.2,2.8,.3,'#4a7684',sub=30)
    s.box('son',(x0+x1)/2,YS-.4,ZB-3.2,(x1-x0)*.86,.5,6.4,'#f2f4f3',sub=30,bot=True); [s.lathe('son',[(.34,0),(.34,YS-.4)],x0+(x1-x0)*(.09+.82*i/8),0,ZB-5.6,6,'#cdd3d5') for i in range(9)]
    # mai: mat tren, mat duoi, bon mep
    U=np.linspace(0,1,nu+1); V=np.linspace(0,1,nv+1); xe0,xe1=x0-5.,x1+5.; Xg,Vg=np.meshgrid(xe0+(xe1-xe0)*U,V,indexing='ij'); zf=(lambda x:z1+0*x) if zv is None else zv; Zg=zf(Xg)*(1-Vg)+z0*Vg; Yg=f(Xg,Zg); P=np.stack([Xg,Yg,Zg],2); C=mau_mai if colf is None else colf(Xg,Zg,Vg); s.grid('son',P,C,None,smooth=True)
    Q=P-A([0,th,0]); s.grid('go',Q[::2,::3] if nv%3==0 else Q[::2,::2],sof,np.stack([Zg,Xg],2)[::2,::3] if nv%3==0 else np.stack([Zg,Xg],2)[::2,::2],smooth=True,flip=True,ao=.7)
    for a,b,fl in((P[:,0],Q[:,0],False),(P[:,-1],Q[:,-1],True),(P[-1],Q[-1],False),(P[0],Q[0],True)): s.grid('son',np.stack([b,a],1),mep,None,flip=fl)
    # giếng trời
    for a in trong:
        w=1.5; vv=np.linspace(.16,.84,9); xs=A([a-w,a,a+w]); XX,VV=np.meshgrid(xs,vv,indexing='ij'); ZZ=zf(XX)*(1-VV)+z0*VV; G=np.stack([XX,f(XX,ZZ)+.16,ZZ],2); s.grid('bong',G,'#4f8c9c',None,smooth=True); [s.tube('son',G[k]+A([0,.05,0]),.24,mep,seg=4,cap=False) for k in(0,2)]
    # cot: chan tren mat dat, dau cam vao mat duoi mai
    zc=-10.6; dinh=lambda x,z:(x,duoi(x,z)+.35,z)
    for x in cot:
        if any(abs(x-t)<3.9 for t in tranh): continue
        s.lathe('datho',[(1.5,0),(1.5,.5),(1.1,.9),(0,.95)],x,0,zc,8,'#b9bcbb')
        if kieu=='chu_y':
            g=duoi(x,zc)*.56; s.tube('son',[(x,.4,zc),(x,g,zc)],[.95,.8],'#f7f8f8',8,cap=False,ao=.35); [s.tube('son',[(x,g-.4,zc),dinh(x+a,zc+b)],[.75,.45],'#f7f8f8',6,cap=False,ao=.35) for a,b in((-3.2,1.8),(3.2,1.8),(-3.2,-3.2),(3.2,-3.2))]
        elif kieu=='chu_v': [s.tube('son',[(x,.4,zc),dinh(x+a,zc+.8)],[.62,.62],'#f7f8f8',7,cap=False,ao=.35) for a in(-3.1,3.1)]
        elif kieu=='nghieng': s.tube('son',[(x,.4,zc),dinh(x,zc+2.4)],[1.0,.6],'#f7f8f8',8,cap=False,ao=.35); s.tube('son',[(x,duoi(x,zc)*.45,zc+.8),dinh(x,-15.)],[.55,.45],'#f7f8f8',6,cap=False,ao=.35)
        else: s.tube('son',[(x,.4,zc),(x,duoi(x,zc)*.6,zc),dinh(x,zc+1.6)],[.85,.8,1.5],'#f7f5ef',9,cap=False,ao=.35)
    return duoi
def onglong(s,px,zn,xg=None,c='#e6eaeb',k='#3d7f94',L=50.):
    """ong long tu mat kinh nha ga toi cua truoc ben trai may bay (mui o z=zn, quay ve -Z)"""
    xg=px-13. if xg is None else xg; R0=A([xg,YS,-11.4]); zd=zn+L*.145; C=A([px-6.1,YS,zd]); h=4.6
    s.box('son',xg,YS-.5,(ZF-11.4)/2,3.8,h,abs(ZF+11.4)+1.,c,sub=30,bot=True); s.box('bong',xg,YS+1.3,(ZF-11.4)/2,3.9,1.5,abs(ZF+11.4)+.6,k,top=False)
    s.lathe('son',[(2.7,-.5),(2.7,h-.3),(1.6,h+.3),(0,h+.4)],xg,YS,-11.4,14,c); s.lathe('son',[(0,0),(2.7,0)],xg,YS-.5,-11.4,14,'#b8bfc3'); s.lathe('son',[(1.5,0),(1.2,.6),(1.1,YS-.4)],xg,0,-11.4,10,'#c4cacd')
    d=C-R0; Ln=math.hypot(d[0],d[2]); r=math.degrees(math.atan2(-d[2],d[0]))
    with s.at(R0[0],YS,R0[2],r):
        a=Ln*.56
        for x0,x1,w,y,hh in((1.5,a,3.9,-.5,4.6),(a-1,Ln,3.3,-.2,4.0)):
            s.box('son',(x0+x1)/2,y,0,x1-x0,hh,w,c,sub=30,bot=True); s.box('bong',(x0+x1)/2,y+1.7,0,x1-x0-1.1,1.45,w+.1,k,top=False)
        s.box('son',a+1.2,.0-YS+1.2,0,1.2,YS-1.4,1.2,'#9aa3a9',sub=30); s.box('son',a+1.2,1.-YS,0,1.6,.9,5.,'#e0a92e',sub=30); [s.tube('tron',[(a+1.2,.95-YS,q-.4),(a+1.2,.95-YS,q+.4)],.95,'#23272c',10) for q in(-2.3,2.3)]
    s.lathe('son',[(2.35,-.4),(2.35,h-.9),(0,h-.4)],C[0],YS,C[2],12,c); s.lathe('son',[(0,0),(2.35,0)],C[0],YS-.4,C[2],12,'#b8bfc3')
    s.box('nhua',C[0]+2.0,YS-.3,zd,2.6,4.1,3.0,'#4b555d',sub=30,bot=True)            # rem chun ap vao cua
def dai(s,x,z,h,than='#f0efe9',nhan='#3a7f94',vien='#ffffff'):
    """dai khong luu: than thon, buong kinh loe, cot ang ten"""
    s.box('vua',x,0,z,11,4.4,11,'#dfe0dc',sub=16); s.lathe('vua',[(3.3,4.4),(2.5,h*.45),(2.4,h*.78),(4.3,h*.9)],x,0,z,14,than); [s.lathe('son',[(2.75,0),(2.75,.8)],x,h*q,z,14,nhan) for q in(.30,.38,.46)]
    s.lathe('son',[(4.3,0),(5.2,.3),(5.2,1.2),(4.6,1.3)],x,h*.9,z,14,vien); y=h*.9+1.2; s.lathe('bong',[(4.4,0),(5.3,4.2)],x,y,z,14,'#3d7f94'); [s.bar('son',(x+4.42*math.sin(a),y,z+4.42*math.cos(a)),(x+5.34*math.sin(a),y+4.2,z+5.34*math.cos(a)),.36,vien) for a in np.linspace(0,2*pi,15)[:-1]]
    s.lathe('son',[(5.3,0),(6.2,.2),(6.2,1.),(3,2.1),(1.5,2.3),(1.5,3.1),(0,3.3)],x,y+4.2,z,14,vien); s.lathe('kim',[(.28,0),(.12,8)],x,y+7.4,z,5,'#c8ced2'); s.lathe('den',[(0,0),(.55,.5),(0,1.1)],x,y+15.2,z,6,'#ff5a4a',ao=0.); s.bar('kim',(x-2.2,y+10,z),(x+2.2,y+10,z),.25,'#c8ced2')
def xehanhli(s,x,z,r=0,n=3):
    with s.at(x,0,z,r):
        s.box('son',0,.9,0,3.6,1.5,2.4,'#e0a92e',sub=30); s.box('son',-.7,2.4,0,1.5,1.7,2.1,'#e0a92e',sub=30); s.box('bong',-.6,3.0,0,1.7,.8,2.2,'#26323a',top=False); [s.tube('tron',[(a,.7,b-.25),(a,.7,b+.25)],.7,'#23272c',8) for a in(-1.1,1.1) for b in(-1.1,1.1)]
        for i in range(n):
            X=-4.8-i*4.9; s.box('kim',X,.8,0,4.1,.4,2.6,'#7d868d',sub=30); [s.tube('tron',[(X+a,.5,b-.2),(X+a,.5,b+.2)],.5,'#23272c',8) for a in(-1.3,1.3) for b in(-1.2,1.2)]; s.bar('kim',(X+2,1,0),(X+3,1,0),.25,'#5a6268')
            for j,(a,b,w,h_) in enumerate(((-1.1,-.5,1.7,1.7),(.8,.4,1.8,1.3),(-.9,.8,1.4,1.1),(.7,-.8,1.5,1.9))): s.box('nhua',X+a,1.2,b,w,h_,1.1,('#8a3b30','#2f5a7f','#4c7a4a','#3b3f46','#b8863a')[(i*3+j)%5],sub=30)
def xebon(s,x,z,r=0):
    with s.at(x,0,z,r):
        s.box('son',4.4,1.2,0,3.2,4.,3.8,'#f0f2f2',sub=30); s.box('bong',5.0,3.1,0,2.2,1.6,3.9,'#26323a',top=False); s.box('kim',-.8,1.1,0,9,.6,3.2,'#6b747b',sub=30); [s.lathe('son',[(0,0),(1.3,.15),(1.75,.6),(1.75,7),(1.3,7.45),(0,7.6)],0,0,0,12,'#d9e0e3') for _ in(0,) for __ in(s.M.append((s.M[-1][0]@rz(-90),s.M[-1][0]@A([-5.2,3.4,0])+s.M[-1][1])),)]; s.M.pop(); s.box('son',-1.4,3.1,0,7.7,.6,3.62,'#c8302a',top=False); [s.tube('tron',[(a,.95,b-.35),(a,.95,b+.35)],.95,'#23272c',9) for a in(-3.8,-1.6,4.2) for b in(-1.5,1.5)]
def sando(s,do,bien_=False,seed=3):
    """nen san do be tong nhua, vach dan vang, vach trang, duong xe phia sau; do = [(x tim may bay)]"""
    g=s.ground('nhua','#7d8285',W=768,side='#8f938f',sidem='da',seed=seed); g.paint(('r',-78,-62,78,-50),'nhua','#5b6063'); g.paint(('r',-78,-50.6,78,-49.4),'bt','#c9ccc9')
    ze=47 if bien_ else 53
    g.lines([((x,-49.5),(x,ze)) for x in range(-65,79,13)]+[((-78,z),(78,z)) for z in range(-5,int(ze),13)],.28,'#5f6467',.55)       # mach be tong
    g.lines([((-78,-56),(-60,-56)),((-52,-56),(-34,-56)),((-26,-56),(-8,-56)),((0,-56),(18,-56)),((26,-56),(44,-56)),((52,-56),(70,-56))],.7,'#eef0ec',.9)
    for x in do: g.lines([((x,-6),(x,ze-3))],.9,'#f0bc35',.95); g.lines([((x-4,-4),(x+4,-4))],.9,'#f0bc35',.95); g.lines([((x-25,-5),(x-25,40)),((x+25,-5),(x+25,40))],.55,'#e8ecec',.8)
    g.lines([((-78,ze-3),(78,ze-3))],1.,'#f0bc35',.95)
    if not bien_: g.paint(('r',-78,ze,78,62),'co','#74a04c'); g.lines([((-78,ze),(78,ze))],.8,'#eef0ec',.9)
    return g
def _chung(s,ten,mau_chu='#c8202a'):
    s.rong=len(ten)*5.2; s.cell('kinh',7.2,14,ve_kinh(),11); s.cell('ten',s.rong,8,ve_chu(ten,mau_chu),9)
def chutren(s,f,x,z=-8.6,h=7.6):
    """chu ten san bay dung tren mep mai, co khung do cham mai"""
    w=s.rong*h/8; ys=[float(f(A(q*1.),A(z*1.))) for q in np.linspace(x-w/2,x+w/2,9)]; y=max(ys)+.5
    s.pic('ten',x,y,z+.12,w,h,m='atm',ao=.1); s.pic('ten',x,y,z-.12,w,h,m='atm',r=180,ao=.1)
    for q in np.linspace(x-w/2+1,x+w/2-1,5): yb=float(f(A(q*1.),A(z*1.))); s.bar('kim',(q,yb-.4,z-.5),(q,y+1.2,z-.5),.4,'#8d979d'); s.bar('kim',(q,y+1.,z-.5),(q,float(f(A(q*1.),A(z-3.)))-.2,z-3.),.3,'#8d979d')
    s.bar('kim',(x-w/2,y+.2,z-.5),(x+w/2,y+.2,z-.5),.45,'#8d979d')
def vatdung(s,xs,bien_=False):
    a=xs; xehanhli(s,a+3,20,90); xebon(s,a-1,38,90); nguoi(s,a+6,6,'#e8a62e','#2f3540',160,h=.42);
    [oto(s,x,z,r,c,k) for x,z,r,c,k in((-46,-53,180,'#c8302a','con'),(-14,-53,180,'#e8b02a','con'),(24,-53,180,'#2f6f9a','xe'),(4,-59,0,'#f0f2f2','con'))]
# ---------- bon san bay
def sb_noi_bai(s):
    """Noi Bai: mai bac mot nhip cong thoai, hai dau vuon nhe, giếng troi, cot chu Y; dai khong luu ben phai"""
    _chung(s,'NỘI BÀI'); s.cell('t1',50,18.5,ve_than('#1f4e79','#e0b04a','#163a5c','VIỆT NAM','#f4e3b0','#c9d2da'),11); s.cell('t2',50,18.5,ve_than('#f7f8f8','#c8202a','#c8202a','HÀ NỘI','#c8202a'),11)
    sando(s,(-22,34)); x0,x1=-64.,52.; xm=(x0+x1)/2
    f=lambda x,z:18.4+7.2*np.sin(pi*(.16+.66*np.clip((z+52)/45,0,1)))+3.4*np.abs((x-xm)/62)**3
    nhaga(s,x0,x1,f,'#d5dbdf','#b98a5c',np.arange(x0+5,x1,10.6),(-35,21),trong=np.linspace(x0+10,x1-10,8)); chutren(s,f,xm)
    dai(s,67,-38,52,nhan='#c2673f'); maybay(s,-22,-2.5,90,'t1','#163a5c','#e0b04a'); maybay(s,34,-2.5,90,'t2','#c8202a','#f4d35a'); onglong(s,-22,-2.5); onglong(s,34,-2.5); vatdung(s,6)
    with s.env(): [s.tree(x,z,h,r,'#5f933f','la',i,k=2) for i,(x,z,h,r) in enumerate(((-72,-44,20,8),(-72,-28,17,7),(70,-20,15,6)))]; s.hedge(-74,58,-30,58,3,2.6); s.hedge(30,58,74,58,3,2.6); s.flag(0,0,57.5,20,10)
def sb_tan_son_nhat(s):
    """Tan Son Nhat (nha ga T3): mai trang gap nep mem nhu ta ao dai bay, cot chu V"""
    _chung(s,'TÂN SƠN NHẤT'); s.cell('t1',50,18.5,ve_than('#f7f8f8','#e0b04a','#1f5f8a','SÀI GÒN','#1f5f8a'),11); s.cell('t2',50,18.5,ve_than('#f7f8f8','#e8a62e','#c8202a','VIỆT NAM','#c8202a'),11)
    sando(s,(-22,34),seed=5); x0,x1=-52.,64.; xm=(x0+x1)/2
    def f(x,z): v=np.clip((z+52)/45,0,1); u=(x-xm)/63; return 17.6+6.4*np.sin(pi*(.18+.60*v))+1.7*np.sin(2*pi*(u*3.5+.30*v))*(.25+.75*v)+3.2*np.exp(-(u/.35)**2)
    zv=lambda x:-6.8+1.6*np.sin(2*pi*((x-xm)/63*3.5+.30)); col=lambda X,Z,V:hx('#f6f3ec')*(1-.10*np.clip(-np.sin(2*pi*((X-xm)/63*3.5+.30*(1-V))),0,1))[...,None]
    nhaga(s,x0,x1,f,'#f6f3ec','#c79a68',np.arange(x0+4.5,x1,8.9),(-35,21),kieu='chu_v',zv=zv,colf=col,nu=56,nv=9); chutren(s,f,xm)
    dai(s,-67,-38,50,nhan='#e0b04a'); maybay(s,-22,-2.5,90,'t1','#1f5f8a','#e0b04a'); maybay(s,34,-2.5,90,'t2','#c8202a','#f4d35a'); onglong(s,-22,-2.5); onglong(s,34,-2.5); vatdung(s,6)
    with s.env(): [s.palm(x,z,h,8,seed=i) for i,(x,z,h) in enumerate(((-72,-20,18),(73,-44,20),(73,-26,17)))]; s.hedge(-74,58,-30,58,3,2.6); s.hedge(30,58,74,58,3,2.6); s.flag(0,0,57.5,20,10)
def sb_da_nang(s):
    """Da Nang: mai xanh ngoc luon hai dot song, cot tru nghieng do mai truoc"""
    _chung(s,'ĐÀ NẴNG','#0f6a80'); s.cell('t1',50,18.5,ve_than('#f7f8f8','#e8a62e','#17808c','ĐÀ NẴNG','#17808c'),11); s.cell('t2',50,18.5,ve_than('#1f4e79','#e0b04a','#163a5c','VIỆT NAM','#f4e3b0','#c9d2da'),11)
    sando(s,(-22,34),seed=7); x0,x1=-52.,64.; xm=(x0+x1)/2
    def f(x,z): v=np.clip((z+52)/45,0,1); u=(x-xm)/63; return 18.0+4.2*v+3.6*np.sin(pi*1.9*u+.9*v+.5)*(.6+.4*v)-1.2*(v-.5)**2
    col=lambda X,Z,V:hx('#8fd0cf')*(1-V)[...,None]+hx('#5fb0b8')*V[...,None]
    nhaga(s,x0,x1,f,'#8fd0cf','#e8e3d6',np.arange(x0+5,x1,9.6),(-35,21),kieu='nghieng',colf=col,nu=44,trong=np.linspace(x0+14,x1-14,5)); chutren(s,f,xm)
    dai(s,-67,-38,48,nhan='#3aa0a8'); maybay(s,-22,-2.5,90,'t1','#17808c','#e8a62e'); maybay(s,34,-2.5,90,'t2','#163a5c','#e0b04a'); onglong(s,-22,-2.5); onglong(s,34,-2.5); vatdung(s,6)
    with s.env(): [s.palm(x,z,h,8,seed=i+4) for i,(x,z,h) in enumerate(((-72,-20,18),(73,-44,20),(73,-26,17)))]; s.hedge(-74,58,-30,58,3,2.6); s.hedge(30,58,74,58,3,2.6); s.flag(0,0,57.5,20,10)
def sb_cam_ranh(s):
    """Cam Ranh: bon vom mai trang ngà nhu to yen noi nhau, cot loe dau; bai cat va bien phia truoc"""
    _chung(s,'CAM RANH','#0f7a6a'); s.cell('t1',50,18.5,ve_than('#f7f8f8','#7ab648','#1f8a5a','NHA TRANG','#1f8a5a'),11); s.cell('t2',50,18.5,ve_than('#f7f8f8','#e0b04a','#1f5f8a','VIỆT NAM','#1f5f8a'),11)
    g=sando(s,(-22,34),True,9); g.paint(('r',-78,47,78,62),'cat','#e6d3a3',soft=.5,rough=.3); x0,x1=-64.,52.; xm=(x0+x1)/2; xa=x0-5; W=x1-x0+10
    X=np.linspace(-77.9,77.9,40); zs=53.2+1.3*np.sin(X*.11)+.7*np.sin(X*.27+1); Zc=np.stack([zs+(61.9-zs)*q for q in(0,.10,.4,1)],1); Xc=np.repeat(X[:,None],4,1)[:,::-1]; Zc=Zc[:,::-1]; C=A([hx(c) for c in('#ffffff','#9fdcd6','#5cbcc4','#3a9fb0')])[::-1]; s.grid('nuoc',np.stack([Xc,Xc*0+.14,Zc],2),np.repeat(C[None],40,0),Zc[...,None]*0+np.stack([Xc,Zc],2),ao=.2)
    def f(x,z): v=np.clip((z+52)/45,0,1); q=(x-xa)/W*4; e=np.abs(np.sin(pi*q)); return 17.4+(6.6+1.4*v)*e**.75+3.*np.sin(pi*(.15+.6*v))-1.
    zv=lambda x:-8.6+3.2*np.abs(np.sin(pi*(x-xa)/W*4))**.8; col=lambda X_,Z,V:hx('#f5efe2')*(1-.16*(1-np.abs(np.sin(pi*(X_-xa)/W*4))**.5))[...,None]
    cot=[xa+W*k/4 for k in(1,2,3)]+[xa+W*(k+.5)/4+d for k in range(4) for d in(-6.5,6.5)]+[x0+1.5,x1-1.5]
    nhaga(s,x0,x1,f,'#f5efe2','#c79a68',cot,(-35,21),kieu='loe',zv=zv,colf=col,nu=40,nv=9,trong=[xa+W*(k+.5)/4 for k in range(4)]); chutren(s,f,xm)
    dai(s,67,-38,46,nhan='#2f9a7a'); maybay(s,-22,-4.,90,'t1','#1f8a5a','#c9e07a'); maybay(s,34,-4.,90,'t2','#1f5f8a','#e0b04a'); onglong(s,-22,-4.); onglong(s,34,-4.); vatdung(s,6)
    with s.env(): [s.palm(x,z,h,8,seed=i+9) for i,(x,z,h) in enumerate(((-72,-42,20),(-72,-24,17),(72,-20,18),(-68,50.5,17),(68,50.5,18)))]; [s.rock(x,z,r,0,'#a39c8c',i) for i,(x,z,r) in enumerate(((-40,55,2.2),(-37,56,1.5),(50,56,2.4)))]; s.boat(10,58,9,12,.1,'#2f6f9a',None)
if __name__=='__main__':
    a=sys.argv[1:]; out='out'
    if '--out' in a: i=a.index('--out'); out=a[i+1]; del a[i:i+2]
    os.makedirs(out,exist_ok=True)
    for n in a or [k for k in list(globals()) if k.startswith('sb_')]: build(n,globals()[n],f'{out}/{n}.glb'); nang(f'{out}/{n}.glb')
