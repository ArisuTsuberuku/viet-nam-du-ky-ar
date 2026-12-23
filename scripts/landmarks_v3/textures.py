"""Sinh ảnh vật liệu lặp được cho các khối địa danh (ngói, gạch, đá, vữa, gỗ, lá...). Chạy: python textures.py
Ảnh để gần trắng vì màu thật nhân từ màu đỉnh (COLOR_0) trong kit.py, nhờ vậy một ảnh dùng chung cho nhiều màu."""
import os,math
from noise import *
from PIL import Image,ImageDraw,ImageFilter
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')+'/'
N=256; K=4; M=N*K
def dn(a): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((N,N),Image.LANCZOS)).astype(np.float32)/255
def out(name,col,h=None,s=1.,q=80,qn=78):
    save(col,O+name+'.webp',q)
    if h is not None: save(normal(h,s),O+name+'_n.webp',qn)
def tint(g,warm=.0): return np.stack([g*(1+warm),g,g*(1-warm)],-1)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def ngoi_vay():
    # ngoi mui hai / vay ca: 8 cot x 8 hang so le
    nc,nr=8,8; r=np.random.default_rng(1); H=np.zeros((N,N),np.float32); C=np.zeros((N,N),np.float32); w=N/nc; h=N/nr
    for row in range(-2,nr+2):         # hang duoi de len hang tren: ve tu tren xuong, v tang len phia noc
        y0=N-row*h                     # mep duoi cua hang
        for c in range(-1,nc+1):
            x0=c*w+(w/2 if row%2 else 0); cx=x0+w/2; u=(xx-cx)/(w/2); mep=y0-h*.02-(np.abs(u)**2.2)*h*.42
            a=(np.abs(u)<.96)&(yy<mep)&(yy>mep-h*1.7)
            if not a.any(): continue
            t=np.clip((mep-yy)/h,0,1.7); k=(c%nc)*31+(row%nr)*7; g=.80+.17*((k*2654435761%97)/97)
            hh=1.2-t*.62+.25*(1-u*u); H[a]=hh[a]; C[a]=(g*(.80+.22*np.clip(1-t*.55,0,1))-.16*np.exp(-t*9)*0)[a]
            e=a&(t<.09); C[e]*=.80
    f=fbm((N,N),(6,6),3,5); C=C*(1+.12*f)+.02; ny=nd.sobel(H,0,mode='wrap'); C=C*(1-.35*np.clip(nd.gaussian_filter(np.maximum(0,nd.maximum_filter(H,5,mode='wrap')-H)-.15,1,mode='wrap'),0,1))
    out('ngoi',tint(C,.02),H*3,1.6)
def ngoi_ong():
    # ngoi am duong: 8 song doc, moi song 5 vien
    nc,nr=8,5; w=N/nc; h=N/nr; u=(xx%w)/w*2-1; song=np.sqrt(np.clip(1-(u/.52)**2,0,1)); ml=np.abs(u)>.52
    v=(yy%h)/h; k=(np.floor(xx/w)*13+np.floor(yy/h)*29); g=.84+.14*((k*2654435761%89)/89)
    H=np.where(ml,.18*((np.abs(u)-.52)/.48*-1+1)*.4,song)+(v)*.16; C=np.where(ml,.50+.10*np.cos((np.abs(u)-1)*3),.70+.30*song)*g
    C*=np.where(v>.93,.74,1); C*=1+.12*fbm((N,N),(6,6),9,5); out('ngoiong',tint(C,.02),H*7,1.3)
def gach():
    nc,nr=6,16; w=N/nc; h=N/nr; r=np.random.default_rng(5); row=np.floor(yy/h); x=(xx+(row%2)*w/2)%N; c=np.floor(x/w); u=x%w; v=yy%h
    e=np.minimum(np.minimum(u,w-u),np.minimum(v,h-v)); m=sm(.6,1.9,e); T=r.uniform(.72,1.04,(nr,nc)); W=r.uniform(-.05,.07,(nr,nc)); g=T[row.astype(int),c.astype(int)]; wr=W[row.astype(int),c.astype(int)]
    f=fbm((N,N),(7,7),6,6); C=g*(1+.16*f); a=np.stack([C*(1+wr),C*(1-.4*wr),C*(1-wr)],-1); vua=np.array([.72,.74,.76])*1.0; a=a*m[...,None]+(1-m[...,None])*vua*(1+.1*f)[...,None]
    out('gach',a,m*2.2+f*1.2,1.2)
def da_khoi():
    # da tang xep hang, vien to nho khac nhau
    r=np.random.default_rng(8); I=np.zeros((N,N),np.float32); E=np.full((N,N),99.,np.float32); ys=[0,44,82,132,170,214,256]
    for j in range(6):
        y0,y1=ys[j],ys[j+1]; n=r.integers(3,5); cut=np.sort(r.choice(np.arange(1,12),n,replace=False))*N/12; 
        for k in range(n):
            a,b=cut[k],cut[(k+1)%n]+(N if k==n-1 else 0); xw=(xx-a)%N; ins=(xw<b-a)&(yy>=y0)&(yy<y1); I[ins]=r.uniform(.74,1.0); e=np.minimum(np.minimum(xw,b-a-xw),np.minimum(yy-y0,y1-yy)); E[ins]=e[ins]
    m=sm(.5,3.5,E); f=fbm((N,N),(6,6),10,6); C=I*(1+.2*f)*(.45+.55*m); out('da',tint(C,.015),m*3+f*3.2,1.1)
def da_tho():
    f=fbm((N,N),(4,4),12,7,.6); g=fbm((N,N),(3,9),13,5); C=.80+.24*f+.12*g; out('datho',tint(np.clip(C,.3,1.05),.01),f*7,1.0)
def vua():
    h=fbm((N,N),(4,4),21,6); k=fbm((N,N),(40,40),22,3); C=.94+.05*h+.03*k; out('vua',tint(C,.004),h*1.2+k*.8,.7,q=76,qn=60)
def vua_cu():
    # voi cu: vet nuoc chay doc, mang bam tung mang
    s=fbm((N,N),(3,26),24,4); s2=fbm((N,N),(2,60),25,3); b=fbm((N,N),(4,4),26,6); p=fbm((N,N),(14,14),27,4)
    v=np.clip(sm(-.10,.65,b+s*.55)*.8+sm(.1,.5,p*.7+b)*.35,0,1); C=.97-.36*v+.05*s2+.05*p; a=np.stack([C*1.0,C*.99,C*.965],-1); out('vuacu',a,b*2+p*1.4,.9)
def go():
    nc=6; w=N/nc; c=np.floor(xx/w); u=xx%w; r=np.random.default_rng(3); g=r.uniform(.80,1.0,nc)[c.astype(int)]; e=sm(.3,1.8,np.minimum(u,w-u)); s=fbm((N,N),(2,40),30,5); C=g*(1+.24*s)*(.5+.5*e); out('go',tint(C,.02),e*1.6+s*1.4,1.)
def la(name='la',n=150,seed=3,L=(.10,.17),W=.40,thon=1.):
    # chum la co kenh trong suot; sang o ria ngoai va phia tren
    r=np.random.default_rng(seed); im=Image.new('RGBA',(M//2,M//2),(0,0,0,0)); S=M//2; sh=Image.new('L',(S,S),0)
    P=[]
    for i in range(n):
        a=r.uniform(0,2*np.pi); q=r.uniform(0,1)**.62*.40; P.append((q,a))
    P.sort(key=lambda t:-t[0])
    for q,a in P:
        x=.5+q*math.cos(a); y=.5+q*math.sin(a)*.96; dr=a+r.normal(0,.75); l=r.uniform(*L); w=l*W*r.uniform(.8,1.15); g=.62+.34*r.random(); g*=.80+.42*(q/.40)*.5+.16*(.5-y)
        hu=r.normal(0,.028); c0=np.clip(np.array([g*(1+hu),g,g*(.93-hu)]),0,1)
        for half,sg in((1,1.06),(-1,.88)):
            p=[]
            for t in np.linspace(0,1,9): p.append((t*l,half*w*math.sin(math.pi*t**.75)**thon))
            p=[(x+u*math.cos(dr)-v*math.sin(dr),y+u*math.sin(dr)+v*math.cos(dr)) for u,v in [(0,0)]+p+[(l,0)]]
            ImageDraw.Draw(im).polygon([(u*S,v*S) for u,v in p],fill=tuple(int(255*min(1,k*sg)) for k in c0)+(255,))
    bleed(im,name)
def bleed(im,name,size=192,q=74):
    a=np.asarray(im).astype(np.float32)/255; A=a[...,3]; c=a[...,:3]*A[...,None]
    for s in(2,6,18,50):
        b=nd.gaussian_filter(A,s); cc=np.stack([nd.gaussian_filter(c[...,k],s) for k in range(3)],-1)/np.maximum(b,1e-4)[...,None]
        fill=(A<.02)&(b>1e-3) if s==2 else fill&(b>1e-3)
        a[...,:3]=np.where((A<.5)[...,None]&(b>2e-3)[...,None]&(a[...,:3].sum(-1)<.05)[...,None],cc,a[...,:3])
    rgb=Image.fromarray((np.clip(a[...,:3],0,1)*255).astype(np.uint8)).resize((size,size),Image.LANCZOS); al=Image.fromarray((A*255).astype(np.uint8)).resize((size,size),Image.LANCZOS)
    rgb.putalpha(al); rgb.save(O+name+'.webp',quality=q,method=6,exact=True)
def tau_dua():
    S=M//2; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(4)
    for i in range(46):
        t=i/45; x=.03+.90*t
        for sd in(-1,1):
            l=(.10+.36*math.sin(math.pi*min(1,t*.92+.10))**.8)*r.uniform(.88,1.05); an=(.95-.55*t)*sd; g=(.62+.3*r.random())*(1.05 if sd<0 else .86); w=.0085
            tip=(x+l*math.cos(an),.5+l*math.sin(an)); nrm=(-math.sin(an),math.cos(an)); mid=(x+l*.45*math.cos(an),.5+l*.45*math.sin(an))
            d.polygon([(p[0]*S,p[1]*S) for p in((x,.5),(mid[0]+nrm[0]*w,mid[1]+nrm[1]*w),tip,(mid[0]-nrm[0]*w,mid[1]-nrm[1]*w))],fill=(int(g*250),int(g*255),int(g*215),255))
    d.line([(0,S*.5),(.95*S,S*.5)],fill=(225,222,170,255),width=9); bleed(im,'taudua')
def tranh():
    # mai la / rom: 4 lop chong, mep lop xo, soi doc
    nl=4; h=N/nl; r=np.random.default_rng(31); f=fbm((N,N),(3,70),80,4); g=fbm((N,N),(5,26),81,3); e=fbm((N,N),(2,34),82,3); v=((yy+e*9)%h)/h
    C=.80+.30*f+.12*g; C=C*(.55+.45*sm(0,.16,v))*(1-.10*v); H=v*5+f*3.; out('tranh',tint(C,.02),H,1.,q=66,qn=60)
def nuoc():
    a=fbm((N,N),(5,5),60,5); b=fbm((N,N),(11,8),61,4); h=np.abs(a)*-1+b*.4; C=.93+.10*a; out('nuoc',tint(C,-.01),h*5,1.0,q=70,qn=70)
def co():
    f=fbm((N,N),(5,5),70,5); g=fbm((N,N),(64,40),71,3); C=.80+.12*f+.30*g; a=np.stack([C*(1+.10*f),C,C*(.86-.1*f)],-1); out('co',a)
def lat():
    # da lat vuong 4x4, mach mo
    w=N/4; r=np.random.default_rng(9); T=r.uniform(.88,1.0,(4,4)); i=(yy//w).astype(int); j=(xx//w).astype(int); u=xx%w; v=yy%w; e=np.minimum(np.minimum(u,w-u),np.minimum(v,w-v)); m=sm(.4,1.8,e); f=fbm((N,N),(8,8),72,5); C=T[i,j]*(1+.09*f)*(.62+.38*m); out('lat',tint(C,.004))
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    for f in(ngoi_vay,ngoi_ong,gach,da_khoi,da_tho,vua,vua_cu,go,tranh,tau_dua,nuoc,co,lat): f()
    la(); la('lanho',420,7,(.05,.085),.42); la('lathong',520,9,(.09,.15),.10)
    L=sorted(os.listdir(O)); print(sum(os.path.getsize(O+f) for f in L)//1024,'KB',[(f,os.path.getsize(O+f)//1024) for f in L])
    W=Image.new('RGB',(8*200,((len(L)+7)//8)*200),(120,130,150))
    for k,f in enumerate(L):
        im=Image.open(O+f); im=im.convert('RGBA').resize((196,196)); W.paste(im,(k%8*200,k//8*200),im)
    W.save(O+'_xem_het.jpg',quality=90)
