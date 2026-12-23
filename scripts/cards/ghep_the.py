"""Ghep hinh the choi 960x540 (buu thiep) tu anh chup khoi 3D + so lieu data/board_graph.json.
python scripts/cards/ghep_the.py --anh <thu muc anh cua chup_khoi.py> [--chi ha_noi,hue]"""
import sys,os,json,math,textwrap
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter,ImageChops
import numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); a=sys.argv; ANH=a[a.index('--anh')+1]; CHI=a[a.index('--chi')+1].split(',') if '--chi' in a else None
OUT=a[a.index('--out')+1] if '--out' in a else f'{R}/public/assets/cards'; TH=a[a.index('--thumb')+1] if '--thumb' in a else f'{R}/public/assets/landmark_thumbs'; os.makedirs(OUT,exist_ok=True); os.makedirs(TH,exist_ok=True)
B=json.load(open(f'{R}/data/board_graph.json',encoding='utf-8')); E=B['meta']['economy']; CL=B['meta']['clusters']; W,H=1920,1080; X0=800
F=lambda k,z:ImageFont.truetype(f'{R}/art/fonts/BeVietnamPro-{k}.ttf',z)
INK=(52,38,28); MO=(120,98,78); GIAY=(251,245,232); MIEN={'bac':'Miền Bắc','trung':'Miền Trung','nam':'Miền Nam'}; MM={'bac':'#c9871f','trung':'#cf5f45','nam':'#2f94ad'}
hx=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5)); tr=lambda c,d,k:tuple(round(x*(1-k)+y*k) for x,y in zip(c,d))
def dam(c,k=4.6):       # ha do sang den khi chu trang / giay kem doc duoc
    L=lambda c:sum(w*((v/255/12.92) if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),c))
    while (L(GIAY)+.05)/(L(c)+.05)<k: c=tuple(round(v*.94) for v in c)
    return c
def ngang(im):                                                     # tranh 16:9: giu tron vat, noi dai mau nen hai ben
    im=im.crop((0,40,1120,1040)).resize((403,360),Image.LANCZOS); r=Image.new('RGB',(640,360)); x=(640-403)//2
    r.paste(im.crop((0,0,1,360)).resize((x,360)),(0,0)); r.paste(im.crop((402,0,403,360)).resize((640-403-x,360)),(x+403,0)); r.paste(im,(x,0)); return r
def anh(ten):
    im=Image.open(f'{ANH}/{ten}.png').convert('RGB'); x=np.asarray(im).astype(float)/255; x=np.clip((x-.02)*1.13,0,1)**.92; im=Image.fromarray((x*255).astype('uint8')); return ImageEnhance.Color(im).enhance(1.16)
def dong(d,t,f,w,n=9):
    L=[]; cur=''
    for tu in t.split(' '):
        if d.textlength((cur+' '+tu).strip(),font=f)>w and cur: L.append(cur); cur=tu
        else: cur=(cur+' '+tu).strip()
    L.append(cur); return L[:n]
def can(d,t,f,w):     # ngat hai dong can nhau thay vi de roi mot chu
    T=t.split(' '); C=[(max(d.textlength(' '.join(q),font=f) for q in(T[:i],T[i:])),-i) for i in range(1,len(T))]; m,i=min(C); return [' '.join(T[:-i]),' '.join(T[-i:])] if m<=w else dong(d,t,f,w,3)
def vua(d,t,k,z,w,zmin=30):
    while z>zmin and d.textlength(t,font=F(k,z))>w: z-=2
    return F(k,z)
def bo(im,r): m=Image.new('L',(im.width*2,im.height*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255); return m.resize(im.size)
def khung(n,mau,hero):
    im=Image.new('RGB',(W,H),GIAY); h=anh(hero); im.paste(h.resize((1120,1080)),(X0,0))
    rng=np.random.default_rng(7); g=rng.normal(0,1.6,(H,X0,1)); p=np.asarray(im.crop((0,0,X0,H))).astype(float)+g; im.paste(Image.fromarray(np.clip(p,0,255).astype('uint8')),(0,0))
    s=Image.new('L',(W,H),0); ImageDraw.Draw(s).rectangle((0,0,X0+4,H),fill=110); s=s.filter(ImageFilter.GaussianBlur(16)); ImageDraw.Draw(s).rectangle((0,0,X0-1,H),fill=0); im.paste((40,26,16),(0,0,W,H),s)
    d=ImageDraw.Draw(im); d.rectangle((0,0,27,H),fill=mau); d.rectangle((X0-6,0,X0-1,H),fill=mau); return im,d
def dau(im,mau,so):        # dau buu dien
    k=2; q=Image.new('RGBA',(230*k,230*k),(0,0,0,0)); d=ImageDraw.Draw(q); c=115*k; ink=(*tr(mau,(60,30,20),.45),190)
    d.ellipse((6*k,6*k,224*k,224*k),outline=ink,width=5*k); d.ellipse((44*k,44*k,186*k,186*k),outline=ink,width=3*k)
    f=F('Bold',21*k); t='VIỆT NAM DU KÝ'; tot=sum(d.textlength(x,font=f)+3*k for x in t); r=93*k; an=-tot/r/2
    def vong(t,an,dao):
        for x in t:
            w=d.textlength(x,font=f)+3*k; an+=w/2/r; g=Image.new('RGBA',(60*k,60*k),(0,0,0,0)); ImageDraw.Draw(g).text((30*k,30*k),x,font=f,fill=ink,anchor='mm'); g=g.rotate(-math.degrees(an) if not dao else math.degrees(an)); s=1 if not dao else -1; q.alpha_composite(g,(int(c+r*math.sin(an)-30*k),int(c-s*r*math.cos(an)-30*k))); an+=w/2/r
    vong(t,an,False); t2='34 TỈNH THÀNH'; tot=sum(d.textlength(x,font=f)+3*k for x in t2); vong(t2,-tot/r/2,True)
    d.text((c,c-18*k),'Ô SỐ',font=F('SemiBold',20*k),fill=ink,anchor='mm'); d.text((c,c+16*k),str(so),font=F('ExtraBold',46*k),fill=ink,anchor='mm'); q=q.resize((230,230)).rotate(9,resample=Image.BICUBIC); v=np.asarray(im.crop((W-262,26,W-32,256)).convert('L')).astype(float); im.paste(q,(W-262 if np.ptp(np.percentile(v,(1,99)))<34 else X0+34,26),q)
def chu_thich(im,t1,t2):    # ten cong trinh in thang tren phong nen, nen sang dan de chu ro
    nen=np.asarray(im.crop((X0+30,H-60,W-30,H-10))).reshape(-1,3).mean(0); nen=tuple(int(v) for v in np.clip(nen*1.06+6,0,255)); g=Image.new('L',(1,H),0); [g.putpixel((0,y),int(235*min(1,max(0,(y-(H-215))/90)))) for y in range(H)]; g=np.asarray(g.resize((W-X0,H))).astype(float)*np.clip(np.arange(W-X0)/46,0,1)[None]; im.paste(nen,(X0,0,W,H),Image.fromarray(g.astype('uint8')))
    d=ImageDraw.Draw(im); f=F('Bold',42); L=dong(d,t1,f,W-X0-110,2); y=H-40-(40 if t2 else 0)-52*len(L)
    for l in L: d.text((X0+52,y),l,font=f,fill=INK); y+=52
    if t2: d.text((X0+52,y+4),t2,font=F('Medium',29),fill=(96,76,58))
def trong_dong(im,mau,cx,cy,R):    # hoa van mat trong chim duoi nen giay
    k=2; q=Image.new('L',(R*2*k,R*2*k),0); d=ImageDraw.Draw(q); c=R*k
    for r,w in((.98,.012),(.93,.006),(.78,.006),(.74,.012),(.55,.006),(.51,.010),(.30,.008)): d.ellipse((c-c*r,c-c*r,c+c*r,c+c*r),outline=255,width=max(2,int(c*w)))
    for i in range(14):
        a=i*2*math.pi/14; p=lambda r,t:(c+c*r*math.sin(t),c-c*r*math.cos(t)); d.polygon([p(.28,a),p(.09,a+.224),p(0,a),p(.09,a-.224)],fill=255)
    for i in range(40): a=i*2*math.pi/40; d.ellipse((c+c*.855*math.sin(a)-c*.03,c-c*.855*math.cos(a)-c*.03,c+c*.855*math.sin(a)+c*.03,c-c*.855*math.cos(a)+c*.03),outline=255,width=int(c*.008)); 
    for i in range(18):        # chim Lac cach dieu
        a=i*2*math.pi/18; p=lambda r,t:(c+c*r*math.sin(a+t),c-c*r*math.cos(a+t)); d.polygon([p(.645,-.13),p(.665,-.03),p(.72,.0),p(.665,.03),p(.655,.10),p(.63,.13),p(.625,.04),p(.60,-.05)],fill=255)
    q=q.resize((R*2,R*2),Image.LANCZOS).point(lambda v:int(v*.20)); vung=Image.new('L',(W,H),0); vung.paste(q,(cx-R,cy-R)); ImageDraw.Draw(vung).rectangle((X0-7,0,W,H),fill=0); ImageDraw.Draw(vung).rectangle((0,0,27,H),fill=0); im.paste(mau,(0,0,W,H),vung)
def tieu_de(d,mau,nho,ten,y=52):
    d.text((72,y),nho,font=vua(d,nho,'SemiBold',31,X0-130,24),fill=dam(mau)); y+=46; f=vua(d,ten,'ExtraBold',88,X0-130,62)
    L=[ten] if d.textlength(ten,font=f)<=X0-130 else can(d,ten,f,X0-130)
    for l in L: d.text((72,y),l,font=f,fill=INK); y+=round(f.size*1.16)
    return y
def tinh(n):
    mau=hx(CL[n['cluster']]['color']); st=n['stages']; im,d=khung(n,mau,st[2]['modelKey']+'_h'); y=tieu_de(d,mau,f"{n['clusterName']} · {MIEN[n['region']]}",n['name'])+16
    d.rounded_rectangle((72,y,X0-54,y+92),20,fill=dam(mau)); d.text((98,y+46),'Giá đất',font=F('Medium',31),fill=GIAY,anchor='lm'); d.text((222,y+46),f"{n['price']} Xu",font=F('ExtraBold',42),fill=GIAY,anchor='lm'); t=f"{n['baseToll']} Xu"; d.text((X0-80,y+46),t,font=F('ExtraBold',42),fill=GIAY,anchor='rm'); d.text((X0-94-d.textlength(t,font=F('ExtraBold',42)),y+46),'Thu',font=F('Medium',31),fill=GIAY,anchor='rm'); y+=112
    y1=H-150; h=(y1-y)//3
    for i,s in enumerate(st):
        t=anh(s['modelKey']); th=h-20; tw=round(th*4/3); tw=min(tw,190); th=round(tw*.75); t=t.resize((tw,th),Image.LANCZOS); yy=y+i*h; im.paste(t,(72,yy+(h-th)//2),bo(t,14))
        x=72+tw+24; ww=X0-54-x; f=F('Bold',30); L=dong(d,s['title'],f,ww,2)
        if len(dong(d,s['title'],f,ww))>2: f=F('Bold',26); L=dong(d,s['title'],f,ww,2)
        if len(dong(d,s['title'],f,ww))>2: f=F('Bold',23); L=dong(d,s['title'],f,ww,3)
        lh=round(f.size*1.22); hh=lh*len(L)+42; u=yy+(h-hh)//2
        for l in L: d.text((x,u),l,font=f,fill=INK); u+=lh
        d.text((x,u+6),f"Xây {s['upgradeCost']}",font=F('Medium',27),fill=MO); g=f"Thu {s['toll']} Xu"; d.text((X0-54,u+4),g,font=F('Bold',30),fill=dam(mau),anchor='ra')
        if i<2: d.line((72,yy+h,X0-54,yy+h),fill=tr(GIAY,mau,.35),width=2)
    d.line((72,y1+8,X0-54,y1+8),fill=tr(GIAY,mau,.8),width=4); f=F('Medium',25); c=round(n['price']*E['mortgageRatio']); q=f"{E['fullClusterRentMultiplier']:g}".replace('.',',')
    d.text((72,y1+24),f"Đủ cụm {CL[n['cluster']]['size']} tỉnh: đất thu gấp 2, công trình gấp {q}",font=vua(d,f"Đủ cụm {CL[n['cluster']]['size']} tỉnh: đất thu gấp 2, công trình gấp {q}",'Medium',26,X0-126,20),fill=MO); d.text((72,y1+66),f"Cầm cố nhận {c} Xu, chuộc lại {round(c*(1+E['unmortgageInterestRate'])+1e-9)} Xu",font=F('Medium',26),fill=MO)
    chu_thich(im,st[2]['title'],st[2]['category']); dau(im,mau,n['boardIndex']); return im
T=E['airportTolls']; C4=E['extremePointRollMultiplierPerOwned']
def bang(L): return [('bang',L)]
ND={
 'airport':lambda n:(f"Sân bay · {MIEN[n['region']]}",[('gia',n['price'])]+bang([(f'Có {i} sân bay',f'Thu {T[i]} Xu') for i in(1,2,3,4)])+[('chu','Sân bay đã có chủ thì ai dừng ở đây cũng mua vé bay được. Chủ sân bay chỉ trả nửa giá vé.')]),
 'extreme_point':lambda n:(f"Điểm cực · {MIEN[n['region']]}",[('gia',n['price'])]+bang([(f'Có {i} điểm cực',f'Thu {C4*i} Xu × số bước') for i in(1,2,3,4)])+[('chu','Mỗi điểm cực cộng thêm '+str(E['extremePointPassGoBonus'])+' Xu lương khi qua Khởi Hành. Giữ đủ bốn điểm cực là thắng ván.')])}
def dac_biet(n):
    mau=hx(MM.get(n['region'],'#c9871f')); im,d=khung(n,mau,n['id']+'_h'); k=n['type']; trong_dong(im,mau,400,H-190 if k not in ND else H-20,330 if k not in ND else 250); nho,muc=ND[k](n) if k in ND else (KH[k][0],[('lon',KH[k][1](n))]+[('chu',KH[k][2](n))]); y=tieu_de(d,mau,nho,n['name'].split(' (')[0].replace('Sân Bay Quốc Tế ','').split(' — ')[0].replace('Thẻ Hành Trình','Thẻ\u00a0Hành\u00a0Trình').replace('Thẻ Lễ Hội','Thẻ\u00a0Lễ\u00a0Hội'))+24
    for m,v in muc:
        if m=='gia': d.rounded_rectangle((72,y,X0-54,y+92),20,fill=dam(mau)); d.text((98,y+46),'Giá mua',font=F('Medium',31),fill=GIAY,anchor='lm'); d.text((X0-80,y+46),f'{v} Xu',font=F('ExtraBold',42),fill=GIAY,anchor='rm'); y+=122
        if m=='bang':
            for i,(p,q) in enumerate(v):
                d.text((72,y+38),p,font=F('Medium',33),fill=INK,anchor='lm'); d.text((X0-54,y+38),q,font=F('Bold',35),fill=dam(mau),anchor='rm'); y+=76; d.line((72,y,X0-54,y),fill=tr(GIAY,mau,.35),width=2)
            y+=30
        if m=='lon':
            f=vua(d,v,'ExtraBold',60,X0-190,40); d.rounded_rectangle((72,y,X0-54,y+130),24,fill=dam(mau)); d.text(((72+X0-54)/2,y+65),v,font=f,fill=GIAY,anchor='mm'); y+=168
        if m=='chu':
            for l in dong(d,v,F('Medium',34),X0-130): d.text((72,y),l,font=F('Medium',34),fill=INK); y+=50
    dau(im,mau,n['boardIndex']); return im
KH={'go':('Ô xuất phát',lambda n:f"Nhận {E['passGoSalary']} Xu",lambda n:'Mỗi lần đi qua hoặc dừng ở cột mốc Km\u00a00, bạn nhận lương hành trình và được một quyền đầu tư từ xa.'),
 'chest':('Rương lễ hội',lambda n:'Rút 1 thẻ Lễ Hội',lambda n:{'khi_van_nam':'Rương lễ hội miền sông nước Nam Bộ, có cành mai vàng ngày Tết.','khi_van_tay':'Rương lễ hội Tây Nguyên, có dàn cồng chiêng của đồng bào đại ngàn.','khi_van_bac':'Rương lễ hội Thủ đô, có trống hội và cành đào xứ Bắc.','khi_van_dong':'Rương lễ hội duyên hải, có thuyền thúng và đèn lồng phố Hội.'}[n['id']]),
 'chance':('Ngã rẽ hành trình',lambda n:'Rút 1 thẻ Hành Trình',lambda n:{'co_hoi_nam':'Rẽ một lối mới ở phương Nam. Thẻ có thể đưa bạn đi xa hoặc giữ bạn lại.','co_hoi_tay':'Rẽ một lối mới lên Tây Bắc. Thẻ có thể đưa bạn đi xa hoặc giữ bạn lại.','co_hoi_bac':'Rẽ một lối mới về Kinh Bắc. Thẻ có thể đưa bạn đi xa hoặc giữ bạn lại.','co_hoi_dong':'Rẽ một lối mới dọc miền Trung. Thẻ có thể đưa bạn đi xa hoặc giữ bạn lại.'}[n['id']]),
 'tax':('Ô thuế',lambda n:'Đóng 100 Xu' if n['id']=='thue_thu_nhap' else 'Đóng 75 Xu',lambda n:'Tiền thuế phát triển hạ tầng được gom vào quỹ ở Trạm Dừng Nghỉ Cao Tốc.' if n['id']=='thue_thu_nhap' else 'Tiền góp bảo tồn di sản được gom vào quỹ ở Trạm Dừng Nghỉ Cao Tốc.'),
 'parking':('Ô góc',lambda n:'Nhận cả quỹ',lambda n:'Dừng chân an toàn và nhận toàn bộ tiền thuế, tiền phạt đang gom trong quỹ.'),
 'jail':('Ô góc',lambda n:f"Vé phà đêm {E['jailBailFee']} Xu",lambda n:'Khách dạo chơi thì an toàn. Người chờ phà cần quay đúng 12 sao, mua vé phà đêm hoặc dùng Vé Ưu Tiên.'),
 'go_to_jail':('Ô góc',lambda n:'Về Bến Phà Chờ Gió',lambda n:'Đi thẳng tới bến phà, không nhận lương Khởi Hành và kết thúc lượt.')}
if __name__=='__main__':
    for n in B['nodes']:
        if CHI and n['id'] not in CHI: continue
        try: im=(tinh if n['type']=='province' else dac_biet)(n)
        except FileNotFoundError as e: print('THIEU',n['id'],e); continue
        im.resize((960,540),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6,50,0)).save(f"{OUT}/{n['id']}.webp",quality=84,method=6)
        h=f'{R}/public/assets/tiles/{n["id"]}.webp'
        if os.path.exists(h) and OUT.startswith(R): anh((n['stages'][2]['modelKey'] if n.get('stages') else n['id'])+'_h').crop((20,0,1100,1080)).resize((320,320),Image.LANCZOS).save(h,quality=82,method=6)
        for cu,moi in(('co_hoi','co_hoi_bac'),('khi_van','khi_van_bac'),('airport_cover','sb_noi_bai')):      # ten tep cu, giu lai cho ban luu cu
            if moi==n['id']: im.resize((960,540),Image.LANCZOS).save(f'{OUT}/{cu}.webp',quality=84,method=6)
        if n['type'] in('chest','chance'): ngang(anh(n['id']+'_h')).save(f"{OUT}/tranh_{n['id']}.webp",quality=82,method=6)
        for s in n.get('stages') or []: anh(s['modelKey']).resize((320,240),Image.LANCZOS).save(f"{TH}/{s['modelKey']}.webp",quality=80,method=6)
        print(n['id'],os.path.getsize(f"{OUT}/{n['id']}.webp")//1024,'KB')
