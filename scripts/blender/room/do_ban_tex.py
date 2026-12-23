"""do_ban_tex.py — tam ghep hoa van 1024x1024 cho do bay tren ban choi (do_ban.py). Ghi WORK/do_ban.png va materials/do_ban.webp"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from do_vat import *
S=1024
def men_tra():
    s=Lam(1024,256); R=s.ring; R(.02,235,14); R(.06,190,4)
    for i in range(30): s.petal((i+.5)/30,.20,.13,.040,0,60,220)
    R(.215,220,7); N=5; yc=.56; am=.10; P=[(t/200,yc+am*math.sin(2*math.pi*N*t/200)) for t in range(201)]; s.line(P,215,8)
    for k in range(N):
        for sg,ph in((1,.75),(-1,.25)):
            x=(k+ph)/N; y=yc+am*math.sin(2*math.pi*N*x); s.sen(x,y+.10,.22)
            for dx,a in((-.05,1.2),(.05,-1.2)): x2=x+dx; s.petal(x2,yc+am*math.sin(2*math.pi*N*x2),.17,.05,a+(math.pi if sg<0 else 0),120,225,vein=True)
    R(.86,220,7); R(.90,190,4)
    for i in range(40): s.petal((i+.5)/40,.985,.075,.030,0,120,220)
    return s.ra(5)
def giay_cu(n=512):
    m=Image.open(WORK+'/ve_ban_do.png').convert('RGB').resize((n-36,n-36),Image.LANCZOS); a=np.asarray(m,np.float32)/255; g=a.mean(-1,keepdims=True); a=(g+(a-g)*.45)*np.array([1.0,.93,.78]); B=np.ones((n,n,3),np.float32)*np.array(hexc('#dcc593')); B[18:-18,18:-18]=a
    f=fbm((n,n),(5,5),21,6); B*=(1+.20*f)[...,None]; y,x=np.mgrid[0:n,0:n]/n
    for c in(1/3,2/3):   # nep gap
        for u in(x,y): B*=(1-.16*np.exp(-((u-c)/.004)**2)+.10*np.exp(-((u-c-.008)/.004)**2))[...,None]
    v=np.minimum.reduce([x,y,1-x,1-y]); B*=(1-.45*np.exp(-v/.035))[...,None]; return np.clip(B,0,1)
def mat_la_ban(n=256):
    m=n*3; I=Image.new('RGB',(m,m),'#efe6cf'); d=ImageDraw.Draw(I); c=m/2
    for r,w,k in((c-8,14,'#8a6428'),(c-60,4,'#3a2818'),(c-120,3,'#3a2818')): d.ellipse([c-r,c-r,c+r,c+r],outline=k,width=w)
    for i in range(72): a=i*math.pi/36; r1=c-62; r0=r1-(34 if i%9==0 else 20 if i%3==0 else 12); d.line([(c+r0*math.sin(a),c-r0*math.cos(a)),(c+r1*math.sin(a),c-r1*math.cos(a))],fill='#3a2818',width=6 if i%9==0 else 3)
    for k in range(8):
        a=k*math.pi/4; l=c*(.62 if k%2==0 else .44); q=.36
        for sg,cl in((1,'#8a1f18' if k%2==0 else '#4a3520'),(-1,'#d9c694')): d.polygon([(c,c),(c+l*math.sin(a),c-l*math.cos(a)),(c+c*.16*math.sin(a+sg*q),c-c*.16*math.cos(a+sg*q))],fill=cl,outline='#3a2818')
    for i,t in enumerate(('B','Đ','N','T')): a=i*math.pi/2; d.text((c+(c-34)*0+math.sin(a)*(c-36),c-math.cos(a)*(c-36)),t,font=FT(50),fill='#8a1f18',anchor='mm')
    return np.asarray(I.resize((n,n),Image.LANCZOS),np.float32)/255
def trang(k,n=256):
    """hai trang so tay: nhat ki hanh trinh"""
    m=n*3; I=Image.new('RGB',(m,m),'#f1e7cc'); d=ImageDraw.Draw(I); ink='#2b3550'; F=FT(50,False,True); r=random.Random(k)
    for y in range(150,m-40,62): d.line([(50,y+30),(m-50,y+30)],fill='#cdbf9c',width=2)
    if k==0:
        d.text((m/2,78),'Nhật kí hành trình',font=FT(62,False,True),fill='#7a1d17',anchor='mm')
        for i,t in enumerate(['Hà Nội: sáng sớm','bên Hồ Gươm, sương','còn phủ Tháp Rùa.','Huế: cổng Ngọ Môn','lúc chiều vàng.','Hội An: đèn lồng','soi bóng sông Hoài.','Đất Mũi: chạm mốc','cực Nam Tổ quốc!']): d.text((60,180+i*62),t,font=F,fill=ink,anchor='ls')
    else:   # phac hoa nui va thuyen
        d.text((m/2,78),'Vịnh Hạ Long',font=FT(56,False,True),fill='#7a1d17',anchor='mm')
        for bx,h,w in((170,240,120),(330,330,130),(520,270,150),(640,180,90)):
            P=[(bx+w*(t/20*2-1),520-h*(1-abs(t/20*2-1)**2.6)*(1+.06*math.sin(t*2.1+bx))) for t in range(21)]; d.line(P,fill=ink,width=6,joint='curve')
            for q in range(5): x=bx-w*.4+q*w*.2; d.line([(x,520-h*.55),(x+8,520-h*.12)],fill='#7a83a0',width=3)
        for y in(540,575,612): d.line([(60+10*i,y+7*math.sin(i*.9)) for i in range(66)],fill='#6f86a8',width=4)
        d.polygon([(280,600),(480,600),(450,640),(310,640)],fill='#7a3a1e',outline=ink); 
        for x0,h in((320,110),(375,160),(430,110)): d.polygon([(x0-24,592),(x0+26,592),(x0+20,592-h),(x0-10,592-h-14)],fill='#c2573a',outline=ink)
        d.text((60,m-40),'Một chiếc thuyền buồm đỏ!',font=FT(44,False,True),fill=ink,anchor='ls')
    a=np.asarray(I.resize((n,n),Image.LANCZOS),np.float32)/255; return np.clip(a*(1+.05*fbm((n,n),(5,5),k+3,5))[...,None],0,1)
def bia_sach(k,w=192,h=256):
    c=['#6e2a22','#25453b'][k]; m=3; I=Image.new('RGB',(w*m,h*m),c); a=np.asarray(I,np.float32)/255*(1+.28*fbm((h*m,w*m),(12,9),k+40,5))[...,None]; I=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I); g='#d6ad55'; W,H=w*m,h*m
    d.rectangle([26,26,W-26,H-26],outline=g,width=7); d.rectangle([44,44,W-44,H-44],outline=g,width=2)
    d.multiline_text((W/2,H*.24),['TRUYỆN\nKIỀU','DƯ ĐỊA\nCHÍ'][k],font=FT(84),fill=g,anchor='mm',align='center'); d.text((W/2,H*.84),['Nguyễn Du','Nguyễn Trãi'][k],font=FT(44,False,True),fill=g,anchor='mm')
    cx,cy=W/2,H*.56
    for q in range(14): t=q*2*math.pi/14; d.polygon([(cx+28*math.cos(t-.2),cy+28*math.sin(t-.2)),(cx+92*math.cos(t),cy+92*math.sin(t)),(cx+28*math.cos(t+.2),cy+28*math.sin(t+.2))],fill=g)
    for r in(108,120): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=g,width=4)
    return np.asarray(I.resize((w,h),Image.LANCZOS),np.float32)/255
def tre(w=128,h=256):
    y,x=np.mgrid[0:h,0:w]; f=fbm((h,w),(2,24),8,5); a=np.array(hexc('#b98d4a'))*(1+.28*f)[...,None]; t=(y/h*1.0)%1
    for c in(.08,.62): a*=(1-.45*np.exp(-((t-c)/.012)**2)+.22*np.exp(-((t-c-.03)/.014)**2))[...,None]
    return np.clip(a,0,1)
if __name__=='__main__':
    A=np.ones((S,S,3),np.float32); A[0:256]=men_tra(); A[256:768,0:512]=giay_cu(); A[256:512,512:768]=mat_la_ban(); g=Image.open(REPO+'/public/assets/materials/go_min_mau.webp').convert('RGB').resize((256,256),Image.LANCZOS); A[256:512,768:1024]=np.asarray(g,np.float32)/255
    A[512:768,512:768]=trang(0); A[512:768,768:1024]=trang(1); A[768:1024,0:192]=bia_sach(0); A[768:1024,192:384]=bia_sach(1)
    for i,k in enumerate((0,2,8,23)): A[768:1024,384+i*48:432+i*48]=np.asarray(gay_sach(k).resize((48,256),Image.LANCZOS),np.float32)/255
    A[768:1024,576:704]=tre()
    yy,xx=np.mgrid[0:256,0:96]/255.; p=np.array(hexc('#f7d3dc'))*(1-yy[...,None])+np.array(hexc('#d9427e'))*yy[...,None]; A[768:1024,704:800]=np.clip(p[::-1]*(1-.10*np.abs(np.sin(xx*96*.35)))[...,None],0,1)
    I=Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)); I.save(WORK+'/do_ban.png'); q=REPO+'/public/assets/materials/do_ban.webp'; I.save(q,quality=82,method=6); print(os.path.getsize(q)//1024,'KB')
