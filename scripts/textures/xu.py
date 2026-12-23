"""Atlas dong xu Dong Son: 5 menh gia, moi o 384x480 (mat 352 px + dai canh). Sinh mau, phap tuyen, ORM."""
import os
REPO=os.path.abspath(__file__)
for _ in range(3): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
from noise import *; from PIL import Image,ImageDraw,ImageFont
D=REPO+'/public/assets/materials/'; W,H=384,480; S=3; R=176; C=192
F='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
pol=lambda r,a:(C*S+np.sin(a)*r*R*S,C*S-np.cos(a)*r*R*S)
def L(): I=Image.new('L',(W*S,W*S),0); return I,ImageDraw.Draw(I)
def ring(d,r,w,f=255): a=C*S; k=r*R*S; d.ellipse([a-k,a-k,a+k,a+k],outline=f,width=max(1,int(w*R*S)))
def disc(d,r,f): a=C*S; k=r*R*S; d.ellipse([a-k,a-k,a+k,a+k],fill=f)
def dots(d,r,n,q,f=255):
    for i in range(n): x,y=pol(r,2*np.pi*i/n); k=q*R*S; d.ellipse([x-k,y-k,x+k,y+k],fill=f)
def poly(d,r,a,sc,P,f=255):
    c,s=np.cos(a),np.sin(a); cx,cy=pol(r,a); k=sc*R*S; d.polygon([(cx+(x*c-y*s)*k,cy+(x*s+y*c)*k) for x,y in P],fill=f)
CHIM=[(-1.5,.12),(-.7,-.02),(-.25,-.22),(-.55,-.62),(.05,-.36),(.35,-.3),(.6,-.5),(.72,-.32),(1.45,-.2),(.72,-.1),(.45,.06),(.1,.16),(-.2,.46),(-.28,.18),(-.8,.2),(-1.45,.4)]
THUYEN=[(-1.2,-.5),(-.95,-.05),(-.5,.18),(.5,.18),(.95,-.05),(1.2,-.55),(.95,.28),(.5,.46),(-.5,.46),(-.95,.28)]
def num(d,t,h,f=255,y=0):
    s=int(h*R*S); ft=ImageFont.truetype(F,s); b=d.textbbox((0,0),t,font=ft); d.text((C*S-(b[0]+b[2])/2,C*S+y*R*S-(b[1]+b[3])/2),t,font=ft,fill=f)
def make(v):
    I,d=L(); E,e=L()   # I: kim loai noi, E: vung men
    ring(d,1.0,.095); ring(d,.875,.02,200)
    if v==500:
        disc(e,.86,255); ring(d,.56,.025); dots(d,.835,48,.013)
        for i in range(8): poly(d,.70,i*np.pi/4,.155,CHIM); 
        for i in range(8): x=2*np.pi*(i+.5)/8; poly(d,.70,x,.05,[(-.4,0),(0,-.9),(.4,0),(0,.9)])
        disc(e,.535,0); num(d,'500',.40)
        for i in range(28): poly(d,.50,i*np.pi/14,.045,[(-1,.9),(0,-.5),(1,.9)],170)
    elif v==100:
        disc(e,.86,255); ring(d,.56,.025); dots(d,.835,44,.013)
        for i in range(6): poly(d,.70,i*np.pi/3,.21,THUYEN); [poly(d,.70+.055,i*np.pi/3+k*.10,.05,[(-.45,1.2),(-.3,-.6),(0,-1.2),(.3,-.6),(.45,1.2)]) for k in(-1,0,1)]
        disc(e,.535,0); num(d,'100',.42); dots(d,.495,36,.012,190)
    elif v==50:
        disc(e,.86,255); ring(d,.60,.025)
        for i in range(36): poly(d,.80,i*np.pi/18,.06,[(-.95,.7),(0,-.9),(.95,.7)])
        for i in range(18): x,y=pol(.685,2*np.pi*i/18); k=.05*R*S; d.ellipse([x-k,y-k,x+k,y+k],outline=255,width=int(.014*R*S)); k*=.32; d.ellipse([x-k,y-k,x+k,y+k],fill=255)
        disc(e,.575,0); num(d,'50',.60)
    elif v==20:
        disc(e,.86,255); k=.60*R*S; a=C*S; q=.50; 
        for i in range(24): poly(d,.80,i*np.pi/12,.05,[(-.3,.9),(-.3,-.9),(.3,-.9),(.3,.9)])
        ring(d,.72,.02); d.rounded_rectangle([a-q*R*S,a-q*R*S,a+q*R*S,a+q*R*S],int(.06*R*S),outline=255,width=int(.03*R*S)); ed=ImageDraw.Draw(E); ed.rounded_rectangle([a-(q-.03)*R*S]*2+[a+(q-.03)*R*S]*2,int(.05*R*S),fill=0); num(d,'20',.62)
    else:
        a=C*S; q=.44; ring(d,.72,.02); dots(d,.80,30,.022)
        d.rounded_rectangle([a-q*R*S,a-q*R*S,a+q*R*S,a+q*R*S],int(.05*R*S),outline=255,width=int(.03*R*S)); num(d,'10',.56)
        for i in range(4): poly(d,.58,i*np.pi/2,.10,[(-1.6,.35),(0,-.5),(1.6,.35)])
    g=lambda I:np.asarray(I.resize((W,W),Image.LANCZOS)).astype(np.float32)/255
    return g(I),g(E)
SPEC={500:('#7a4a08','#e2a52c','#ffdf83','#a3120f'),100:('#5c6166','#c3c8cd','#f7f9fb','#173a78'),50:('#5a2411','#c06a3c','#f0a878','#0d6b4d'),20:('#5d4d1a','#b39a45','#e9d795','#0f6f86'),10:('#33210f','#86592d','#c08c50',None)}
N=len(SPEC); mau=np.zeros((H,W*N,3)); hh=np.zeros((H,W*N),np.float32); orm=np.zeros((H,W*N,3)); ns=[]
for i,(v,(c0,c1,c2,en)) in enumerate(SPEC.items()):
    m,e=make(v); e=e*(1-np.clip(m*1.4,0,1)); hs=nd.gaussian_filter(m,1.0); full=np.zeros((H,W),np.float32); full[:W]=hs
    ed=np.zeros((H,W),np.float32); xs=np.arange(W); ree=np.abs(np.sin(xs*np.pi*26/W)); yy=np.arange(80); prof=sm(0,10,yy)*sm(0,10,79-yy); band=sm(24,30,yy)*sm(24,30,79-yy)
    full[392:472]=(prof[:,None]*(.55+.45*ree[None]))*(1-band[:,None]*.75); ed[392:472]=band[:,None]*(np.sin(xs*2*np.pi*4/W)>-.1)[None]
    E=ed; E[:W]=np.maximum(E[:W],e); f=fbm((H,W),(16,14),500+v,5); s2=fbm((H,W),(3,120),900+v,2)
    t=np.clip(full*.62+.24+.12*f+.05*s2,0,1); col=ramp(t,[(0,hexc(c0)),(.55,hexc(c1)),(1,hexc(c2))])
    if en: ec=np.array(hexc(en))*(1+.16*f[...,None]); col=col*(1-E[...,None])+ec*E[...,None]
    else: g=np.clip(.35-full+.5*f,0,1)[...,None]*.5; col=col*(1-g)+np.array(hexc('#35523f'))*g
    x0=i*W; mau[:,x0:x0+W]=col; hh[:,x0:x0+W]=full+.03*f; ro=np.clip(.40-.16*full+.12*f+.04*s2+(.16 if v==10 else 0),.12,.9); me=1-E*(1 if en else 0)
    ro=ro*(1-E)+(.16+.05*f)*E; orm[:,x0:x0+W]=np.stack([np.clip(.6+.5*full,0,1),ro,me],-1); ns.append(normal(hh[:,x0:x0+W],3.4,False))
save(mau,D+'xu_mau.webp',86); save(np.concatenate(ns,1),D+'xu_n.webp',86); save(orm,D+'xu_orm.webp',84); save(mau,WORK+'/xu.jpg')
