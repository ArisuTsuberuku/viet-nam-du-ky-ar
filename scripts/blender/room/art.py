import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import json,math,sys
sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']
from noise import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import glob
F=lambda s,b=True:ImageFont.truetype([f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if ('Bold' in f)==b and 'Serif' in f and 'Italic' not in f][0],s)
N=1024
def paper(n,c,seed):
    a=np.ones((n,n,3),np.float32)*np.array(hexc(c)); m=fbm((n,n),(4,4),seed,6); a*=(1+.10*m)[...,None]
    yy,xx=np.mgrid[0:n,0:n]/n-.5; v=np.clip((np.maximum(abs(yy),abs(xx))-.36)/.14,0,1); a*=(1-.28*v**2)[...,None]; return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def bando():
    d0=json.load(open(REPO+'/data/vn_provinces_34_simplified.json')); I=paper(N,'#e6d2a4',5); d=ImageDraw.Draw(I)
    P=[p for q in d0['provinces'] for p in q['rawPolys']]
    A=np.concatenate([np.array(p).reshape(-1,2) for p in P]); print(A.min(0),A.max(0),d0['islands'] if len(str(d0['islands']))<1500 else str(d0['islands'])[:900])
    mn,mx=A.min(0),A.max(0); s=880/(mx[1]-mn[1]); f=lambda p:[((x-mn[0])*s+190,(y-mn[1])*s+70) for x,y in np.array(p).reshape(-1,2)]
    for k in range(1,16): d.line([(0,k*64),(N,k*64)],fill='#cdb684',width=1);d.line([(k*64,0),(k*64,N)],fill='#cdb684',width=1)
    for q in d0['provinces']:
        c=tuple(int(int(q['color'][i:i+2],16)*.45+[150,118,70][j]*.55) for j,i in enumerate((1,3,5)))
        for p in q['rawPolys']: d.polygon(f(p),fill=c,outline='#4a2f16')
    return I,d,f,d0
def trong(n=1024):
    I=Image.new('RGB',(n,n),'#4a4a30'); d=ImageDraw.Draw(I); c=n/2
    a=np.zeros((n,n),np.float32); yy,xx=np.mgrid[0:n,0:n]-c; r=np.hypot(xx,yy)/c; t=np.arctan2(yy,xx)
    k=14; star=(r<.09+.17*np.clip(1-np.abs(((t*k/(2*np.pi))%1)*2-1)*1.0,0,1)**.8).astype(np.float32); a+=star
    for q in (.29,.335,.40,.52,.56,.60,.78,.82,.86,.93): a+=np.exp(-((r-q)/.006)**2)
    def band(r0,r1,m,fn):
        u=((t*m/(2*np.pi))%1)*2-1; v=(r-r0)/(r1-r0)*2-1; return np.where((r>r0)&(r<r1),fn(u,v),0)
    a+=band(.345,.392,72,lambda u,v:(np.abs(np.hypot(u,v)-.62)<.22)*1.); a+=band(.565,.597,120,lambda u,v:(np.abs(u)<v*.5+.5)*1.)
    a+=band(.41,.51,18,lambda u,v:((np.abs(v-.5*np.abs(u)+.1)<.22)&(np.abs(u)<.85))|((np.abs(v+u*.5)<.12)&(np.abs(u)<.5)))
    # chim lac cach dieu
    def chim(u,v):
        body=((u/.55)**2+((v+.05)/.22)**2)<1; neck=(np.abs(v-.35*(u-.4)-.05)<.09)&(u>.4)&(u<.8); beak=(np.abs(v-.12)<(1.0-u)*.35)&(u>.75)
        wing=(np.abs(v-.55+.3*np.abs(u))<.24)&(np.abs(u)<.35); tail=(np.abs(v+.05-.35*(u+.5))<.10)&(u<-.45)&(u>-.95); return (body|neck|beak|wing|tail)*1.
    a+=band(.62,.77,16,chim); a+=band(.825,.858,150,lambda u,v:(np.abs(u)<.45)*1.); a+=band(.87,.925,90,lambda u,v:(np.abs(np.hypot(u,v)-.62)<.24)*1.)
    a=nd.gaussian_filter(np.clip(a,0,1),1.1); a[r>.985]=0; return a,r
def tronganh():
    a,r=trong(); h=a; n=normal(h,3.,False); L=np.clip(((n*2-1)*np.array([-.45,.45,.77])).sum(-1),0,1)
    m=fbm(a.shape,(6,6),9,6); base=ramp(np.clip(.5+m*.9+.0*a,0,1),[(0,hexc('#2f4a3c')),(.5,hexc('#5d5a34')),(1,hexc('#8a6a34'))]); c=base*(.35+.9*L)[...,None]+a[...,None]*np.array(hexc('#b98f45'))*.35
    c[r>.985]=np.array(hexc('#7a1d17')); return Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8))
def nui(kind):
    n=N; I=Image.new('RGB',(n,n)); a=np.zeros((n,n,3),np.float32); yy=np.linspace(0,1,n)[:,None]
    st=[(0,'#e8a45a'),(.35,'#f3d09a'),(.55,'#f7e6c4'),(1,'#f7e6c4')] if kind=='vinh' else [(0,'#7fb0bd'),(.4,'#cfe0d2'),(1,'#f3ecc8')]
    a[:]=ramp(np.broadcast_to(yy,(n,n)),[(s,hexc(c)) for s,c in st]); x=np.arange(n)
    R=np.random.default_rng(4 if kind=='vinh' else 8)
    yy0,xx0=np.mgrid[0:n,0:n]; sun=np.hypot(xx0-690,yy0-250)<78; a[sun]=hexc('#c8432a') if kind=='vinh' else hexc('#fff2c4')
    if kind=='vinh':
        for L in range(4):
            col=np.array(hexc(['#a9b9a6','#7d9b8f','#4f7a73','#254b4a'][L])); top=np.full(n,560+L*40.)
            for k in range(5+L):
                c=R.uniform(0,n); w=R.uniform(40,95)*(1+.25*L); H=R.uniform(120,270)*(1+.12*L); d=np.abs(x-c)/w; top=np.minimum(top,560+L*40-H*np.clip(1-d**2.6,0,1)**.55)
            top+=6*fbm((1,n),(1,30),50+L,3)[0]; m=(yy0>top)&(yy0<600+L*42); a[m]=col
            m2=(yy0>=600+L*42); a[m2]=np.array(hexc('#6fa39b'))*(1-.10*L)
        for y in range(620,n,11): a[y:y+2,:]*=1+.10*np.sign(np.sin(x*.02+y*.7))[None,:,None]
        I=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I)
        for (bx,by,s) in ((300,800,1.5),(720,735,.9)):
            d.polygon([(bx-95*s,by),(bx+95*s,by),(bx+72*s,by+30*s),(bx-72*s,by+30*s)],fill='#3a2014')
            for k in (-1,0,1): d.polygon([(bx+k*52*s-24*s,by-6),(bx+k*52*s+30*s,by-6),(bx+k*52*s+20*s,by-(120-26*abs(k))*s),(bx+k*52*s-4*s,by-(132-26*abs(k))*s)],fill='#b5482a')
    else:
        for L in range(13):
            y0=380+L*L*3.1+L*14; w=np.sin(x*.0065+L*.55)*46+np.sin(x*.017+L*1.3)*18+(x-512)*.10*np.sin(L*.9)
            col=np.array(hexc(['#8fb36a','#e0b94a','#6f9a4c','#d3a63c','#527f3d'][L%5])); m=yy0>(y0+w); a[m]=col; e=(yy0>(y0+w))&(yy0<(y0+w+6)); a[e]=np.array(hexc('#f3e7b2'))
        for L in range(2):
            top=360-L*0-np.abs(np.sin(x*.006+L*1.7))*150*(1-.3*L); m=(yy0>top)&(yy0<400+0*top)&(yy0<(380+np.sin(x*.0065)*46+np.sin(x*.017)*18)); a[m]=np.array(hexc(['#86a79c','#5b8474'][L]))
        I=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    return I
def vien(I,c,w=34):
    d=ImageDraw.Draw(I); d.rectangle([0,0,N-1,N-1],outline=c,width=w); return I
if __name__=='__main__':
    I,d,f,d0=bando(); isl=d0['islands']
    for k in ('hoangSaRaw','truongSaRaw'):
        v=isl[k]; P=[np.array(f(p)) for p in v]; print(k,len(P),[tuple(q.mean(0).round()) for q in P][:4])
        for q in P:
            c=q.mean(0); d.ellipse([c[0]-4,c[1]-4,c[0]+4,c[1]+4],fill='#b5482a',outline='#4a2f16')
        c=np.concatenate(P); d.multiline_text((min(c[:,0].mean(),860),(c[:,1].max()+8) if k=='hoangSaRaw' else c[:,1].min()-62),{'hoangSaRaw':'Q\u0110. Ho\u00e0ng Sa\n(Vi\u1ec7t Nam)','truongSaRaw':'Q\u0110. Tr\u01b0\u1eddng Sa\n(Vi\u1ec7t Nam)'}[k],font=F(22),fill='#4a2f16',anchor='ma',align='center')
    d.text((560,56),'VI\u1ec6T NAM',font=F(74),fill='#7a1d17'); d.text((640,470),'BI\u1ec2N \u0110\u00d4NG',font=F(34,False),fill='#3f6f73')
    A=[vien(I,'#8a6a34',10),vien(tronganh(),'#7a1d17',8),nui('vinh'),nui('ruong')]
    S=Image.new('RGB',(2048,2048)); [S.paste(a,((k%2)*1024,(k//2)*1024)) for k,a in enumerate(A)]; S.save('tranh.png'); S.resize((1000,1000)).save('t.jpg')
    # canh ngoai cua so: vuon xanh mo + troi
    n=1024; y=np.linspace(0,1,n)[:,None]; a=ramp(np.broadcast_to(y,(n,n)),[(0,hexc('#bfe0f2')),(.42,hexc('#f2f6ea')),(1,hexc('#dfe8c8'))]).astype(np.float32)
    for L,(yb,c) in enumerate([(.46,'#a9c59a'),(.56,'#7fa868'),(.68,'#5b8a48'),(.86,'#8fb35f')]):
        top=yb-.12*np.abs(fbm((1,n),(1,9),70+L,4)[0])*2.4; m=1/(1+np.exp(-(y-top[None,:])*(90-14*L))); t=.75+.5*(fbm((n,n),(26,26),80+L,4)+.5); a=a*(1-m[...,None])+m[...,None]*np.array(hexc(c))*t[...,None]
    a=nd.gaussian_filter(a,(5,5,0)); save(a,'ngoai.png')
