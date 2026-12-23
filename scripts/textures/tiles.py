from noise import *
from PIL import Image,ImageDraw,ImageFilter
import math
def gach():
    # hoa van gach bong 2x2 vien (doi xung 4), ve 1/4 roi lat
    n=1024; I=Image.new('RGB',(n,n),'#e9dcc0'); d=ImageDraw.Draw(I)
    R=lambda c,r,f:d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=f)
    den='#2f3b3a'; xanh='#3f7468'; do='#a8502f'; kem='#e9dcc0'; vang='#c9973f'
    def canh(c,r0,r1,w,a,f):
        p=[]; 
        for t in np.linspace(0,1,30): 
            u=r0+(r1-r0)*t; v=w*math.sin(math.pi*t**.8); p.append((u,v))
        p+= [(u,-v) for u,v in p[::-1]]
        ca,sa=math.cos(a),math.sin(a); d.polygon([(c[0]+u*ca-v*sa,c[1]+u*sa+v*ca) for u,v in p],fill=f)
    # goc: vong tron lon
    for c in [(0,0),(n,0),(0,n),(n,n)]:
        R(c,455,xanh); R(c,425,kem); R(c,392,den); R(c,300,kem)
        for k in range(16): canh(c,300,386,24,k*math.pi/8+math.pi/16,kem)
        for k in range(8): canh(c,40,290,52,k*math.pi/4,do); 
        for k in range(8): canh(c,60,230,24,k*math.pi/4,vang)
        for k in range(8): canh(c,60,285,26,k*math.pi/4+math.pi/8,xanh)
        R(c,66,den); R(c,40,vang)
    c=(n/2,n/2)
    for k in range(4): canh(c,30,330,74,k*math.pi/2+math.pi/4,xanh) if 0 else None
    for k in range(4): canh(c,20,250,60,k*math.pi/2,den)
    for k in range(4): canh(c,20,215,34,k*math.pi/2,vang)
    for k in range(4): canh(c,20,150,44,k*math.pi/2+math.pi/4,do)
    R(c,46,den); R(c,28,kem)
    a=np.asarray(I.resize((1024,1024),Image.LANCZOS)).astype(np.float32)/255
    # 4 vien (moi vien 512): mach vua, sac lech, vet mon
    yy,xx=np.mgrid[0:1024,0:1024]; e=np.minimum.reduce([yy%512,511-yy%512,xx%512,511-xx%512]).astype(np.float32)
    g=1-sm(1.5,4.5,e); r=np.random.default_rng(3)
    for i in range(2):
        for j in range(2): a[i*512:i*512+512,j*512:j*512+512]*=1+r.uniform(-.05,.05)
    m=fbm((1024,1024),(5,5),5,6); f=fbm((1024,1024),(60,60),8,4)
    a=a*(1+.10*m+.07*f)[...,None]; a=a*(1-.55*g[...,None])
    a=a*.93+.02
    rough=np.clip(.26+.16*np.maximum(m,-.3)+.08*f+.5*g,.08,1); h=-g*2.2+.10*f
    save(a,'gach_mau.png'); save(normal(h,1.),'gach_n.png'); save(np.stack([np.ones_like(rough),rough,0*rough],-1),'gach_orm.png')
def vua():
    h=fbm((512,512),(4,4),21,6); k=fbm((512,512),(40,40),22,3)
    c=.93+.06*h+.03*k; save(c,'vua_mau.png'); save(normal(h*2+k*.7,1.),'vua_n.png')
def ni():
    # vai ni: soi roi + det cheo mo
    n=512; f=fbm((n,n),(80,80),31,2); yy,xx=np.mgrid[0:n,0:n]
    det=np.sin((xx+yy)*2*np.pi/8)*.35+np.sin((xx-yy)*2*np.pi/8)*.35
    lint=fbm((n,n),(6,6),34,5)
    h=f*1.4+det*.5; save(np.clip(.86+.10*f+.05*det+.07*lint,0,1),'ni_mau.png'); save(normal(h,1.3),'ni_n.png')
def dong():
    n=512; r=np.random.default_rng(5); s=nd.gaussian_filter1d(r.random((n,n)).astype(np.float32),18,axis=1,mode='wrap'); s=(s-s.mean())/s.std()
    m=fbm((n,n),(5,5),41,5); rough=np.clip(.30+.05*s+.14*m,.12,.8); ao=np.clip(.94+.10*m,0,1)
    save(np.stack([ao,rough,np.ones_like(ao)],-1),'dong_orm.png'); save(normal(s*.25+m*.8,1.),'dong_n.png')
gach();vua();ni();dong()
