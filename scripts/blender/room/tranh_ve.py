"""tranh_ve.py — bien canh ket xuat (canh.py) thanh tranh son dau: loc Kuwahara hai lan (net co to roi net co nho),
tang do dam, phu van vai toan va lop dau bong. Ghep voi ban do Viet Nam va mat trong dong thanh mot tam ghep tranh.png;
canh ngoai cua so thanh ngoai.png."""
import os,sys
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures']
import numpy as np
from PIL import Image
from scipy import ndimage as nd
def kuwahara(a,r):
    """8 cung quanh diem; lay trung binh cung co phuong sai nho nhat -> mang mau nhu net co"""
    L=a.mean(-1); best=None; out=np.zeros_like(a); yy,xx=np.mgrid[-r:r+1,-r:r+1]; d=np.hypot(xx,yy); th=np.arctan2(yy,xx); W=0
    for k in range(8):
        dt=np.abs((th-k*np.pi/4+np.pi)%(2*np.pi)-np.pi); w=((d<=r)&((dt<np.pi/8+.12)|(d<.5))).astype(np.float32); w/=w.sum()
        from scipy.signal import fftconvolve as fc
        P=lambda x:fc(np.pad(x,r,mode='edge'),w,mode='valid'); m=P(L); v=np.maximum(P(L*L)-m*m,0); s=1/(1e-5+v)**2.2
        out+=np.stack([P(a[...,c]) for c in range(3)],-1)*s[...,None]; W=W+s
    return (out/W[...,None]).astype(np.float32)
def son_dau(I,seed=0,r1=7,r2=3,sat=1.28,con=1.12):
    a=np.asarray(I.convert('RGB'),np.float32)/255; b=kuwahara(a,r1); hi=a-nd.gaussian_filter(a,(2.2,2.2,0)); b=kuwahara(np.clip(b+.9*hi,0,1),r2)
    g=b.mean(-1,keepdims=True); b=g+(b-g)*sat; b=(b-.5)*con+.5
    # net co: van doc theo huong vuong goc gradient, tao go son
    L=nd.gaussian_filter(b.mean(-1),1.5); gy,gx=np.gradient(L); n=np.random.default_rng(seed).standard_normal(L.shape).astype(np.float32); ang=np.arctan2(nd.gaussian_filter(gx,6),-nd.gaussian_filter(gy,6)+1e-6); acc=np.zeros_like(L); yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]].astype(np.float32)
    for t in range(-7,8): acc+=nd.map_coordinates(n,[yy+np.sin(ang)*t,xx+np.cos(ang)*t],order=1,mode='wrap')
    acc=nd.gaussian_filter(acc,.8); acc/=acc.std(); b*=(1+.022*acc)[...,None]
    y,x=np.mgrid[0:L.shape[0],0:L.shape[1]]; vai=np.sin(x*2*np.pi/3.2)*np.sin(y*2*np.pi/3.2); b*=(1+.018*vai)[...,None]; b*=np.array([1.02,1.0,.955]); return Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8))
def ban_do(N=1024):
    """ban do treo tuong kieu co: 34 tinh thanh, Q.D. Hoang Sa, Q.D. Truong Sa (Viet Nam), hoa gio, khung kinh vi do"""
    import json,glob
    from PIL import ImageDraw,ImageFont
    from noise import fbm,hexc
    M=N*2; FT=lambda s,b=True,it=False:ImageFont.truetype(sorted(f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Serif' in f and 'Condensed' not in f and ('Bold' in f)==b and ('Italic' in f)==it)[0],s)
    d0=json.load(open(REPO+'/data/vn_provinces_34_simplified.json')); arr=lambda p:np.array(p,float).reshape(-1,2)
    A=np.concatenate([arr(p) for q in d0['provinces'] for p in q['rawPolys']]); IS={k:[arr(p) for p in d0['islands'][k]] for k in('hoangSaRaw','truongSaRaw')}
    B=np.concatenate([A]+[p for v in IS.values() for p in v]); mn,mx=B.min(0),B.max(0); m0=150; s=min((M-2*m0-40)/(mx[0]-mn[0]),(M-2*m0-20)/(mx[1]-mn[1])); ox=(M-(mx[0]-mn[0])*s)/2-30; oy=(M-(mx[1]-mn[1])*s)/2; f=lambda p:[((x-mn[0])*s+ox,(y-mn[1])*s+oy) for x,y in p]
    land=Image.new('L',(M,M),0); dl=ImageDraw.Draw(land)
    for q in d0['provinces']:
        for p in q['rawPolys']: dl.polygon(f(arr(p)),fill=255)
    L=np.asarray(land,np.float32)/255; D=nd.distance_transform_edt(L[::4,::4]<.5); D=np.asarray(Image.fromarray(D.astype(np.float32)).resize((M,M),Image.BILINEAR))*4
    n=fbm((M//2,M//2),(5,5),5,6); n=np.asarray(Image.fromarray(n.astype(np.float32)).resize((M,M),Image.BILINEAR)); sea=np.array(hexc('#d9cfa6'))*(1+.10*n)[...,None]; w=np.exp(-D/60)[...,None]; sea=sea*(1-.55*w)+np.array(hexc('#8fb0a6'))*.55*w
    for k in range(1,5): sea*=(1-.16*np.exp(-((D-k*17)/2.6)**2)/k**.5)[...,None]
    I=Image.fromarray((np.clip(sea,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I)
    for k in range(1,8): t=m0+(M-2*m0)*k/8; d.line([(m0,t),(M-m0,t)],fill='#b9a878',width=2); d.line([(t,m0),(t,M-m0)],fill='#b9a878',width=2)
    for q in d0['provinces']:
        c=tuple(int(int(q['color'][i:i+2],16)*.58+[176,140,84][j]*.42) for j,i in enumerate((1,3,5)))
        for p in q['rawPolys']:
            P=f(arr(p)); d.polygon(P,fill=c); d.line(P+[P[0]],fill='#4a2f16',width=4,joint='curve')
    J=np.asarray(I,np.float32)/255; g=nd.gaussian_filter(L,9); J=J*(1-.22*L*(1-np.clip((g-.5)*2,0,1)))[...,None]; J*=(1+.05*n)[...,None]; I=Image.fromarray((np.clip(J,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I); C={}
    for k,v in IS.items():
        P=[np.array(f(p)).mean(0) for p in v]; C[k]=np.array(P)
        for x,y in P: d.ellipse([x-8,y-8,x+8,y+8],fill='#b5482a',outline='#4a2f16',width=2)
    def tx(x,y,t,z,c,**k): d.multiline_text((x,y),t,font=FT(z,k.pop('b',True),k.pop('it',False)),fill=c,anchor='mm',align='center',spacing=4,stroke_width=5,stroke_fill='#dccfa4',**k)
    h,t=C['hoangSaRaw'],C['truongSaRaw']; tx(h[:,0].mean(),h[:,1].min()-62,'Q.Đ. Hoàng Sa\n(Việt Nam)',42,'#4a2f16'); tx(min(t[:,0].mean(),M-m0-150),t[:,1].min()-62,'Q.Đ. Trường Sa\n(Việt Nam)',42,'#4a2f16')
    tx(M*.70,(h[:,1].max()+t[:,1].min())/2-20,'BIỂN ĐÔNG',66,'#3f6f73',it=True)
    # tieu de trong bang giay
    cx,cy=M*.70,m0+165; d.rounded_rectangle([cx-430,cy-105,cx+430,cy+105],26,fill='#e9dbb2',outline='#7a4a1c',width=7); d.rounded_rectangle([cx-410,cy-86,cx+410,cy+86],18,outline='#b98a3c',width=4); d.text((cx,cy-4),'VIỆT NAM',font=FT(128),fill='#7a1d17',anchor='mm')
    # hoa gio
    gx,gy,R=M*.175,M*.52,150
    for r,w in((R,5),(R*.9,2),(R*.35,3)): d.ellipse([gx-r,gy-r,gx+r,gy+r],outline='#6b4520',width=w)
    for k in range(16):
        a=k*np.pi/8; l=R*(1.28 if k%4==0 else 1.0 if k%2==0 else .72); q=.11 if k%2==0 else .07
        for sg,c in((1,'#7a1d17' if k%4==0 else '#6b4520'),(-1,'#e4cf96')): d.polygon([(gx,gy),(gx+l*np.sin(a),gy-l*np.cos(a)),(gx+R*.30*np.sin(a+sg*q*3.2),gy-R*.30*np.cos(a+sg*q*3.2))],fill=c,outline='#4a2f16')
    for t0,x,y in(('B',0,-1),('N',0,1),('Đ',1,0),('T',-1,0)): d.text((gx+x*R*1.48,gy+y*R*1.48),t0,font=FT(52),fill='#7a1d17',anchor='mm')
    # khung chia do
    for a,w,c in((60,16,'#7a4a1c'),(92,4,'#7a4a1c'),(136,6,'#7a4a1c')): d.rectangle([a,a,M-a,M-a],outline=c,width=w)
    k=0; e=(M-2*94)/32
    for i in range(32):
        if i%2: continue
        u=94+i*e
        for r in([u,96,u+e,134],[u,M-134,u+e,M-96],[96,u,134,u+e],[M-134,u,M-96,u+e]): d.rectangle(r,fill='#7a4a1c')
    J=np.asarray(I.resize((N,N),Image.LANCZOS),np.float32)/255; y,x=np.mgrid[0:N,0:N]/N-.5; J*=(1-.30*np.clip((np.maximum(abs(x),abs(y))-.38)/.12,0,1)**2)[...,None]; return Image.fromarray((np.clip(J,0,1)*255).astype(np.uint8))
O={'ban_do':(0,0,1024,1024),'hue':(0,1228,1024,820),'ho_guom':(1024,0,1024,614),'ha_long':(1024,614,1024,614),'hoi_an':(1024,1228,1024,820)}   # o trong tam ghep 2048 (trai, tren, rong, cao)
if __name__=='__main__':
    D=REPO+'/public/assets/materials/'
    if 'ghep' not in sys.argv:
        for k in ('ho_guom','ha_long','hoi_an','hue'):
            if len(sys.argv)<2 or k in sys.argv[1:]: son_dau(Image.open(f'{WORK}/canh_{k}.png'),len(k)).save(f'{WORK}/ve_{k}.png'); print('ve',k)
        if len(sys.argv)<2 or 'ban_do' in sys.argv[1:]: ban_do().save(WORK+'/ve_ban_do.png'); print('ban do')
    else:
        S=Image.new('RGB',(2048,2048),'#2a1a10')
        for k,(x,y,w,h) in O.items(): S.paste(Image.open(f'{WORK}/ve_{k}.png').convert('RGB').resize((w,h),Image.LANCZOS),(x,y))
        S.save(WORK+'/tranh.png'); S.save(D+'tranh.webp',quality=80,method=6)
        g=Image.open(WORK+'/canh_ngoai.png').convert('RGB'); a=np.asarray(g,np.float32)/255; a=nd.gaussian_filter(a,(1.6,1.6,0)); a=np.clip((a-.5)*1.06+.50,0,1); g=Image.fromarray((a*255).astype(np.uint8)).resize((1024,630),Image.LANCZOS); g.save(WORK+'/ngoai.png'); g.save(D+'ngoai.webp',quality=82,method=6)
        for f in('tranh','ngoai'): print(f,os.path.getsize(D+f+'.webp')//1024,'KB')
