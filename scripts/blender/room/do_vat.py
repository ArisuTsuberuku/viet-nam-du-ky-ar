"""do_vat.py — tam ghep hoa van cho do dac trong phong (2048x1024): hai men lam hoa sen va son thuy, 32 gay sach
ten tac pham co dien Viet Nam, than trong dong, mat dong ho. O trang o (WHITE) danh cho vat mot mau.
Ghi: WORK/do_vat.png va public/assets/materials/do_vat.webp"""
import os,sys,math,random,glob
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work')
sys.path[:0]=[REPO+'/scripts/textures']
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from noise import fbm,hexc
AW,AH=2048,1024
def FT(s,b=True,it=False):
    L=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Serif' in f and 'Condensed' not in f and ('Bold' in f)==b and ('Italic' in f)==it]; return ImageFont.truetype(sorted(L)[0],s)
class Lam:
    """but ve men lam: do dam 0..255, ve gap doi roi thu nho"""
    def __init__(s,w,h): s.w,s.h=w*2,h*2; s.I=Image.new('L',(s.w,s.h),0); s.d=ImageDraw.Draw(s.I)
    def X(s,P): return [(x*s.w,y*s.h) for x,y in P]
    def poly(s,P,f,o=None,w=3):
        for dx in(-1,0,1):
            Q=[(x+dx,y) for x,y in P]; s.d.polygon(s.X(Q),fill=f)
            if o: s.d.line(s.X(Q+[Q[0]]),fill=o,width=w,joint='curve')
    def line(s,P,f,w):
        for dx in(-1,0,1): s.d.line(s.X([(x+dx,y) for x,y in P]),fill=f,width=w,joint='curve')
    def ring(s,y,f,w): s.d.line([(0,y*s.h),(s.w,y*s.h)],fill=f,width=w)
    def petal(s,cx,cy,l,wd,a,f,o,n=14,tip=.5,w=3,vein=False):
        """canh hoa nhon; l,wd tinh theo chieu cao tranh; a goc (0=len tren)"""
        ar=s.h/s.w; P=[]
        for i in range(n+1): t=i/n; P.append((wd*math.sin(math.pi*t**(.8))*(1-t*.15),l*t))
        P=P+[(-x,y) for x,y in P[::-1]]; ca,sa=math.cos(a),math.sin(a); Q=[(cx+(x*ca+y*sa)*ar,cy-(-x*sa+y*ca)) for x,y in P]; s.poly(Q,f,o,w)
        if vein: s.line([(cx,cy),(cx+l*.85*sa*ar,cy-l*.85*ca)],o,w)
    def sen(s,cx,cy,r):
        for a in(-1.35,1.35,-.95,.95): s.petal(cx,cy,r*1.02,r*.26,a,60,215)
        for a in(-.6,.6): s.petal(cx,cy,r*1.08,r*.29,a,95,230)
        for a in(-.28,.28): s.petal(cx,cy,r*1.0,r*.27,a,70,230)
        s.petal(cx,cy,r*.95,r*.27,0,125,240,vein=True); s.petal(cx,cy+r*.05,r*.42,r*.22,math.pi,120,230)
    def ra(s,seed=1,nen='#eceee6',xanh=('#6f8fc4','#17356f')):
        m=np.asarray(s.I.resize((s.w//2,s.h//2),Image.LANCZOS),np.float32)/255; n=fbm(m.shape,(10,20),seed,5); lo=nd.gaussian_filter(m,3.0); m=np.clip(m*(1+.55*n)+.22*np.clip(m-lo,0,1),0,1); m=np.maximum(m,nd.gaussian_filter(m,1.4)*.92)
        a=np.array(hexc(nen))*(1+.03*n[...,None]); l,d=np.array(hexc(xanh[0])),np.array(hexc(xanh[1])); c=l+(d-l)*np.clip(m*1.25-.2,0,1)[...,None]; t=np.clip(m*2.2,0,1)[...,None]; return np.clip(a*(1-t)+c*t,0,1)
def men_sen():
    s=Lam(1024,512); R=s.ring
    R(.012,235,16); R(.035,190,5); R(.052,190,3)
    for i in range(16): s.petal((i+.5)/16,.245,.175,.040,0,45,225,vein=True); s.petal(i/16,.245,.10,.026,0,130,225)
    R(.255,230,9); R(.275,190,4)
    for i in range(36):   # hoi van
        x=i/36; q=1/36; y0,y1=.292,.342; s.line([(x+.10*q,y1),(x+.10*q,y0),(x+.82*q,y0),(x+.82*q,y1-.012),(x+.34*q,y1-.012),(x+.34*q,y0+.016),(x+.60*q,y0+.016)],220,5)
    R(.358,190,4); R(.376,230,8)
    N=4; yc=.59; am=.085; P=[(t/200,yc+am*math.sin(2*math.pi*N*t/200)) for t in range(201)]; s.line(P,215,9)
    for k in range(N):
        for sg,ph in((1,.75),(-1,.25)):
            x=(k+ph)/N; y=yc+am*math.sin(2*math.pi*N*x); s.sen(x,y+(.075 if ph==.75 else .055),.150)
            for j,(dx,dy,a) in enumerate(((-.085,.10*sg,2.4),(.085,.10*sg,-2.4),(-.105,-.02*sg,1.1),(.105,-.02*sg,-1.1))):
                x2=x+dx; yb=yc+am*math.sin(2*math.pi*N*x2); s.petal(x2,yb,.105,.032,a+(math.pi if (sg>0)==(j<2) else 0),110,225,vein=True)
            for q in range(7):
                a=q/7*6.28; s.line([(x+.06+.010*math.cos(a)*(1-q/9),yc-sg*.13+.022*math.sin(a)*(1-q/9)),(x+.06+.010*math.cos(a+.9)*(1-(q+1)/9),yc-sg*.13+.022*math.sin(a+.9)*(1-(q+1)/9))],200,5)
    R(.795,230,8); R(.812,190,4)
    for i in range(20): s.petal((i+.5)/20,.965,.140,.046,0,40,225); s.petal((i+.5)/20,.965,.092,.024,0,150,225)
    R(.975,235,12); return s.ra(3)
def men_son_thuy():
    s=Lam(1024,512); R=s.ring; r=random.Random(4)
    R(.012,235,16); R(.04,190,4)
    for i in range(24): s.petal((i+.5)/24,.05,.075,.026,math.pi,70,220)
    for i in range(18): a=i/18; s.line([(a+.005,.20),(a+.028,.18),(a+.05,.20),(a+.028,.22),(a+.005,.20)],200,4)
    R(.155,200,4); R(.245,200,4); R(.265,235,9)
    for L,(yb,t,h,n) in enumerate(((.62,45,.22,5),(.68,85,.17,4),(.74,130,.12,6))):
        P=[(0,yb)]; pts=[(r.random(),r.uniform(.45,1),r.uniform(.05,.10)) for _ in range(n)]
        top=[min([yb]+[yb-h*q*max(0,1-abs(((x/240-c+.5)%1)-.5)/w)**.8 for c,q,w in pts]) for x in range(241)]
        s.poly([(0,yb+.02)]+[(x/240,y) for x,y in enumerate(top)]+[(1,yb+.02)],t); s.line([(x/240,y) for x,y in enumerate(top)],min(255,t+110),5)
    for i in range(26):
        x=r.random(); y=r.uniform(.77,.93); w=r.uniform(.02,.06); s.line([(x+w*k/8,y+.006*math.sin(k)) for k in range(9)],120,4)
    for bx,by,z in((.18,.83,1),(.62,.87,.8)):
        s.poly([(bx-.035*z,by),(bx+.035*z,by),(bx+.026*z,by+.030*z),(bx-.026*z,by+.030*z)],225); s.poly([(bx-.012*z,by-.01),(bx+.020*z,by-.01),(bx+.010*z,by-.15*z)],90,220,3)
    for tx in(.40,.90):   # khom tre
        for k in range(5):
            x=tx+(k-2)*.012; ln=[(x+.012*math.sin(q*.35)*(k-2)*.6,.80-q*.052) for q in range(9)]; s.line(ln,215,7)
            for q in range(3,9):
                for _ in range(3): s.petal(ln[q][0],ln[q][1],r.uniform(.055,.085),.011,r.uniform(1.0,2.4)*r.choice((-1,1)),200,230,w=2)
    for x,y in((.10,.36),(.13,.34),(.155,.37),(.70,.35),(.735,.37)): s.line([(x-.012,y-.012),(x,y),(x+.012,y-.012)],210,5)
    R(.955,200,4); R(.98,235,14); return s.ra(8)
TEN=['Truyện Kiều','Đại Việt sử kí toàn thư','Dư địa chí','Lục Vân Tiên','Chinh phụ ngâm','Vũ trung tùy bút','Gia Định thành thông chí','Phủ biên tạp lục','Ô châu cận lục','Lĩnh Nam chích quái','Hoàng Lê nhất thống chí','Quốc âm thi tập','Hồng Đức bản đồ','Đại Nam nhất thống chí','Truyền kì mạn lục','Hịch tướng sĩ','Bình Ngô đại cáo','Cung oán ngâm khúc','Việt điện u linh','Lịch triều hiến chương','Vân đài loại ngữ','Thiền uyển tập anh','An Nam chí lược','Kiến văn tiểu lục','Thượng kinh kí sự','Đại Việt sử lược','Binh thư yếu lược','Nam dược thần hiệu','Ức Trai thi tập','Toán pháp đại thành','Đại Việt thông sử','Gia huấn ca']
BIA=['#6e2a22','#25453b','#2b4058','#7a5326','#4d2a3a','#3c4a2a','#5c3a22','#1f3036','#8a3f2a','#3a3530','#56604a','#7d6a45']
def gay_sach(k,w=64,h=320):
    r=random.Random(k*7+3); c=BIA[(k*5+k//12)%len(BIA)]; W,H=w*2,h*2; I=Image.new('RGB',(W,H),c); d=ImageDraw.Draw(I); g=r.choice(['#d2a850','#c9a24a','#dcbf7a'])
    a=np.asarray(I,np.float32)/255; n=fbm((H,W),(20,5),k,5); a=a*(1+.30*n)[...,None]; I=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I)
    st=k%4
    for y in((.05,.95) if st!=2 else (.05,.075,.925,.95)): d.rectangle([0,y*H-3,W,y*H+3],fill=g)
    if st in(0,3):
        for y in(.18,.80): d.rectangle([0,y*H-6,W,y*H+6],fill=g); d.line([(0,y*H),(W,y*H)],fill=c,width=3)
    lb={0:'#1c1512',1:None,2:'#e6d8b4',3:'#5e1c18'}[st]; y0,y1=(.22,.76) if st in(0,3) else (.14,.80)
    if lb: d.rectangle([8,y0*H,W-8,y1*H],fill=lb,outline=g,width=3)
    tc='#3a2414' if lb=='#e6d8b4' else '#ecd08a'; L=int((y1-y0)*H)-22; f=46
    while FT(f).getlength(TEN[k])>L: f-=2
    t=Image.new('RGBA',(L+20,70),(0,0,0,0)); ImageDraw.Draw(t).text(((L+20)/2,35),TEN[k],font=FT(f),fill=tc,anchor='mm'); t=t.rotate(-90,expand=True); I.paste(t,(W//2-35,int(y0*H)+1),t)
    if st==1:
        for q in range(8): a0=q*math.pi/4; d.ellipse([W/2+15*math.cos(a0)-6,.875*H+15*math.sin(a0)-6,W/2+15*math.cos(a0)+6,.875*H+15*math.sin(a0)+6],fill=g)
    return I.resize((w,h),Image.LANCZOS)
def dong_ho(n=192):
    m=n*3; I=Image.new('RGB',(m,m),'#efe4c6'); d=ImageDraw.Draw(I); c=m/2; d.ellipse([4,4,m-4,m-4],outline='#b98a3c',width=22); d.ellipse([34,34,m-34,m-34],outline='#4a3520',width=4)
    for i in range(60): a=i*math.pi/30; r1=c-38; r0=r1-(16 if i%5==0 else 8); d.line([(c+r0*math.sin(a),c-r0*math.cos(a)),(c+r1*math.sin(a),c-r1*math.cos(a))],fill='#3a2818',width=5 if i%5==0 else 2)
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']): a=i*math.pi/6; d.text((c+(c-92)*math.sin(a),c-(c-92)*math.cos(a)),t,font=FT(44),fill='#3a2818',anchor='mm')
    for a,l,w in((math.radians(305),.40,14),(math.radians(60),.60,9)): d.line([(c-18*math.sin(a),c+18*math.cos(a)),(c+c*l*math.sin(a),c-c*l*math.cos(a))],fill='#1d140c',width=w)
    d.ellipse([c-14,c-14,c+14,c+14],fill='#b98a3c'); return I.resize((n,n),Image.LANCZOS)
def nui_non(n=192):
    """la non: tia la cu + vong nep"""
    y,x=np.mgrid[0:n,0:n]/n; f=fbm((n,n),(3,40),5,4); a=np.array(hexc('#d9c288'))*(.92+.22*f+.06*np.sin(x*2*np.pi*48))[...,None]; a*=(1-.30*np.clip(1-np.abs(((y*12)%1)-.5)*14,0,1))[...,None]; return np.clip(a,0,1)
if __name__=='__main__':
    A=np.ones((AH,AW,3),np.float32); A[0:512,0:1024]=men_sen(); A[0:512,1024:2048]=men_son_thuy()
    for k in range(32): A[512:832,k*64:(k+1)*64]=np.asarray(gay_sach(k),np.float32)/255
    T=Image.open(REPO+'/public/assets/materials/trong_than_mau.webp').convert('RGB'); print('than trong',T.size); A[832:1024,0:1024]=np.asarray(T.resize((1024,192),Image.LANCZOS),np.float32)/255
    A[832:1024,1024:1216]=np.asarray(dong_ho(),np.float32)/255; A[832:1024,1216:1408]=nui_non(); I=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)); I.save(WORK+'/do_vat.png'); I.save(REPO+'/public/assets/materials/do_vat.webp',quality=84,method=6); print(os.path.getsize(REPO+'/public/assets/materials/do_vat.webp')//1024,'KB')
