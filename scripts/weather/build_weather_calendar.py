import os
REPO=os.path.abspath(__file__)
for _ in range(3): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import json
W='https://en.wikipedia.org/wiki/List_of_traditional_festivals_in_Vietnam'; V='https://vinpearl.com/vi/tong-hop-cac-le-hoi-o-viet-nam-noi-tieng-dac-sac-nhat-3-mien'; VW='https://vinwonders.com/vi/wonderpedia/news/tong-hop-cac-le-hoi-o-viet-nam/'; M1='https://mia.vn/cam-nang-du-lich/top-le-hoi-mua-he-16330'; M2='https://mia.vn/cam-nang-du-lich/cac-le-hoi-o-tay-nguyen-20211'; M3='https://mia.vn/cam-nang-du-lich/le-hoi-nghinh-ong-viet-nam-22089'; MI='https://mia.vn/cam-nang-du-lich/'; BVH='https://baovanhoa.vn/'; G='https://www.greensm.com/vn-vi/news/le-khao-le-the-linh-hoang-sa'
C={ # may, xam, mua, suong, nang, tuyet
'nang':dict(label='nắng đẹp',icon='☀️',cloud=.28,dark=0,rain=0,mist=0,sun=0),
'nang_gat':dict(label='nắng gắt',icon='🥵',cloud=.10,dark=0,rain=0,mist=0,sun=1),
'nhieu_may':dict(label='nhiều mây',icon='⛅',cloud=.72,dark=.18,rain=0,mist=0,sun=0),
'suong':dict(label='sương mù, săn mây',icon='🌫️',cloud=.35,dark=.04,rain=0,mist=1,sun=0),
'ret':dict(label='rét, trời u ám',icon='🥶',cloud=.75,dark=.30,rain=0,mist=.45,sun=0),
'mua_phun':dict(label='mưa phùn',icon='🌦️',cloud=.70,dark=.26,rain=.3,mist=.55,sun=0),
'mua_rao':dict(label='mưa rào',icon='🌦️',cloud=.68,dark=.36,rain=.62,mist=0,sun=0),
'mua_lon':dict(label='mưa lớn',icon='🌧️',cloud=.92,dark=.62,rain=.9,mist=0,sun=0),
'dong':dict(label='mưa dông, sấm chớp',icon='⛈️',cloud=.92,dark=.78,rain=.85,mist=0,sun=0,thunder=1),
'bao':dict(label='gió bão',icon='🌀',cloud=1,dark=.9,rain=1,mist=.2,sun=0,thunder=.5,wind=1)}
Z={
'tay_bac':dict(name='Tây Bắc Bắc Bộ',provinces=['lao_cai','lai_chau','dien_bien','son_la'],months=['suong','suong','nang','nang_gat','dong','mua_lon','mua_lon','mua_lon','mua_rao','nang','suong','suong']),
'dong_bac':dict(name='Đông Bắc Bắc Bộ',provinces=['tuyen_quang','cao_bang','thai_nguyen','lang_son','quang_ninh','phu_tho'],months=['ret','mua_phun','mua_phun','nhieu_may','dong','dong','mua_lon','mua_lon','mua_rao','nang','nang','ret']),
'dong_bang_bac_bo':dict(name='Đồng bằng Bắc Bộ',provinces=['ha_noi','bac_ninh','hung_yen','hai_phong','ninh_binh'],months=['ret','mua_phun','mua_phun','nhieu_may','dong','nang_gat','dong','mua_lon','mua_rao','nang','nang','ret']),
'bac_trung_bo':dict(name='Bắc Trung Bộ',provinces=['thanh_hoa','nghe_an','ha_tinh','quang_tri','hue'],months=['ret','mua_phun','nhieu_may','nang','nang_gat','nang_gat','nang_gat','mua_rao','mua_lon','mua_lon','mua_lon','nhieu_may']),
'nam_trung_bo':dict(name='Duyên hải Nam Trung Bộ',provinces=['da_nang','quang_ngai','khanh_hoa'],months=['nhieu_may','nang','nang','nang','nang_gat','nang_gat','nang_gat','nang','mua_rao','mua_lon','mua_lon','mua_rao']),
'tay_nguyen':dict(name='Tây Nguyên',provinces=['gia_lai','dak_lak','lam_dong'],months=['suong','nang','nang_gat','nang_gat','dong','mua_rao','mua_lon','mua_lon','mua_lon','mua_rao','nang','suong']),
'nam_bo':dict(name='Nam Bộ',provinces=['tay_ninh','dong_nai','tp_hcm','dong_thap','vinh_long','can_tho','an_giang','ca_mau'],months=['nang','nang','nang_gat','nang_gat','dong','mua_rao','mua_rao','mua_rao','mua_lon','mua_lon','mua_rao','nang'])}
F=[
('tet','Tết Nguyên đán',None,[1,2],'hoa','cuối tháng 1 đến giữa tháng 2',W),
('lim','Hội Lim','bac_ninh',[2],'hoi','13 tháng Giêng âm lịch',V),
('chua_huong','Lễ hội chùa Hương','ha_noi',[2,3,4],'hoi','6 tháng Giêng đến hết tháng 3 âm lịch',V),
('yen_tu','Hội xuân Yên Tử','quang_ninh',[2,3,4],'hoi','10 tháng Giêng đến hết tháng 3 âm lịch',V),
('nui_ba_den','Hội xuân Núi Bà Đen','tay_ninh',[2],'hoi','từ mùng 4 tháng Giêng âm lịch',V),
('long_tong','Lễ hội Lồng Tồng','tuyen_quang',[2],'hoi','mùng 8 tháng Giêng âm lịch',V),
('den_tran','Khai ấn đền Trần','ninh_binh',[2],'hoi','11 đến 16 tháng Giêng âm lịch',VW),
('den_thuong','Hội đền Thượng','lao_cai',[2],'hoi','15 tháng Giêng âm lịch',W),
('vat_sinh','Hội vật làng Sình','hue',[2],'hoi','10 tháng Giêng âm lịch',W),
('ba_thien_hau','Hội chùa Bà Thiên Hậu','tp_hcm',[2],'hoi','rằm tháng Giêng âm lịch',V),
('ca_phe','Lễ hội Cà phê Buôn Ma Thuột','dak_lak',[3],'hoi','đầu đến giữa tháng 3',M2),
('quan_the_am','Lễ hội Quán Thế Âm Ngũ Hành Sơn','da_nang',[3],'hoi','18 đến 20 tháng 2 âm lịch',W),
('den_cuong','Lễ hội đền Cuông','nghe_an',[3],'hoi','14 đến 16 tháng 2 âm lịch',W),
('gio_to','Giỗ Tổ Hùng Vương','phu_tho',[4],'hoi','10 tháng 3 âm lịch',V),
('khao_le','Khao lề thế lính Hoàng Sa','quang_ngai',[4],'hoi','15 và 16 tháng 3 âm lịch',G),
('ponagar','Lễ hội Tháp Bà Ponagar','khanh_hoa',[4],'hoi','20 đến 23 tháng 3 âm lịch',V),
('hoa_lu','Lễ hội Trường Yên, Hoa Lư','ninh_binh',[4],'hoi','10 tháng 3 âm lịch',W),
('chu_dong_tu','Lễ hội Chử Đồng Tử','hung_yen',[3],'hoi','10 đến 12 tháng 2 âm lịch',MI+'den-chu-dong-tu-tien-dung-hung-yen-17962'),
('thong_nhat','Ngày Giải phóng miền Nam, thống nhất đất nước 30/4','tp_hcm',[4],'phao_hoa','30 tháng 4','ngày lễ quốc gia'),
('ba_chua_xu','Vía Bà Chúa Xứ Núi Sam','an_giang',[5],'hoi','22 đến 27 tháng 4 âm lịch',V),
('giong','Hội Gióng','ha_noi',[5],'hoi','7 đến 9 tháng 4 âm lịch',W),
('diff','Lễ hội Pháo hoa Quốc tế Đà Nẵng','da_nang',[6,7],'phao_hoa','tháng 6 đến tháng 7',M1),
('trung_thu','Tết Trung thu',None,[9],'den','rằm tháng 8 âm lịch','lịch âm'),
('quoc_khanh','Quốc khánh 2/9','ha_noi',[9],'phao_hoa','2 tháng 9','ngày lễ quốc gia'),
('choi_trau','Lễ hội chọi trâu Đồ Sơn','hai_phong',[9],'hoi','9 tháng 8 âm lịch',W),
('nghinh_ong_cm','Lễ hội Nghinh Ông Sông Đốc','ca_mau',[3],'hoi','14 đến 16 tháng 2 âm lịch',MI+'le-hoi-nghinh-ong-song-doc-nghi-thuc-cau-ngu-doc-dao-tai-ca-mau-9807'),
('nghinh_ong_cg','Lễ hội Nghinh Ông Cần Giờ','tp_hcm',[9],'hoi','15 đến 17 tháng 8 âm lịch',M3),
('lam_kinh','Lễ hội Lam Kinh','thanh_hoa',[9],'hoi','22 tháng 8 âm lịch',V),
('kate','Lễ hội Katê của người Chăm','khanh_hoa',[10],'hoi','mùng 1 tháng 7 lịch Chăm, khoảng tháng 10',V),
('chua_keo','Hội chùa Keo','hung_yen',[10],'hoi','13 đến 15 tháng 9 âm lịch',W),
('ok_om_bok','Lễ hội Ok Om Bok','can_tho',[11],'den','ngày trăng tròn, khoảng tháng 11',W),
('nghinh_ong_ls','Lễ hội Nghinh Ông Lại Sơn','an_giang',[11],'hoi','15 và 16 tháng 10 âm lịch',M3),
('dong_da_tay_son','Lễ hội Đống Đa – Tây Sơn','gia_lai',[2],'hoi','mùng 4 và 5 tháng Giêng âm lịch',MI+'le-hoi-dong-da-tay-son-net-dep-van-hoa-cua-xu-nau-binh-dinh-11818'),
('huong_tich','Khai hội chùa Hương Tích','ha_tinh',[2],'hoi','mùng 6 tháng Giêng âm lịch','https://baohatinh.vn/khai-hoi-chua-huong-tich-mo-dau-nam-du-lich-ha-tinh-2025-post282113.html'),
('chua_ong','Lễ hội chùa Ông Biên Hòa','dong_nai',[2],'hoi','khoảng mùng 9 đến 13 tháng Giêng âm lịch',MI+'le-hoi-chua-ong-dong-nai-20112'),
('long_tong_atk','Lễ hội Lồng Tồng ATK Định Hóa','thai_nguyen',[2],'hoi','mùng 10 tháng Giêng âm lịch','https://nhandan.vn/post-859064.html'),
('ky_cung','Lễ hội Kỳ Cùng – Tả Phủ','lang_son',[3],'hoi','22 đến 27 tháng Giêng âm lịch',MI+'le-hoi-ky-cung-ta-phu-20596'),
('hoa_ban','Lễ hội Hoa Ban','dien_bien',[3],'hoi','giữa tháng 3',BVH+'van-hoa/le-hoi-hoa-ban-nam-2026-se-dien-ra-tu-ngay-6-123-206834.html'),
('then_kin_pang','Lễ hội Then Kin Pang','lai_chau',[4],'hoi','10 tháng 3 âm lịch',BVH+'dan-toc-ton-giao/then-kin-pang-net-van-hoa-doc-dao-cua-nguoi-thai-o-phong-tho-125719.html'),
('go_thap','Vía Bà Chúa Xứ Gò Tháp','dong_thap',[4],'hoi','14 đến 16 tháng 3 âm lịch',MI+'kham-pha-le-hoi-go-thap-20588'),
('thong_nhat_non_song','Lễ hội Thống nhất non sông','quang_tri',[4],'hoi','30 tháng 4','https://nhandan.vn/le-thuong-co-thong-nhat-non-song-tai-khu-di-tich-quoc-gia-dac-biet-doi-bo-hien-luong-ben-hai-post750549.html'),
('nghinh_ong_bd','Lễ hội Nghinh Ông Bình Đại','vinh_long',[7],'hoi','15 đến 17 tháng 6 âm lịch',MI+'le-hoi-nghinh-ong-nam-hai-ben-tre-tin-nguong-thieng-lieng-cua-nguoi-mien-bien-10938'),
('tet_doc_lap_mc','Tết Độc lập ở Mộc Châu','son_la',[9],'hoi','31 tháng 8 đến 2 tháng 9',MI+'thang-9-ru-nhau-du-tet-doc-lap-moc-chau-cung-dan-toc-mong-3875'),
('ban_gioc','Lễ hội thác Bản Giốc','cao_bang',[10],'hoi','trong tháng 10','https://daibieunhandan.vn/le-hoi-thac-ban-gioc-se-dien-ra-trong-thang-10-10320365.html'),
('hoa_da_lat','Festival Hoa Đà Lạt','lam_dong',[12],'hoa','tháng 12, hai năm một lần',W)]
CL=['https://en.wikipedia.org/wiki/Climate_of_Vietnam','https://en.wikipedia.org/wiki/Tropical_cyclones_in_Vietnam','https://vietnam.travel/vi/things-to-do/weather-and-climate-vietnam/','https://www.vietnamtourism.com/vi/vietnam-weather-by-month-the-best-time-to-visit-each-region','https://daibieunhandan.vn/print/10139888.html']
D=dict(sources=CL,note='Lịch thời tiết và lễ hội: phần hiển thị đọc tệp này, luật tiền đọc bản ghép trong data/board_graph.json (npm run build:calendar). Tháng dương của lễ hội âm lịch là gần đúng.',conditions=C,zones=Z,
 typhoon=dict(note='Mùa bão lùi dần từ Bắc vào Nam',landfall={'1':'khanh_hoa','2':'khanh_hoa','3':'khanh_hoa','4':'khanh_hoa','5':'quang_ninh','6':'quang_ninh','7':'quang_ninh','8':'hai_phong','9':'ha_tinh','10':'da_nang','11':'khanh_hoa','12':'khanh_hoa'}),
 snow=dict(note='Vùng núi cao có thể có băng tuyết',months=[12,1],provinces=['lao_cai']),
 festivals=[dict(id=a,title=b,**({'nodeId':c} if c else {}),months=m,kind=k,when=w,source=s) for a,b,c,m,k,w,s in F])
json.dump(D,open(REPO+'/public/assets/weather_calendar.json','w'),ensure_ascii=False,indent=1)
