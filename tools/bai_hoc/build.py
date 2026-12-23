import json,subprocess,glob,re,sys
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
sgk=json.loads(subprocess.check_output(['git','-C',R,'show','origin/claude/che-do-dau-tri:tools/quiz_bank/sgk_lessons.json']))['lessons']
OV={'8S17':'Cuộc kháng chiến chống thực dân Pháp xâm lược từ năm 1858 đến năm 1884','8S19':'Phong trào yêu nước chống Pháp ở Việt Nam từ đầu thế kỉ XX đến năm 1917',
'9S14':'Việt Nam kháng chiến chống thực dân Pháp xâm lược giai đoạn 1946 – 1950','9S15':'Việt Nam kháng chiến chống thực dân Pháp xâm lược giai đoạn 1951 – 1954',
'9S16':'Việt Nam kháng chiến chống Mỹ, cứu nước, thống nhất đất nước giai đoạn 1954 – 1965','9S17':'Việt Nam kháng chiến chống Mỹ, cứu nước, thống nhất đất nước giai đoạn 1965 – 1975',
'9S6':'Hoạt động của Nguyễn Ái Quốc và sự thành lập Đảng Cộng sản Việt Nam','9S7':'Phong trào cách mạng Việt Nam thời kì 1930 – 1939',
'9S5':'Phong trào dân tộc dân chủ trong những năm 1918 – 1930','9D21':'Thực hành: Tìm hiểu về tác động của biến đổi khí hậu đối với Đồng bằng sông Cửu Long',
'9D16':'Thực hành: Phân tích ảnh hưởng của hạn hán và sa mạc hóa ở Ninh Thuận – Bình Thuận','9D14':'Vùng Bắc Trung Bộ','9D15':'Vùng Duyên hải Nam Trung Bộ',
'9D22':'Phát triển tổng hợp kinh tế và bảo vệ tài nguyên, môi trường biển đảo','8D11':'Phạm vi Biển Đông. Vùng biển đảo và đặc điểm tự nhiên vùng biển đảo Việt Nam','8D8':'Tác động của biến đổi khí hậu đối với khí hậu và thủy văn Việt Nam'}
def title(k):
    if k in OV: return OV[k]
    m=re.match(r'(\d[SD])(\d+)$',k); return sgk[m[1]][m[2]]
stats={}
for l in open('stats.txt',encoding='utf8'):
    if l.strip():
        k,v=l.rstrip('\n').split('=',1); stats[k]=v.split('|')
DIRECT={'7S14': ['phu_tho', 'ha_noi', 'bac_ninh', 'ninh_binh', 'hai_phong', 'quang_ninh'], '7S16': ['thanh_hoa', 'nghe_an', 'ha_noi', 'lang_son', 'bac_ninh'], '8S6': ['hue', 'dak_lak', 'khanh_hoa', 'quang_ngai', 'da_nang', 'dong_nai', 'tay_ninh', 'tp_hcm', 'dong_thap', 'ca_mau'], '8S16': ['hue', 'hung_yen', 'ninh_binh', 'cao_bang', 'ha_noi', 'bac_ninh'], '8S17': ['da_nang', 'tp_hcm', 'tay_ninh', 'ha_noi'], '8S18': ['hue', 'quang_tri', 'hung_yen', 'ha_tinh', 'thanh_hoa', 'nghe_an', 'bac_ninh'], '8D2': ['lao_cai', 'quang_ninh', 'tuyen_quang', 'thanh_hoa', 'ninh_binh', 'nghe_an', 'cao_bang', 'thai_nguyen'], '8D3': ['quang_ninh', 'thai_nguyen', 'lao_cai', 'cao_bang', 'lang_son', 'tuyen_quang', 'thanh_hoa', 'nghe_an', 'ha_tinh', 'lam_dong', 'gia_lai']}
facts=json.load(open(R+'/data/landmark_facts_verified.json'))['tinh']
def parse(path):
    out={};cur=None
    for n,l in enumerate(open(path,encoding='utf8'),1):
        l=l.rstrip('\n').strip()
        if not l or l[0]=='#': continue
        if l[0]=='@':
            cur=l[1:].strip(); st=stats[cur]
            L=out[cur]={'intro':'','quickFacts':[{'label':a,'value':b} for a,b in zip([st[0].split(':')[0],'Trung tâm hành chính','Diện tích','Dân số','Đơn vị cấp xã'],[st[0].split(':',1)[1].strip()]+st[1:])],'geography':[],'timeline':[],'people':[],'textbook':[],'words':[],'sources':[]}
            continue
        k,v=l.split(':',1); f=[x.strip() for x in v.split('|')]
        def need(c): assert len(f)==c,f'{path}:{n} {k} cần {c} phần, có {len(f)}: {l[:80]}'
        if k=='I': L['intro']=v.strip()
        elif k=='Q': need(1); L['quickFacts'].append({'label':'Tiếp giáp','value':f[0]})
        elif k=='G': need(2); L['geography'].append({'title':f[0],'text':f[1]})
        elif k=='T': need(3); L['timeline'].append({'time':f[0],'title':f[1],'text':f[2]})
        elif k=='P': need(2); L['people'].append({'name':f[0],'text':f[1]})
        elif k=='B':
            need(4); m=re.match(r'(\d)([SD])(\d+)( d)?$',f[0]); assert m,(path,n,f[0])
            L['textbook'].append({'grade':int(m[1]),'subject':'history' if m[2]=='S' else 'geography','lesson':int(m[3]),'lessonTitle':title(m[1]+m[2]+m[3]),'mention':'direct' if m[4] or cur in DIRECT.get(m[1]+m[2]+m[3],[]) else 'related','summary':f[1],'question':f[2],'hint':f[3]})
        elif k=='W': need(2); L['words'].append({'word':f[0],'meaning':f[1]})
        elif k=='S': need(2); L['sources'].append({'title':f[0],'url':f[1]})
        elif k=='L':
            for i in v.split():
                d=[x for x in facts[cur]['dia_danh'] if x['id']==cur+'_l'+i][0]
                for u in d['nguon'][:1]:
                    L['sources'].append({'title':'Địa danh '+d['ten']+' ('+u.split('/')[2].replace('www.','')+')','url':u})
        else: raise SystemExit(f'{path}:{n} khoá lạ {k}')
    return out
P=R+'/data/province_lessons.json'
data=json.load(open(P))
order=list(stats)
for p in sorted(glob.glob('bai/*.txt')): data['provinces'].update(parse(p))
for q in data['provinces']['dong_thap']['quickFacts']:
    if q['label']=='Dân số': q['value']='Khoảng 4,37 triệu người'
    if q['label']=='Diện tích': q['value']='Khoảng 5.939 km²'
data['provinces']={k:data['provinces'][k] for k in order if k in data['provinces']}
data['version']='2.0.0'; data['reviewStatus']='Nội dung chưa được giáo viên Lịch sử – Địa lí đối chiếu. Hãy so lại với sách giáo khoa khi học'
for i,l in data['provinces'].items():
    for k,m in [('quickFacts',6),('geography',5),('timeline',6),('people',3),('textbook',7),('words',5),('sources',4)]:
        if len(l[k])<m: print('THIẾU',i,k,len(l[k]))
    seen=set(); l['sources']=[s for s in l['sources'] if not (s['url'] in seen or seen.add(s['url']))]
    for s in l['sources']:
        if not s['url'].startswith('https://'): print('URL',i,s['url'])
s=json.dumps(data,ensure_ascii=False)
for w in re.findall(r'(?i)monopoly|cờ tỷ phú|rokr|cơ hội|khí vận|nhà tù|vào tù|đặc xá|áp giải|vnđ|pummel|thế kỷ|địa lý',s): print('CHỮ',w)
json.dump(data,open(P,'w'),ensure_ascii=False,indent=1); open(P,'a').write('\n')
print(len(data['provinces']),'tỉnh')
