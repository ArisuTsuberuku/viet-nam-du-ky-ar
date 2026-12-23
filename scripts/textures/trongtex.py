import os
REPO=os.path.abspath(__file__)
for _ in range(3): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import sys,math; sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']; from noise import *; from PIL import Image,ImageDraw
D=REPO+'/public/assets/materials/'
def out(h,n,seed,st=2.6,size=None,wrap=True,cold=('#3a2c14','#7a5524','#c08a3c')):
    H,W=h.shape; m=fbm((H,W),(4,8),seed,6); f=fbm((H,W),(30,60),seed+3,3); t=np.clip(h*.72+.16+.10*m+.04*f,0,1)
    c=ramp(t,[(0,hexc(cold[0])),(.35,hexc(cold[1])),(1,hexc(cold[2]))]); g=np.clip((.34-h)*1.4+.5*m,0,1)[...,None]*.42; c=c*(1-g)+np.array(hexc('#2f4b3c'))*g
    r=np.clip(.52-.24*h+.10*m+.05*f,.16,.8); me=np.clip(1-.55*g[...,0],0,1)
    save(c,D+n+'_mau.webp',84,size); save(normal(h+.03*f,st,wrap),D+n+'_n.webp',84,size); save(np.stack([np.clip(.55+.5*h,0,1),r,me],-1),D+n+'_orm.webp',82,size); return c
def pil(w,h): I=Image.new('L',(w*2,h*2),0); return I,ImageDraw.Draw(I)
def fin(I,w,h,b=.8): return nd.gaussian_filter(np.asarray(I.resize((w,h),Image.LANCZOS)).astype(np.float32)/255,b,mode='wrap')
# --- than trong: 1024x512, lap theo u
W,Hh=1024,512; I,d=pil(W,Hh); S=2
def line(y,t=4): d.rectangle([0,(y)*S,W*S,(y+t)*S],fill=255)
def vong(y,r,n): [d.ellipse([((i+.5)*W/n-r)*S,(y-r)*S,((i+.5)*W/n+r)*S,(y+r)*S],outline=255,width=5) or d.ellipse([((i+.5)*W/n-r*.3)*S,(y-r*.3)*S,((i+.5)*W/n+r*.3)*S,(y+r*.3)*S],fill=255) for i in range(n)]
def rang(y0,y1,n): [d.polygon([(i*W/n*S,y1*S),((i+.5)*W/n*S,y0*S),((i+1)*W/n*S,y1*S)],fill=230) for i in range(n)]
line(8,5);rang(20,38,64);line(42);vong(58,11,32);line(74);rang(82,100,64);line(104,5)
# thuyen + nguoi (tang trong)
for k in range(2):
    x=k*512+256; y=205
    p=[(x-235,y-52),(x-205,y-8),(x-150,y+20),(x,y+30),(x+150,y+20),(x+205,y-8),(x+240,y-60),(x+214,y-26),(x+150,y+2),(x,y+12),(x-150,y+2),(x-212,y-22)]; d.polygon([(a*S,b*S) for a,b in p],fill=255)
    d.line([((x-235)*S,(y-52)*S),((x-222)*S,(y-78)*S),((x-196)*S,(y-70)*S)],fill=255,width=10); d.ellipse([(x-228)*S,(y-76)*S,(x-216)*S,(y-64)*S],outline=0,width=3)
    for j in range(6):
        q=x-150+j*60; d.polygon([(a*S,b*S) for a,b in [(q-9,y+8),(q+9,y+8),(q+5,y-34),(q-5,y-34)]],fill=235); d.ellipse([(q-7)*S,(y-50)*S,(q+7)*S,(y-36)*S],fill=255)
        for a in(-24,-8,8,24): d.line([(q*S,(y-46)*S),((q+a)*S,(y-82+abs(a)*.5)*S)],fill=255,width=7)
        d.line([((q+4)*S,(y-26)*S),((q+26)*S,(y+(-60 if j%2 else 18))*S)],fill=255,width=6)
    if 1:
        for a in(-1,1): d.polygon([(b*S,c*S) for b,c in [(x+a*256-20,y+34),(x+a*256+2,y+22),(x+a*256+26,y+36),(x+a*256,y+44)]],fill=220)
line(250,5);vong(268,10,32);line(284,4);line(292,4)
# lung trong: o dung + chien binh
for i in range(8):
    x=i*128; 
    for a in(0,8,16): d.rectangle([(x+a)*S,302*S,(x+a+3)*S,408*S],fill=255)
    for b in range(7): d.line([((x+3)*S,(304+b*15)*S),((x+16)*S,(312+b*15)*S)],fill=200,width=4)
    q=x+72; y=392; d.polygon([(a*S,b*S) for a,b in [(q-14,y+8),(q-3,y-24),(q-8,y-48),(q+8,y-48),(q+5,y-24),(q+16,y+8),(q+6,y+8),(q,y-16),(q-5,y+8)]],fill=245); d.ellipse([(q-8)*S,(y-66)*S,(q+8)*S,(y-50)*S],fill=255)
    for a in(-20,-7,7,20): d.line([(q*S,(y-62)*S),((q+a)*S,(y-88+abs(a)*.5)*S)],fill=255,width=6)
    d.line([((q+6)*S,(y-42)*S),((q+34)*S,(y-54)*S)],fill=255,width=7); d.line([((q+34)*S,(y-84)*S),((q+34)*S,(y+4)*S)],fill=255,width=5); d.ellipse([(q-40)*S,(y-46)*S,(q-20)*S,(y-14)*S],outline=255,width=6); d.line([((q-6)*S,(y-42)*S),((q-24)*S,(y-32)*S)],fill=255,width=7)
line(416,5);rang(426,440,64);line(444,4);line(470,3);line(498,6)
a=out(fin(I,W,Hh),'trong_than',61,3.4)
# --- vanh mat: 1024x96
W2,H2=1024,128; I,d=pil(W2,H2); W=W2
line(3,5);rang(12,32,48);line(36,4);vong(64,17,24);line(88,4);rang(96,114,48);line(119,5)
b=out(fin(I,W2,H2),'trong_vanh',71,3.0)
# --- mat non: sao 14 canh + vanh hoa van (phang)
from art import trong
h,r=trong(1024); h=nd.gaussian_filter(h,.6); c=out(h,'trong_mat',81,3.2,(1024,1024),False)
Image.fromarray((np.clip(np.concatenate([a,np.repeat(b,1,0),np.zeros((0,1024,3))],0),0,1)*255).astype(np.uint8)).save(WORK+'/tr.jpg',quality=88)
# --- go lac long chao: son mai do nau
