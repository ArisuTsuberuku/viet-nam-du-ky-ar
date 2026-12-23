#!/usr/bin/env python3
"""
Thu thập ảnh tham chiếu thật (CC0 / Public Domain / CC BY / CC BY-SA) từ Wikipedia & Wikimedia Commons
cho từng địa danh trong data/model_production_tracker.json và lưu vào:
  art/references/landmarks/<id>/ref_01.jpg..ref_03.jpg + source.json

Chạy ví dụ:
  python tools/fetch_landmark_refs.py --pilot
  python tools/fetch_landmark_refs.py --ids cuc_bac,ha_noi_l1
"""
from __future__ import annotations

import argparse
import io
import json
import re
import time
from pathlib import Path
from typing import Any

import requests
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
TRACKER_PATH = REPO_ROOT / "data" / "model_production_tracker.json"
REFS_ROOT = REPO_ROOT / "art" / "references" / "landmarks"
WIKI_API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {
    "User-Agent": "VietNamDuKyAR/1.0 (Educational Geography History 3D Diorama; contact@vietnamduky.local)"
}

CURATED_FILES: dict[str, list[str]] = {
    "cuc_bac": [
        "File:Cột cờ Lũng Cú.JPG",
        "File:Lung Cu Flag Tower.jpg",
        "File:Cột cờ Lũng Cú - Hà Giang.JPG",
    ],
    "ha_noi_l1": [
        "File:One Pillar Pagoda Hanoi.jpg",
        "File:Chua Mot Cot.jpg",
    ],
    "ha_noi_l2": [
        "File:Hanoi Temple of Literature.jpg",
        "File:Hanoi Temple of Literature (cropped).jpg",
    ],
    "ha_noi_l3": [
        "File:Cầu Thê Húc.jpg",
    ],
    "da_nang_l2": [
        "File:Son-Tra-Peninsula Da-Nang Vietnam Linh-Ung-Pagoda-01.jpg",
        "File:Avalokitesvara (Linh Ứng).jpg",
        "File:Chùa Linh Ứng.jpg",
    ],
    "da_nang_l3": [
        "File:Cau Nhat Ban.jpg",
        "File:2024 Hội An - Japanese Covered Bridge (Chùa Cầu) after renovation - img 11.jpg",
        "File:Chua Cau Hoi An.jpg",
    ],
    "tp_hcm_l1": [
        "File:Ben Thanh, Ciudad Ho Chi Minh, Vietnam, 2013-08-14, DD 01.JPG",
        "File:Ben Thanh market 2.jpg",
        "File:BenThanhMarket Jun2005.jpg",
    ],
    "tp_hcm_l2": [
        "File:Reunification Palace, Ho Chi Minh City, Vietnam (2015).jpg",
        "File:Reunification Palace in Saigon.jpg",
        "File:Palais de la Réunification (Hô-Chi-Minh-Ville).jpg",
    ],
    "tp_hcm_l3": [
        "File:Landmark81 (50894027798).png",
        "File:Landmark81 1 (50639695068).jpg",
        "File:Ho Chi Minh City panorama 2019 (cropped).jpg",
    ],
    "cuc_nam": [
        "File:Tuongdaimuicamau.jpg",
        "File:Muicamau.jpg",
        "File:MũiCàMau.jpg",
    ],
    "cuc_dong": [
        "File:MuiDoi2019.jpg",
    ],
    "sb_noi_bai": [
        "File:Noi Bai International Airport Terminal 2 Night View.JPG",
        "File:Noi Bai International Terminal, Hanoi (6914045874).jpg",
        "File:Domestic_Terminal_of_Noi_Bai_International_Airport_20231213.jpg",
    ],
    "sb_da_nang": [
        "File:Da_Nang_International_Airport,_Vietnam.jpg",
        "File:2024 Da Nang International Airport (DAD) - international terminal - img 09.jpg",
    ],
    "sb_cam_ranh": [
        "File:Cam_Ranh_International_Terminal.jpg",
    ],
    "sb_tan_son_nhat": [
        "File:Tan_Son_Nhat_ramp_(08.2026).jpg",
        "File:Cang vu Hang Khong, San bay Tan son nhat, Saigon Vietnam - panoramio.jpg",
    ],
    "da_nang_l1": [
        "File:Chua hai tang.jpg",
        "File:Chanh dien chua Hai Tang.JPG",
    ],
    "quang_tri_l1": [
        "File:Thành_cổ_Quảng_Trị_4.jpg",
    ],
    "quang_tri_l2": [
        "File:Nghĩa_trang_liệt_sĩ_Trường_Sơn.JPG",
    ],
}

CURATED_WIKI_PAGES: dict[str, list[str]] = {
    "cuc_tay": ["Sín Thầu", "A Pa Chải"],
    "son_la_l1": ["Cầu Pá Uôn", "Quỳnh Nhai"],
    "ca_mau_l1": ["Nhà Công tử Bạc Liêu", "Bạc Liêu (thành phố)"],
    "ca_mau_l2": ["Điện gió Bạc Liêu", "Bạc Liêu"],
    "ca_mau_l3": ["Chùa Xiêm Cán"],
    "an_giang_l1": ["Rạch Giá"],
    "an_giang_l2": ["Miếu Bà Chúa Xứ Núi Sam"],
    "an_giang_l3": ["Phú Quốc"],
    "can_tho_l1": ["Nhà cổ Bình Thủy", "Bình Thủy, Cần Thơ"],
    "can_tho_l2": ["Chùa Dơi"],
    "can_tho_l3": ["Chợ nổi Cái Răng", "Bến Ninh Kiều"],
    "vinh_long_l1": ["Mang Thít"],
    "vinh_long_l2": ["Chùa Âng"],
    "vinh_long_l3": ["Cầu Mỹ Thuận"],
    "dong_thap_l1": ["Chùa Vĩnh Tràng"],
    "dong_thap_l2": ["Nhà cổ Huỳnh Thủy Lê"],
    "dong_thap_l3": ["Khu di tích Nguyễn Sinh Sắc"],
    "tay_ninh_l1": ["Tháp Bình Thạnh"],
    "tay_ninh_l2": ["Tòa Thánh Tây Ninh"],
    "tay_ninh_l3": ["Núi Bà Đen"],
    "dong_nai_l1": ["Văn miếu Trấn Biên"],
    "dong_nai_l2": ["Đồng Xoài", "Trận Đồng Xoài"],
    "dong_nai_l3": ["Thủy điện Trị An", "Hồ Trị An"],
    "lam_dong_l1": ["Tháp Po Sah Inư"],
    "lam_dong_l2": ["Ga Đà Lạt"],
    "lam_dong_l3": ["Quảng trường Lâm Viên"],
    "dak_lak_l1": ["Tháp Nhạn"],
    "dak_lak_l2": ["Tháp Nghinh Phong", "Tuy Hòa"],
    "dak_lak_l3": ["Bảo tàng Thế giới Cà phê", "Buôn Ma Thuột"],
    "gia_lai_l1": ["Tháp Đôi (Quy Nhơn)", "Tháp Đôi"],
    "gia_lai_l2": ["Bảo tàng Quang Trung"],
    "gia_lai_l3": ["Nhà rông", "Pleiku"],
    "phu_tho_l1": ["Tháp Bình Sơn"],
    "phu_tho_l2": ["Thủy điện Hòa Bình"],
    "phu_tho_l3": ["Đền Hùng"],
    "son_la_l2": ["Nhà tù Sơn La"],
    "son_la_l3": ["Thủy điện Sơn La"],
    "dien_bien_l1": ["Cầu Mường Thanh", "Chiến dịch Điện Biên Phủ"],
    "dien_bien_l2": ["Hầm Đờ Cát", "Chiến dịch Điện Biên Phủ"],
    "dien_bien_l3": ["Tượng đài chiến thắng Điện Biên Phủ"],
    "lai_chau_l1": ["Văn bia Lê Lợi (Lai Châu)"],
    "lao_cai_l1": ["Nhà thờ đá Sa Pa", "Sa Pa"],
    "lao_cai_l2": ["Cáp treo Fansipan"],
    "lao_cai_l3": ["Fansipan"],
    "tuyen_quang_l1": ["Thành nhà Mạc (Tuyên Quang)", "Tuyên Quang (thành phố)"],
    "tuyen_quang_l2": ["Dinh thự họ Vương"],
    "tuyen_quang_l3": ["Đình Tân Trào", "Khu di tích Tân Trào", "Lán Nà Nưa"],
    "cao_bang_l1": ["Chùa Phật Tích Trúc Lâm Bản Giốc"],
    "cao_bang_l2": ["Thác Bản Giốc"],
    "cao_bang_l3": ["Hang Cốc Bó", "Khu di tích Pác Bó"],
    "thai_nguyen_l1": ["Bảo tàng Văn hóa các dân tộc Việt Nam", "Thái Nguyên (thành phố)"],
    "thai_nguyen_l2": ["ATK Định Hóa"],
    "thai_nguyen_l3": ["Hồ Ba Bể"],
    "lang_son_l1": ["Đền Kỳ Cùng", "Cầu Kỳ Cùng"],
    "lang_son_l2": ["Nàng Tô Thị", "Thành nhà Mạc (Lạng Sơn)", "Tam Thanh, Lạng Sơn"],
    "lang_son_l3": ["Cửa khẩu Hữu Nghị"],
    "bac_ninh_l1": ["Chùa Vĩnh Nghiêm (Bắc Giang)"],
    "bac_ninh_l2": ["Chùa Dâu"],
    "bac_ninh_l3": ["Đền Đô"],
    "hung_yen_l1": ["Văn miếu Xích Đằng"],
    "hung_yen_l2": ["Đền Đa Hòa"],
    "hung_yen_l3": ["Chùa Keo (Thái Bình)"],
    "hai_phong_l1": ["Nhà hát lớn Hải Phòng"],
    "hai_phong_l2": ["Đền Kiếp Bạc"],
    "hai_phong_l3": ["Bạch Đằng Giang", "Khu di tích Bạch Đằng Giang", "Trận Bạch Đằng (1288)"],
    "quang_ninh_l1": ["Bảo tàng Quảng Ninh"],
    "quang_ninh_l2": ["Chùa Đồng"],
    "quang_ninh_l3": ["Hòn Trống Mái", "Vịnh Hạ Long"],
    "ninh_binh_l1": ["Tháp Phổ Minh", "Chùa Phổ Minh"],
    "ninh_binh_l2": ["Chùa Bái Đính"],
    "ninh_binh_l3": ["Hành cung Vũ Lâm", "Tràng An"],
    "thanh_hoa_l1": ["Cầu Hàm Rồng"],
    "thanh_hoa_l2": ["Khu di tích Lam Kinh", "Lam Kinh"],
    "thanh_hoa_l3": ["Thành nhà Hồ"],
    "nghe_an_l1": ["Thành cổ Vinh"],
    "nghe_an_l2": ["Quảng trường Hồ Chí Minh (Vinh)"],
    "nghe_an_l3": ["Khu di tích Kim Liên", "Làng Sen"],
    "ha_tinh_l1": ["Khu lưu niệm Nguyễn Du", "Nguyễn Du"],
    "ha_tinh_l2": ["Chùa Hương Tích (Hà Tĩnh)"],
    "ha_tinh_l3": ["Ngã ba Đồng Lộc"],
    "hue_l1": ["Cầu Trường Tiền"],
    "hue_l2": ["Chùa Thiên Mụ"],
    "hue_l3": ["Ngọ Môn", "Kinh thành Huế", "Hoàng thành Huế"],
    "quang_ngai_l1": ["Nhà thờ gỗ Kon Tum"],
    "quang_ngai_l2": ["Hải đăng Lý Sơn", "Lý Sơn"],
    "quang_ngai_l3": ["Hải đội Hoàng Sa", "Lý Sơn"],
    "khanh_hoa_l1": ["Tháp Po Klong Garai"],
    "khanh_hoa_l2": ["Tháp Trầm Hương"],
    "khanh_hoa_l3": ["Tháp Po Nagar"],
    "cuc_dong": ["Mũi Đôi", "Vạn Ninh", "Đầm Môn"],
}

CURATED_EN_WIKI_PAGES: dict[str, list[str]] = {
    "cuc_tay": ["A Pa Chải"],
    "ca_mau_l2": ["Bạc Liêu province"],
    "can_tho_l1": ["Binh Thuy ancient house"],
    "dong_nai_l2": ["Đồng Xoài", "Battle of Đồng Xoài"],
    "dong_nai_l3": ["Trị An Hydroelectric Power Station", "Trị An Dam"],
    "dak_lak_l2": ["Tuy Hòa"],
    "dak_lak_l3": ["World Coffee Museum", "Buôn Ma Thuột"],
    "gia_lai_l1": ["Tháp Đôi"],
    "dien_bien_l1": ["Battle of Dien Bien Phu"],
    "dien_bien_l2": ["Bunker of Christian de Castries", "Battle of Dien Bien Phu"],
    "lao_cai_l1": ["Sa Pa", "Stone Church, Sa Pa"],
    "tuyen_quang_l3": ["Tân Trào"],
    "thai_nguyen_l1": ["Museum of Cultures of Vietnam's Ethnic Groups"],
    "bac_ninh_l1": ["Vĩnh Nghiêm Temple, Bắc Giang"],
    "hai_phong_l3": ["Battle of Bạch Đằng (1288)", "Battle of Bạch Đằng (938)"],
    "quang_ninh_l3": ["Ha Long Bay"],
    "ninh_binh_l1": ["Phổ Minh Temple"],
    "thanh_hoa_l2": ["Lam Kinh"],
    "nghe_an_l3": ["Kim Liên, Nghệ An"],
    "ha_tinh_l1": ["Nguyễn Du"],
    "hue_l3": ["Meridian Gate, Huế", "Imperial City of Huế"],
    "quang_ngai_l3": ["Lý Sơn Island"],
}

CURATED_QUERIES: dict[str, list[str]] = {
    "cuc_bac": ["Cột cờ Lũng Cú", "Lung Cu Flag Tower"],
    "ha_noi_l1": ["One Pillar Pagoda Hanoi", "Chùa Một Cột"],
    "ha_noi_l2": ["Hanoi Temple of Literature", "Khue Van Cac"],
    "ha_noi_l3": ["Turtle Tower Hoan Kiem", "Tháp Rùa", "Cầu Thê Húc"],
    "da_nang_l2": ["Linh Ung Pagoda Son Tra", "Lady Buddha Da Nang"],
    "da_nang_l3": ["Japanese Covered Bridge Hoi An", "Chùa Cầu Hội An"],
    "tp_hcm_l1": ["Ben Thanh Market exterior", "Chợ Bến Thành"],
    "tp_hcm_l2": ["Independence Palace Ho Chi Minh", "Reunification Palace Ho Chi Minh"],
    "tp_hcm_l3": ["Landmark 81 Ho Chi Minh"],
    "cuc_nam": ["Mũi Cà Mau", "Mui Ca Mau", "Dat Mui"],
    "cuc_tay": ["Mốc 0 A Pa Chải", "Sín Thầu Điện Biên", "A Pa Chai", "Apachai"],
    "cuc_dong": ["Mũi Đôi", "Mui Doi", "Cực Đông Mũi Đôi", "Mui Doi Khanh Hoa"],
    "sb_noi_bai": ["Noi Bai International Airport", "Sân bay Nội Bài"],
    "sb_da_nang": ["Da Nang International Airport", "Sân bay Đà Nẵng"],
    "sb_cam_ranh": ["Cam Ranh International Airport", "Sân bay Cam Ranh"],
    "sb_tan_son_nhat": ["Tan Son Nhat International Airport", "Sân bay Tân Sơn Nhất"],
    "da_nang_l1": ["Cu Lao Cham", "Cù Lao Chàm", "Chùa Hải Tạng"],
    "quang_tri_l1": ["Quang Tri Citadel", "Thành cổ Quảng Trị"],
    "quang_tri_l2": ["Truong Son Cemetery", "Nghĩa trang liệt sĩ Trường Sơn"],
    "quang_tri_l3": ["Son Doong Cave", "Hang Sơn Đoòng"],
    "ca_mau_l1": ["Nhà Công tử Bạc Liêu", "Công tử Bạc Liêu", "Cong Tu Bac Lieu House"],
    "ca_mau_l2": ["Điện gió Bạc Liêu", "Bac Lieu wind", "Bac Lieu"],
    "ca_mau_l3": ["Chùa Xiêm Cán", "Xiem Can Pagoda"],
    "an_giang_l1": ["Cổng Tam Quan Rạch Giá", "Tam Quan Rach Gia"],
    "an_giang_l2": ["Miếu Bà Chúa Xứ", "Ba Chua Xu Temple Chau Doc"],
    "an_giang_l3": ["Cầu Hôn Phú Quốc", "Kiss Bridge Phu Quoc", "Sunset Town Phu Quoc"],
    "can_tho_l1": ["Nhà cổ Bình Thủy", "Binh Thuy ancient house", "Binh Thuy house"],
    "can_tho_l2": ["Chùa Dơi Sóc Trăng", "Chua Doi Soc Trang", "Wat Mahatup"],
    "can_tho_l3": ["Chợ nổi Cái Răng", "Cai Rang floating market", "Cầu đi bộ Ninh Kiều"],
    "vinh_long_l1": ["Lò gạch Mang Thít", "Mang Thit brick kiln", "Vinh Long brick kiln"],
    "vinh_long_l2": ["Chùa Âng Trà Vinh", "Chua Ang Tra Vinh"],
    "vinh_long_l3": ["Cầu Mỹ Thuận", "My Thuan Bridge"],
    "dong_thap_l1": ["Chùa Vĩnh Tràng", "Vinh Trang Pagoda"],
    "dong_thap_l2": ["Nhà cổ Huỳnh Thủy Lê", "Huynh Thuy Le House"],
    "dong_thap_l3": ["Lăng Nguyễn Sinh Sắc", "Nguyen Sinh Sac Cao Lanh"],
    "tay_ninh_l1": ["Tháp Bình Thạnh Tây Ninh", "Binh Thanh Tower"],
    "tay_ninh_l2": ["Tòa Thánh Tây Ninh", "Cao Dai Holy See Tay Ninh"],
    "tay_ninh_l3": ["Phật Bà Tây Bổ Đà Sơn", "Tượng Phật Bà Núi Bà Đen", "Tay Bo Da Son"],
    "dong_nai_l1": ["Văn miếu Trấn Biên", "Van Mieu Tran Bien"],
    "dong_nai_l2": ["Tượng đài Chiến thắng Đồng Xoài", "Chiến thắng Đồng Xoài", "Đồng Xoài", "Dong Xoai"],
    "dong_nai_l3": ["Thủy điện Trị An", "Hồ Trị An", "Đập Trị An", "Tri An Dam"],
    "lam_dong_l1": ["Tháp Pô Sah Inư", "Po Sah Inu", "Poshanu Cham Tower"],
    "lam_dong_l2": ["Ga Đà Lạt", "Da Lat Railway Station"],
    "lam_dong_l3": ["Quảng trường Lâm Viên", "Lam Vien Square Da Lat"],
    "dak_lak_l1": ["Tháp Nhạn Tuy Hòa", "Thap Nhan Phu Yen"],
    "dak_lak_l2": ["Tháp Nghinh Phong", "Nghinh Phong Tuy Hòa", "Nghinh Phong Tower"],
    "dak_lak_l3": ["Bảo tàng Thế giới Cà phê", "Thế giới Cà phê", "World Coffee Museum"],
    "gia_lai_l1": ["Tháp Đôi Quy Nhơn", "Tháp Đôi Bình Định", "Thap Doi"],
    "gia_lai_l2": ["Tượng đài Quang Trung", "Bảo tàng Quang Trung Tây Sơn", "Quang Trung Museum"],
    "gia_lai_l3": ["Quảng trường Đại Đoàn Kết", "Nhà rông Tây Nguyên", "Pleiku Dai Doan Ket"],
    "phu_tho_l1": ["Tháp Bình Sơn", "Binh Son Tower Vinh Phuc"],
    "phu_tho_l2": ["Thủy điện Hòa Bình", "Tượng đài Bác Hồ Hòa Bình", "Hoa Binh Dam"],
    "phu_tho_l3": ["Đền Hùng Phú Thọ", "Cổng Đền Hùng", "Hung Kings Temple Phu Tho"],
    "son_la_l1": ["Cầu Pá Uôn", "Pa Uon Bridge", "Quỳnh Nhai Sơn La"],
    "son_la_l2": ["Nhà tù Sơn La", "Di tích nhà tù Sơn La", "Son La Prison"],
    "son_la_l3": ["Thủy điện Sơn La", "Son La Dam", "Son La Hydropower"],
    "dien_bien_l1": ["Cầu Mường Thanh", "Muong Thanh Bridge", "Pont de Muong Thanh"],
    "dien_bien_l2": ["Hầm Đờ Cát", "De Castries bunker", "Hầm De Castries"],
    "dien_bien_l3": ["Tượng đài Chiến thắng Điện Biên Phủ", "Dien Bien Phu Victory Monument"],
    "lai_chau_l1": ["Bia Lê Lợi", "Đền vua Lê Thái Tổ Lai Châu", "Le Loi stele"],
    "lai_chau_l2": ["Cầu kính Rồng Mây", "Ô Quy Hồ", "O Quy Ho pass Lai Chau"],
    "lai_chau_l3": ["Tượng đài Bác Hồ Lai Châu", "Quảng trường Nhân dân Lai Châu"],
    "lao_cai_l1": ["Nhà thờ đá Sa Pa", "Nhà thờ Sa Pa", "Sapa Church"],
    "lao_cai_l2": ["Cáp treo Fansipan", "Fansipan cable car station"],
    "lao_cai_l3": ["Đỉnh Fansipan 3143m", "Đại tượng Phật Fansipan", "Fansipan summit"],
    "tuyen_quang_l1": ["Thành nhà Mạc Tuyên Quang", "Thành cổ Tuyên Quang", "Thanh Nha Mac Tuyen Quang"],
    "tuyen_quang_l2": ["Dinh thự họ Vương", "Dinh Vua Mèo", "Vuong Mansion Dong Van"],
    "tuyen_quang_l3": ["Đình Tân Trào", "Lán Nà Nưa", "Khu di tích Tân Trào"],
    "cao_bang_l1": ["Chùa Phật Tích Trúc Lâm Bản Giốc", "Chùa Bản Giốc", "Truc Lam Ban Gioc"],
    "cao_bang_l2": ["Thác Bản Giốc", "Ban Gioc Waterfall"],
    "cao_bang_l3": ["Hang Cốc Bó", "Suối Lê Nin Pác Bó", "Coc Bo Cave Pac Bo"],
    "thai_nguyen_l1": ["Bảo tàng Văn hóa các dân tộc Việt Nam", "Bảo tàng Thái Nguyên", "Museum of Cultures of Vietnam's Ethnic Groups"],
    "thai_nguyen_l2": ["ATK Định Hóa", "Đồi Phong Tướng", "Nhà tưởng niệm Bác Hồ Định Hóa"],
    "thai_nguyen_l3": ["Hồ Ba Bể", "Đảo Bà Góa Ba Bể", "Ba Be Lake"],
    "lang_son_l1": ["Đền Kỳ Cùng", "Cầu Kỳ Cùng Lạng Sơn", "Ky Cung Lang Son"],
    "lang_son_l2": ["Hòn Vọng Phu Lạng Sơn", "Nàng Tô Thị", "Thành nhà Mạc Lạng Sơn", "Tam Thanh Lang Son"],
    "lang_son_l3": ["Cửa khẩu Hữu Nghị", "Huu Nghi Border Gate"],
    "bac_ninh_l1": ["Chùa Vĩnh Nghiêm Bắc Giang", "Chùa Vĩnh Nghiêm", "Vinh Nghiem Pagoda"],
    "bac_ninh_l2": ["Tháp Hòa Phong Chùa Dâu", "Chùa Dâu Bắc Ninh", "Dau Pagoda"],
    "bac_ninh_l3": ["Thủy đình Đền Đô", "Đền Đô Bắc Ninh", "Den Do Bac Ninh"],
    "hung_yen_l1": ["Văn miếu Xích Đằng", "Van Mieu Xich Dang"],
    "hung_yen_l2": ["Đền Đa Hòa", "Den Da Hoa Hung Yen"],
    "hung_yen_l3": ["Chùa Keo Thái Bình", "Gác chuông Chùa Keo", "Keo Pagoda"],
    "hai_phong_l1": ["Nhà hát lớn Hải Phòng", "Hai Phong Opera House"],
    "hai_phong_l2": ["Đền Kiếp Bạc", "Kiep Bac Temple Hai Duong"],
    "hai_phong_l3": ["Bạch Đằng Giang", "Bãi cọc Bạch Đằng", "Khu di tích Bạch Đằng Giang", "Bach Dang River"],
    "quang_ninh_l1": ["Bảo tàng Quảng Ninh", "Quang Ninh Museum"],
    "quang_ninh_l2": ["Chùa Đồng Yên Tử", "Dong Pagoda Yen Tu"],
    "quang_ninh_l3": ["Hòn Trống Mái", "Trong Mai", "Hon Ga Choi", "Fighting Cock Ha Long"],
    "ninh_binh_l1": ["Tháp Phổ Minh", "Chùa Phổ Minh", "Pho Minh"],
    "ninh_binh_l2": ["Bảo tháp Bái Đính", "Bai Dinh Stupa", "Chùa Bái Đính Ninh Bình"],
    "ninh_binh_l3": ["Hành cung Vũ Lâm", "Tràng An Ninh Bình", "Trang An karst Ninh Binh"],
    "thanh_hoa_l1": ["Cầu Hàm Rồng", "Ham Rong Bridge Thanh Hoa"],
    "thanh_hoa_l2": ["Lam Kinh", "Chính điện Lam Kinh", "Khu di tích Lam Kinh"],
    "thanh_hoa_l3": ["Thành nhà Hồ", "Cổng Nam Thành nhà Hồ", "Ho Dynasty Citadel"],
    "nghe_an_l1": ["Thành cổ Vinh", "Cổng Tiền Môn Thành cổ Vinh", "Vinh Citadel"],
    "nghe_an_l2": ["Tượng đài Bác Hồ Quảng trường Hồ Chí Minh Vinh", "Ho Chi Minh Square Vinh"],
    "nghe_an_l3": ["Làng Sen", "Khu di tích Kim Liên", "Nhà Bác Hồ Kim Liên"],
    "ha_tinh_l1": ["Khu lưu niệm Nguyễn Du", "Nguyễn Du Tiên Điền", "Nguyen Du Ha Tinh"],
    "ha_tinh_l2": ["Chùa Hương Tích Hà Tĩnh", "Huong Tich Pagoda Can Loc"],
    "ha_tinh_l3": ["Ngã ba Đồng Lộc", "Tháp chuông Ngã ba Đồng Lộc", "Dong Loc Junction"],
    "hue_l1": ["Cầu Trường Tiền", "Truong Tien Bridge Hue"],
    "hue_l2": ["Tháp Phước Duyên Chùa Thiên Mụ", "Thien Mu Pagoda Hue"],
    "hue_l3": ["Ngọ Môn", "Meridian Gate", "Ngo Mon Hue"],
    "quang_ngai_l1": ["Nhà thờ gỗ Kon Tum", "Kon Tum Wooden Church"],
    "quang_ngai_l2": ["Hải đăng Lý Sơn", "Cổng Tò Vò Lý Sơn", "Ly Son Lighthouse"],
    "quang_ngai_l3": ["Tượng đài Hải đội Hoàng Sa", "Hải đội Hoàng Sa", "Đội Hoàng Sa"],
    "khanh_hoa_l1": ["Tháp Pô Klong Garai", "Po Klong Garai Phan Rang"],
    "khanh_hoa_l2": ["Tháp Trầm Hương Nha Trang", "Tram Huong Tower Nha Trang"],
    "khanh_hoa_l3": ["Tháp Bà Ponagar", "Po Nagar Nha Trang"],
}

WRONG_MAIN_IDS = {
    "quang_ngai_l2", "tay_ninh_l3", "ninh_binh_l2", "ninh_binh_l3",
    "thanh_hoa_l2", "phu_tho_l3", "cao_bang_l3", "thai_nguyen_l1",
    "bac_ninh_l3", "dong_thap_l3", "lang_son_l2", "hue_l3",
    "nghe_an_l1",
}

REJECT_TITLE_RE = re.compile(
    r"(188\d|189\d|190\d|191\d|192\d|193\d|tonkin|autochrome|salles|btv1b|postal|stamp|seal|logo|flag_of|coat_of_arms|map_of|diagram|plan_of|drawing|sketch|illustration|coin|banknote|vissan|thuc_pham|meat|inside|long_ho|long_hồ)",
    re.IGNORECASE,
)


def _get_with_retry(url: str, params: dict[str, Any] | None = None, timeout: int = 20, retries: int = 4) -> requests.Response:
    last_exc: Exception | None = None
    for attempt in range(retries):
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
            if resp.status_code in (429, 502, 503):
                time.sleep(2.2 * (attempt + 1))
                continue
            return resp
        except requests.RequestException as exc:
            last_exc = exc
            time.sleep(1.5 * (attempt + 1))
    if last_exc:
        raise last_exc
    return requests.get(url, params=params, headers=HEADERS, timeout=timeout)


def clean_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", txt).strip()


def license_score(lic_name: str) -> int:
    s = (lic_name or "").lower()
    if "cc0" in s or "public domain" in s or "pd-" in s:
        return 4
    if "cc by-sa" in s:
        return 2
    if "cc by" in s:
        return 3
    return 0


def parse_pages_to_candidates(pages: list[dict[str, Any]], query_label: str, priority_bonus: float = 0.0) -> list[dict[str, Any]]:
    out = []
    for p in pages:
        title = p.get("title", "")
        if not title or REJECT_TITLE_RE.search(title):
            continue
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = (ii.get("mime") or "").lower()
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = int(ii.get("width") or 0)
        h = int(ii.get("height") or 0)
        if w < 600 or h < 420:
            continue
        ratio = w / max(1, h)
        if ratio < 0.42 or ratio > 2.6:
            continue
        meta = ii.get("extmetadata") or {}
        lic_short = clean_html((meta.get("LicenseShortName") or {}).get("value", ""))
        l_score = license_score(lic_short)
        if l_score == 0:
            continue
        artist = clean_html((meta.get("Artist") or {}).get("value", "")) or "Wikimedia Commons contributor"
        lic_url = (meta.get("LicenseUrl") or {}).get("value", "")
        dl_url = ii.get("thumburl") or ii.get("url")
        if not dl_url:
            continue
        res_score = min(3.0, (w * h) / (1280 * 800))
        aspect_bonus = 1.5 if 0.7 <= ratio <= 1.85 else 0.5
        out.append({
            "title": title,
            "pageUrl": ii.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{title.replace(' ', '_')}",
            "downloadUrl": dl_url,
            "origUrl": ii.get("url"),
            "width": w,
            "height": h,
            "mime": mime,
            "artist": artist,
            "license": lic_short,
            "licenseUrl": lic_url,
            "score": priority_bonus + l_score * 3 + res_score + aspect_bonus,
            "query": query_label,
        })
    return out


def fetch_exact_commons_files(file_titles: list[str]) -> list[dict[str, Any]]:
    if not file_titles:
        return []
    params = {
        "action": "query",
        "titles": "|".join(file_titles),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1280,
        "format": "json",
    }
    resp = _get_with_retry(WIKI_API, params=params, timeout=20)
    resp.raise_for_status()
    pages = list((resp.json().get("query") or {}).get("pages", {}).values())
    return parse_pages_to_candidates(pages, "curated_wikimedia_file", priority_bonus=15.0)


def query_wikimedia_candidates(query: str, limit: int = 12) -> list[dict[str, Any]]:
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1280,
        "format": "json",
    }
    resp = _get_with_retry(WIKI_API, params=params, timeout=20)
    resp.raise_for_status()
    pages = list((resp.json().get("query") or {}).get("pages", {}).values())
    return parse_pages_to_candidates(pages, query, priority_bonus=0.0)


def is_color_photo(img: Image.Image) -> bool:
    rgb = img.convert("RGB").resize((96, 96))
    pixels = list(rgb.get_flattened_data() if hasattr(rgb, "get_flattened_data") else rgb.getdata())
    sat_sum = 0.0
    for r, g, b in pixels:
        mx = max(r, g, b)
        mn = min(r, g, b)
        if mx > 0:
            sat_sum += (mx - mn) / mx
    return (sat_sum / len(pixels)) >= 0.038


def fetch_wiki_article_files(page_title: str, lang: str = "vi") -> list[str]:
    """Lấy danh sách tên tệp File:... trên Wikimedia Commons được nhúng trong bài Wikipedia."""
    try:
        r = _get_with_retry(
            f"https://{lang}.wikipedia.org/w/api.php",
            params={"action": "query", "titles": page_title, "prop": "images", "imlimit": 24, "format": "json"},
            timeout=15,
        )
        if r.status_code != 200:
            return []
        pages = (r.json().get("query") or {}).get("pages") or {}
        out: list[str] = []
        for p in pages.values():
            for im in p.get("images") or []:
                t = im.get("title", "")
                if any(t.lower().endswith(ext) for ext in (".jpg", ".jpeg", ".png")):
                    if not REJECT_TITLE_RE.search(t) and "commons-logo" not in t.lower() and "ambox" not in t.lower() and "flag" not in t.lower():
                        # Chuẩn hóa sang namespace File:
                        if ":" in t:
                            out.append("File:" + t.split(":", 1)[1])
                        else:
                            out.append(t)
        return out[:15]
    except Exception:
        return []


def fetch_for_id(item: dict[str, Any], max_images: int = 3) -> dict[str, Any]:
    lid = item["id"]
    out_dir = REFS_ROOT / lid
    out_dir.mkdir(parents=True, exist_ok=True)

    # Đọc hồ sơ cũ (chỉ xóa trước khi thử tải nếu id nằm trong WRONG_MAIN_IDS)
    existing_imgs: list[dict[str, Any]] = []
    src_path = out_dir / "source.json"
    if lid in WRONG_MAIN_IDS:
        for old in list(out_dir.glob("ref_*.jpg")) + list(out_dir.glob("ref_*.png")):
            try:
                old.unlink()
            except OSError:
                pass
    elif src_path.exists():
        try:
            old_sj = json.loads(src_path.read_text(encoding="utf-8"))
            for im in old_sj.get("images") or []:
                if im.get("file") and (out_dir / im["file"]).exists():
                    existing_imgs.append(im)
        except Exception:
            existing_imgs = []

    all_candidates: dict[str, dict[str, Any]] = {}
    if lid in CURATED_FILES:
        try:
            for c in fetch_exact_commons_files(CURATED_FILES[lid]):
                all_candidates[c["title"]] = c
        except Exception as exc:
            print(f"[warn] {lid} curated files: {exc}")

    wiki_files: list[str] = []
    for wp in CURATED_WIKI_PAGES.get(lid, []):
        wiki_files.extend(fetch_wiki_article_files(wp, lang="vi"))
        time.sleep(0.25)
    for wp in CURATED_EN_WIKI_PAGES.get(lid, []):
        wiki_files.extend(fetch_wiki_article_files(wp, lang="en"))
        time.sleep(0.25)
    if wiki_files:
        wiki_files = list(dict.fromkeys(wiki_files))
        try:
            for i in range(0, len(wiki_files), 15):
                for c in fetch_exact_commons_files(wiki_files[i : i + 15]):
                    if c["title"] not in all_candidates or c["score"] > all_candidates[c["title"]]["score"]:
                        c["score"] += 8.0
                        c["query"] = "wikipedia_article_image"
                        all_candidates[c["title"]] = c
        except Exception as exc:
            print(f"[warn] {lid} wiki images: {exc}")

    queries = CURATED_QUERIES.get(lid) or [item.get("referenceQuery") or item.get("name") or lid]
    for q in queries:
        try:
            for c in query_wikimedia_candidates(q, limit=10):
                if c["title"] not in all_candidates or c["score"] > all_candidates[c["title"]]["score"]:
                    all_candidates[c["title"]] = c
        except Exception as exc:
            print(f"[warn] {lid} query '{q}': {exc}")
        time.sleep(0.45)

    ranked = sorted(all_candidates.values(), key=lambda x: x["score"], reverse=True)
    existing_titles = {im.get("title") for im in existing_imgs if im.get("title")}
    downloaded: list[tuple[Image.Image, dict[str, Any]]] = []

    for cand in ranked:
        if len(downloaded) >= max_images:
            break
        if len(existing_imgs) > 0 and cand["title"] in existing_titles:
            continue
        try:
            r = _get_with_retry(cand["downloadUrl"], timeout=25)
            if r.status_code != 200 or len(r.content) < 8000:
                continue
            img = Image.open(io.BytesIO(r.content))
            img.load()
            if not is_color_photo(img):
                continue
            if img.mode != "RGB":
                img = img.convert("RGB")
            img.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
            downloaded.append((img, {
                "title": cand["title"],
                "pageUrl": cand["pageUrl"],
                "origUrl": cand["origUrl"],
                "artist": cand["artist"],
                "license": cand["license"],
                "licenseUrl": cand["licenseUrl"],
                "commercialOk": True,
                "usage": "wikimedia-open-license",
                "width": img.width,
                "height": img.height,
                "query": cand["query"],
            }))
            time.sleep(0.35)
        except Exception as exc:
            print(f"[warn] tải {cand['title']} lỗi: {exc}")

    # Bảo toàn ảnh cũ nếu lần tải mới không đủ nhiều hơn (trừ WRONG_MAIN_IDS đã xóa ở trên)
    saved: list[dict[str, Any]] = []
    if existing_imgs and len(downloaded) < max_images:
        saved = list(existing_imgs)
        next_idx = len(saved) + 1
        for img, meta in downloaded:
            if len(saved) >= max_images:
                break
            file_name = f"ref_{next_idx:02d}.jpg"
            next_idx += 1
            img.save(out_dir / file_name, format="JPEG", quality=90, optimize=True)
            saved.append({"file": file_name, **meta})
    elif downloaded:
        for old in list(out_dir.glob("ref_*.jpg")) + list(out_dir.glob("ref_*.png")):
            try:
                old.unlink()
            except OSError:
                pass
        for idx, (img, meta) in enumerate(downloaded[:max_images], start=1):
            file_name = f"ref_{idx:02d}.jpg"
            img.save(out_dir / file_name, format="JPEG", quality=90, optimize=True)
            saved.append({"file": file_name, **meta})

    source_meta = {
        "id": lid,
        "name": item.get("name", lid),
        "queries": queries,
        "refCount": len(saved),
        "images": saved,
    }
    src_path.write_text(
        json.dumps(source_meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[fetch_refs] {lid}: đã lưu {len(saved)}/{max_images} ảnh -> {out_dir}")
    return source_meta


def has_valid_source(lid: str, min_imgs: int = 2) -> bool:
    out_dir = REFS_ROOT / lid
    src = out_dir / "source.json"
    if not src.exists():
        return False
    try:
        sj = json.loads(src.read_text(encoding="utf-8"))
        imgs = sj.get("images") or []
        if len(imgs) < min_imgs:
            return False
        for im in imgs:
            if not (im.get("file") and im.get("artist") and im.get("license") and im.get("pageUrl")):
                return False
            if not (out_dir / im["file"]).exists():
                return False
        return True
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description="Thu thập ảnh tham chiếu Wikimedia Commons cho 122 mô hình 3D.")
    parser.add_argument("--ids", help="Danh sách id cách nhau dấu phẩy")
    parser.add_argument("--batch", help="Mã đợt (vd: batch_1)")
    parser.add_argument("--pilot", action="store_true", help="Chỉ lấy 8 công trình chạy thử Đợt 1")
    parser.add_argument("--fill-missing", action="store_true", help="Bổ sung toàn bộ mô hình đang hoạt động thiếu ảnh (<2) hoặc thiếu source.json hoặc chụp sai phần chính")
    parser.add_argument("--max", type=int, default=3, help="Số ảnh tối đa mỗi công trình")
    args = parser.parse_args()

    tracker = json.loads(TRACKER_PATH.read_text(encoding="utf-8"))
    models = tracker["models"]

    if args.ids:
        want = {s.strip() for s in args.ids.split(",") if s.strip()}
        selected = [m for m in models if m["id"] in want]
    elif args.fill_missing:
        selected = [
            m for m in models
            if m.get("status") in ("done", "pilot_done")
            and (m["id"] in WRONG_MAIN_IDS or not has_valid_source(m["id"], min_imgs=2))
        ]
    elif args.pilot:
        selected = [m for m in models if m.get("isPilot")]
    elif args.batch:
        selected = [m for m in models if m.get("batch") == args.batch]
    else:
        selected = [m for m in models if m.get("isPilot")]

    if not selected:
        print("[fetch_refs] Không có mục nào cần bổ sung thêm.")
        return

    print(f"[fetch_refs] Bắt đầu thu thập {len(selected)} địa danh...")
    for m in selected:
        fetch_for_id(m, max_images=args.max)


if __name__ == "__main__":
    main()
