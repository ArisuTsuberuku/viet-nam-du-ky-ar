"""dung.py: ghép khung hình, phụ đề, giao diện và tiếng thành phim giới thiệu.

  python3 dung.py --tieng tieng.wav            dựng đường tiếng
  python3 dung.py hinh.mp4 [từ giây] [đến giây]  dựng hình (biến CRF: nhỏ thì nét, tệp to)
  python3 dung.py --khung thu 3.5 12 40         xem thử vài thời điểm, ra thu_3.5.jpg...
  python3 dung.py --phim hinh.mp4 tieng.wav phim.mp4   gộp hình với tiếng
"""
import sys,os,json,subprocess,glob,tempfile,wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
REPO=Path(__file__).resolve().parents[2];DIR=os.environ.get('PHIM_DIR',os.path.join(tempfile.gettempdir(),'phim'))
F=30;W,H=1920,1080;D=DIR+'/f/'
FT={w:f'{DIR}/font/ttf/bvp-{w}.ttf' for w in(500,700,800)}
ft=lambda w,s:ImageFont.truetype(FT[w],s)
DANH=[('Tháp Rùa, cầu Thê Húc','Hà Nội'),('Thác Bản Giốc','Cao Bằng'),('Vịnh Hạ Long','Quảng Ninh'),('Ngọ Môn','Huế'),('Phố cổ Hội An','Đà Nẵng'),('Tháp Bà Ponagar','Khánh Hòa'),('Chợ Bến Thành','TP. Hồ Chí Minh'),('Chùa Dơi','Cần Thơ')]
# (cảnh, giây)
PHIM=[('mo',6),('ban',6),('nguoi',3),('bo12',6),('tau',3),('thuyen',3),('quay',6),('mua',9)]+[(f'd{i}',1.5) for i in range(8)]+[('bao',3),('dem',3),('the',3),('hoi',3),('ar',3),('ket',8)]
T0={};t=0
for n,s in PHIM:T0[n]=t;t+=s
DAI=t
# phụ đề: (bắt đầu, kết thúc, chữ lớn, chữ nhỏ)
PD=[(T0['ban']+.3,T0['ban']+5.8,'34 tỉnh, thành phố trên một bàn cờ',''),
 (T0['nguoi']+.2,T0['nguoi']+2.9,'Mỗi người chơi là một nhân vật',''),
 (T0['bo12']+.2,T0['bo12']+5.8,'12 nhân vật để chọn','trong đó có 8 nhân vật lịch sử'),
 (T0['tau']+.2,T0['tau']+2.9,'Đi xa thì lên tàu hoả',''),
 (T0['thuyen']+.2,T0['thuyen']+2.9,'Qua miền sông nước thì đi thuyền',''),
 (T0['quay']+.3,T0['quay']+5.8,'Quay trống đồng, thả bi để biết số bước đi',''),
 (T0['mua']+.2,T0['mua']+2.9,'Trả Xu để mua tỉnh',''),
 (T0['mua']+3.1,T0['mua']+5.9,'Mảnh đất nhô lên trên bản đồ',''),
 (T0['mua']+6.1,T0['mua']+8.9,'Rồi xây danh thắng của tỉnh đó','')]
PD+=[(T0[f'd{i}']+.05,T0[f'd{i}']+1.48,a,b) for i,(a,b) in enumerate(DANH)]
PD+=[(T0['bao']+.2,T0['bao']+2.9,'Thời tiết đổi theo tháng và vùng miền',''),
 (T0['dem']+.2,T0['dem']+2.9,'Ngày chuyển dần sang đêm',''),
 (T0['the']+.2,T0['the']+2.9,'Bấm vào tỉnh để xem và xoay danh thắng',''),
 (T0['hoi']+.2,T0['hoi']+2.9,'Học mà chơi: trả lời câu hỏi để giành đất','Bộ câu hỏi đang chờ giáo viên Lịch sử – Địa lí duyệt'),
 (T0['ar']+.2,T0['ar']+2.9,'In bàn cờ ra giấy, quét bằng điện thoại để xem 3D','Hình chạy thử với máy ảnh giả lập')]
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
def chu(big,small):
    # dải nền tối bo tròn để chữ đọc rõ trên mọi cảnh
    f=ft(700,54);g=ft(500,31);d0=ImageDraw.Draw(Image.new('L',(8,8)));w1=d0.textlength(big,font=f);w2=d0.textlength(small,font=g) if small else 0
    w=max(w1,w2)+112;h=150 if small else 104;x=(W-w)/2;y=H-54-h
    k=Image.new('L',(W,H),0);ImageDraw.Draw(k).rounded_rectangle((x,y+6,x+w,y+h+6),h/2 if not small else 52,fill=120);k=k.filter(ImageFilter.GaussianBlur(14))
    im=Image.new('RGBA',(W,H),(10,4,2,0));im.putalpha(k);t=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(t)
    d.rounded_rectangle((x,y,x+w,y+h),h/2 if not small else 52,fill=(38,18,10,226),outline=(255,206,110,90),width=2)
    d.text(((W-w1)/2,y+(14 if small else 16)),big,font=f,fill=(255,246,226,255))
    if small:d.text(((W-w2)/2,y+90),small,font=g,fill=(250,206,120,255))
    return Image.alpha_composite(im,t)
def tieu_de(kt=False):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    b=json.load(open(REPO/'data/brand.json',encoding='utf-8'))
    cy=290 if kt else 150
    f=ft(800,132);s=b['name'].upper();w=d.textlength(s,font=f)
    lop=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(lop).ellipse((W/2-1000,cy-(250 if kt else 330),W/2+1000,cy+(350 if kt else 150)),fill=(20,9,5,205));im=Image.alpha_composite(im,lop.filter(ImageFilter.GaussianBlur(120)));d=ImageDraw.Draw(im)
    bong=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(bong).text(((W-w)/2,cy-90+6),s,font=f,fill=(10,4,2,230));im=Image.alpha_composite(im,bong.filter(ImageFilter.GaussianBlur(7)));d=ImageDraw.Draw(im)
    d.text(((W-w)/2,cy-90),s,font=f,fill=(255,214,112,255))
    f=ft(500,46);s=b['tagline'];w2=d.textlength(s,font=f);d.text(((W-w2)/2,cy+82),s,font=f,fill=(255,246,226,255))
    d.line((W/2-150,cy+66,W/2+150,cy+66),fill=(255,214,112,200),width=3)
    if kt:
        f=ft(700,48);s='vietnamduky.vercel.app';w=d.textlength(s,font=f);x=(W-w)/2;y=cy+196
        d.rounded_rectangle((x-44,y-14,x+w+44,y+74),44,fill=(255,196,72,255));d.text((x,y),s,font=f,fill=(58,24,10,255))
        f=ft(500,34);s='Chơi ngay trên trình duyệt: máy tính, máy tính bảng, điện thoại';w=d.textlength(s,font=f);d.text(((W-w)/2,y+102),s,font=f,fill=(255,246,226,255))
    return im
def bo_goc(im,r):
    im=im.convert('RGBA');m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255);im.putalpha(m.resize(im.size,Image.LANCZOS));return im
def dat(nen,im,cx,cy,k=1,a=1,bong=True):
    if k!=1:im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    if a<1:
        im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    x,y=round(cx-im.width/2),round(cy-im.height/2)
    if bong:
        s=Image.new('L',(im.width//4+60,im.height//4+60),0);s.paste(im.getchannel('A').resize((im.width//4,im.height//4)),(30,30));s=s.filter(ImageFilter.GaussianBlur(9)).resize((im.width+240,im.height+240)).point(lambda v:int(v*.62))
        nen.paste((8,3,1),(x-120,y-100),s)
    nen.paste(im,(x,y),im)
C={}
def nen_mo():
    if 'nen' not in C:
        im=Image.open(D+'ban/00150.jpg' if os.path.exists(D+'ban/00150.jpg') else sorted(glob.glob(D+'ban/*.jpg'))[-2]).convert('RGB').resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC);C['nen']=Image.blend(im,Image.new('RGB',(W,H),(34,16,9)),.52)
    return C['nen'].copy()
def the(t):
    n=nen_mo();fs=C.setdefault('x',sorted(glob.glob(DIR+'/gd/x*.png')));i=min(len(fs)-1,int(t*F))
    im=bo_goc(Image.open(fs[i]),34);im=im.resize((round(im.width*850/im.height),850),Image.LANCZOS);e=ease(t/.45)
    dat(n,im,W/2,455+(1-e)*60,.94+.06*e+.006*t,max(.01,e));return n
def hoi(t):
    n=nen_mo();fs=C.setdefault('h',[bo_goc(Image.open(f),40) for f in sorted(glob.glob(DIR+'/gd2/h_*.png'))])
    chon=[fs[0],fs[1] if len(fs)<3 else fs[2],fs[-1]]
    for j,im in enumerate(chon):
        e=ease((t-.12-j*.42)/.4)
        if e>0:dat(n,im,W/2+(j-1)*610,440+(1-e)*90,min(560/im.width,830/im.height),e)
    return n
def ar(t):
    n=nen_mo()
    if 'ar' not in C:
        a=Image.open(DIR+'/gd/ban_in.png').convert('RGB');b=Image.open(DIR+'/gd/ar.png').convert('RGB')
        a=a.resize((round(a.width*860/a.height),860),Image.LANCZOS);C['ar']=(bo_goc(a,10),bo_goc(b.crop((260,95,1160,720)).resize((1080,750),Image.LANCZOS),40))
    a,b=C['ar'];e=ease(t/.45);dat(n,a.rotate(2.2*e,expand=True,resample=Image.BICUBIC),430,452+(1-e)*80,1,max(.01,e));e=ease((t-.5)/.45)
    if e>0:dat(n,b,1290,452+(1-e)*80,.97+.012*t,e)
    return n
def canh(n,t):
    if n=='the':return the(t)
    if n=='hoi':return hoi(t)
    if n=='ar':return ar(t)
    k=min(int(round(t*F)),len(C.setdefault('n_'+n,sorted(glob.glob(D+n+'/*.jpg'))))-1)
    im=Image.open(C['n_'+n][k]).convert('RGB')
    # cảnh cuối: máy đã dừng, chỉ phóng vào rất chậm để hình không đứng im dưới thẻ tên
    if n=='ket' and t>6-1/F:
        z=max(0,t-6)*.006;im=im.resize((W,H),Image.BICUBIC,(W*z,H*z,W*(1-z),H*(1-z)))
    return im
def khung(i):
    t=i/F
    for j,(n,s) in enumerate(PHIM):
        if t<T0[n]+s-1e-6:break
    im=canh(n,t-T0[n])
    # nối mờ 8 khung ở chỗ đổi mạch
    if n in('ban','bao','dem','the','ar','ket','quay','bo12') and t-T0[n]<8/F and j>0:
        p,ps=PHIM[j-1];u=(t-T0[n])*F/8;im=Image.blend(canh(p,ps-1/F),im,ease(u))
    im=im.convert('RGBA')
    for q,(a,b,x,y) in enumerate(PD):
        if a<=t<b:
            nhanh=.12 if b-a<1.6 else .3;al=min(ease((t-a)/nhanh),ease((b-t)/nhanh))
            o=C.setdefault(('p',q),None) or C.__setitem__(('p',q),chu(x,y)) or C[('p',q)]
            if al<1:o=o.copy();o.putalpha(o.getchannel('A').point(lambda v:int(v*al)))
            im=Image.alpha_composite(im,o)
    for kt,a,b in((False,3.3,6.1),(True,T0['ket']+2.6,DAI+1)):
        if a<=t<b:
            al=min(ease((t-a)/.7),ease((b-t)/.35));o=C.setdefault(('t',kt),None) or C.__setitem__(('t',kt),tieu_de(kt)) or C[('t',kt)]
            if al<1:o=o.copy();o.putalpha(o.getchannel('A').point(lambda v:int(v*al)))
            im=Image.alpha_composite(im,o)
    im=im.convert('RGB')
    g=min(ease(t/.5),ease((DAI-t)/.9))
    return Image.blend(Image.new('RGB',(W,H),(0,0,0)),im,g) if g<1 else im
def tieng(ra):
    R=44100;S=str(REPO/'public/assets/audio')+'/'
    def doc(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+f,'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    j=json.load(open(S+'am_thanh.json'));hu=doc('hieu_ung.mp3')
    # tệp có một xung mốc ở đầu: tìm nó để bù độ trễ mã hoá, như audioBank.js
    moc=np.argmax(np.abs(hu[:int(.4*R),0])>.25)/R-j['mark'];out=np.zeros((int((DAI+.5)*R),2),np.float32)
    ng=doc('nhac_ngay.mp3')
    def mix(a,t,g):
        i=int(t*R);
        if i<0:a=a[-i:];i=0
        a=a[:max(0,len(out)-i)];out[i:i+len(a)]+=a*g
    ld=int((j['music']['nhac_ngay']['lead'])*R);vong=ng[ld:ld+60*R]
    nh=np.concatenate([vong,vong[:12*R]]);nh=nh[:int((DAI-5.2)*R)].copy();n=int(.9*R);nh[:n]*=np.linspace(0,1,n)[:,None];n=int(3.0*R);nh[-n:]*=(np.linspace(1,0,n)**1.4)[:,None];mix(nh,5.2,.55)
    def sfx(ten,t,g=1,rate=1.):
        s,d=j['sfx'][ten];a=hu[int((s+moc)*R):int((s+d+moc)*R)]
        if abs(rate-1)>1e-3:
            x=np.arange(0,len(a)-1,rate);a=np.stack([np.interp(x,np.arange(len(a)),a[:,c]) for c in(0,1)],1).astype(np.float32)
        mix(a,t,g*.8)
    sfx('mo_man',0.15,1.0)
    for n,s in PHIM:
        f=f'{DIR}/snd_{n}.json'
        if os.path.exists(f):
            last={}
            for t,ten,o,k in json.load(open(f)):
                if t-last.get(ten,-9)<max(o.get('gap',0),.02):continue
                last[ten]=t;sfx(ten,T0[n]+t+o.get('delay',0),o.get('gain',1),o.get('rate',1))
    sfx('tau_coi',T0['tau']+.1,.8);sfx('nuoc',T0['thuyen']+.1,.9);sfx('nuoc',T0['thuyen']+1.5,.6)
    for i in range(8):sfx(f'buoc{i%7}',T0[f'd{i}'],.95)
    sfx('bao',T0['bao']+.1,.55);sfx('den_luot',T0['the']+.1,.6);sfx('lat_the',T0['hoi']+.1,.7);sfx('lat_the',T0['hoi']+.55,.6);sfx('lat_the',T0['hoi']+.97,.6);sfx('xu_vao',T0['hoi']+1.5,.6);sfx('lat_the',T0['ar']+.1,.7);sfx('qua_khoi_hanh',T0['ket']+2.6,.7)
    p=np.abs(out).max();print('đỉnh',p);out*=min(1,.9/p)
    w=wave.open(ra,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
if __name__=='__main__':
    a=sys.argv
    if a[1]=='--khung':
        for i in a[3:]:khung(int(float(i)*F)).save(f'{a[2]}_{i}.jpg',quality=90)
        sys.exit()
    if a[1]=='--tieng':tieng(a[2]);sys.exit()
    if a[1]=='--phim':
        # độ to theo chuẩn nền tảng video: -15 LUFS, đỉnh không quá -1,5 dB
        subprocess.run(['ffmpeg','-y','-v','error','-i',a[2],'-i',a[3],'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',a[4]],check=True);sys.exit()
    ra=a[1];t0=float(a[2]) if len(a)>2 else 0;t1=float(a[3]) if len(a)>3 else DAI
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF','20'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',ra],stdin=subprocess.PIPE)
    for i in range(int(t0*F),int(round(t1*F))):p.stdin.write(khung(i).tobytes())
    p.stdin.close();p.wait();print('XONG',ra,DAI)
