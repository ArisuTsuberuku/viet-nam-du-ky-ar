"""Atlas hieu ung thoi tiet 4x2 o 256 px: may 1-3, suong, mat troi Dong Son, quang sang, dao/mai, long den/tuyet. RGBA."""
import os
REPO=os.path.abspath(__file__)
for _ in range(3): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
from noise import *; from PIL import Image,ImageDraw
D=REPO+'/public/assets/materials/'; n=256; S=4
yy,xx=np.mgrid[0:n,0:n].astype(np.float32); xx=(xx+.5)/n*2-1; yy=(yy+.5)/n*2-1
def cloud(seed,flat=1.0):
    r=np.random.default_rng(seed); den=np.zeros((n,n),np.float32); hgt=np.zeros((n,n),np.float32)
    for i in range(26):
        a=r.uniform(-1,1); cx=a*.56; cy=.22-r.random()**1.3*.62*(1-a*a*.75)*flat; q=r.uniform(.15,.34)*(1-.38*abs(a))
        d2=((xx-cx)**2+(yy-cy)**2)/q**2; h=np.sqrt(np.clip(1-d2,0,1)); den=np.maximum(den,sm(0,.55,h)); hgt=np.maximum(hgt,h*q+ (.3-cy)*.10)
    f=fbm((n,n),(6,6),seed,6); f2=fbm((n,n),(14,14),seed+5,4)
    den=np.clip(den*1.15+f*.75+f2*.25-.10,0,1)*sm(.42,.22,yy)*sm(1,.80,np.hypot(xx,yy)); hg=nd.gaussian_filter(hgt,4)+f*.025+f2*.006
    gx=nd.sobel(hg,1)*14; gy=nd.sobel(hg,0)*14; sh=np.clip(.86+gy*.17-gx*.05-(yy-.02)*.30,.42,1)
    a=nd.gaussian_filter(sm(.10,.80,den),1.6); return np.dstack([sh]*3+[a])
def mist(seed):
    f=fbm((n,n),(3,5),seed,6); a=np.exp(-(xx/.62)**2-(yy/.30)**2)*np.clip(.72+f*1.1,0,1)*sm(1,.7,np.abs(xx))*sm(1,.6,np.abs(yy)); return np.dstack([np.clip(.86+f*.15,0,1)]*3+[np.clip(a,0,1)])
def pil(fn):
    I=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); fn(ImageDraw.Draw(I),lambda x,y:((x+1)/2*n*S,(y+1)/2*n*S)); return np.asarray(I.resize((n,n),Image.LANCZOS)).astype(np.float32)/255
def sun(d,p):
    def star(k,r0,r1,c): d.polygon([p(np.sin(i*np.pi/k)*(r0 if i%2 else r1),-np.cos(i*np.pi/k)*(r0 if i%2 else r1)) for i in range(2*k)],fill=c)
    star(14,.40,.92,(255,176,32,255)); star(14,.36,.84,(255,214,92,255)); e=lambda r,c:d.ellipse([p(-r,-r),p(r,r)],fill=c)
    e(.46,(196,106,10,255)); e(.43,(255,205,74,255)); e(.33,(214,128,18,255)); e(.31,(255,222,120,255)); star(14,.10,.27,(206,112,12,255)); e(.08,(255,236,170,255))
def glow(): r=np.hypot(xx,yy); a=np.clip(1-r,0,1)**2.2; return np.dstack([np.ones((n,n)),np.full((n,n),.86),np.full((n,n),.55),a])
def flower(d,p):
    for (cx,cy,q,c,c2) in ((-.48,0,.40,(255,150,176,255),(232,70,110,255)),(.48,0,.40,(255,214,48,255),(240,150,10,255))):
        for i in range(5):
            a=i*2*np.pi/5; x=cx+np.sin(a)*q*.55; y=cy-np.cos(a)*q*.55; r=q*.47; d.ellipse([p(x-r,y-r),p(x+r,y+r)],fill=c)
        for i in range(5): a=i*2*np.pi/5+.3; d.line([p(cx,cy),p(cx+np.sin(a)*q*.42,cy-np.cos(a)*q*.42)],fill=c2,width=9)
        d.ellipse([p(cx-q*.18,cy-q*.18),p(cx+q*.18,cy+q*.18)],fill=c2)
def lan(d,p):
    # trai: long den Hoi An (loe), phai: bong tuyet
    c=[(-.50+np.sin(t)*.34,np.cos(t)*.40-.06) for t in np.linspace(0,2*np.pi,60)]; d.polygon([p(x,y) for x,y in c],fill=(236,48,30,255))
    for k in(-.22,-.08,.08,.22): d.line([p(-.5+k*.75,-.42),p(-.5+k*1.5,-.06),p(-.5+k*.75,.32)],fill=(255,158,60,255),width=10,joint='curve')
    d.ellipse([p(-.66,-.24),p(-.34,.12)],fill=(255,170,72,255)); d.rectangle([p(-.62,-.50),p(-.38,-.42)],fill=(214,160,50,255)); d.rectangle([p(-.62,.30),p(-.38,.38)],fill=(214,160,50,255)); [d.line([p(-.5+k,.38),p(-.5+k,.78)],fill=(255,190,60,255),width=8) for k in(-.07,0,.07)]
    for i in range(6):
        a=i*np.pi/3; e=(.5+np.sin(a)*.40,-np.cos(a)*.40); d.line([p(.5,0),p(*e)],fill=(255,255,255,255),width=14)
        for s in(-1,1): b=a+s*.9; m=(.5+np.sin(a)*.24,-np.cos(a)*.24); d.line([p(*m),p(m[0]+np.sin(b)*.14,m[1]-np.cos(b)*.14)],fill=(255,255,255,255),width=11)
T=[cloud(3),cloud(11,.8),cloud(29,1.15),mist(7),pil(sun),glow(),pil(flower),pil(lan)]
at=np.concatenate([np.concatenate(T[:4],1),np.concatenate(T[4:],1)],0)
Image.fromarray((np.clip(at,0,1)*255).astype(np.uint8),'RGBA').save(D+'troi.webp',quality=88,method=6)
bg=np.full(at.shape[:2]+(3,),(.23,.42,.52)); Image.fromarray((np.clip(at[...,:3]*at[...,3:]+bg*(1-at[...,3:]),0,1)*255).astype(np.uint8)).save(WORK+'/troi.jpg')
