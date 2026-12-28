#!/usr/bin/env python3
"""Nội dung riêng cho trang thành phố: món quen của từng nơi và các nơi gần nhau (dùng trong seo/build.py).
DAC_SAN: món gắn với địa phương được biết rộng rãi; (tên hiện, slug /mon/ nếu có công thức)."""

DAC_SAN = {
    "ha-noi": [("phở bò", "pho-bo-tai"), ("bún chả", "bun-cha-ha-noi"), ("bún đậu mắm tôm", "bun-dau-mam-tom"), ("bánh cuốn Thanh Trì", "banh-cuon-nong"), ("chả cá", "cha-ca-ha-noi"), ("xôi xéo", "xoi-xeo")],
    "tp-hcm": [("cơm tấm", "com-tam-suon-bi-cha"), ("hủ tiếu Nam Vang", "hu-tieu-nam-vang"), ("bún thịt nướng", "bun-thit-nuong"), ("bánh mì thịt", "banh-mi-thit"), ("phá lấu", "pha-lau-bo")],
    "da-nang": [("mì Quảng", "mi-quang"), ("bánh tráng cuốn thịt heo", "banh-trang-cuon-thit-heo"), ("bún chả cá", "bun-cha-ca"), ("bánh xèo", "banh-xeo")],
    "hoi-an": [("cao lầu", "cao-lau"), ("cơm gà Hội An", "com-ga-hoi-an"), ("mì Quảng", "mi-quang"), ("bánh mì", "")],
    "hue": [("bún bò Huế", "bun-bo-hue"), ("cơm hến", "com-hen"), ("bánh bèo", "banh-beo"), ("bánh khoái", "banh-khoai"), ("chè Huế", "")],
    "hai-phong": [("bánh đa cua", "banh-da-cua"), ("bánh mì cay", ""), ("nem cua bể", "nem-cua-be")],
    "quang-ninh": [("chả mực", "cha-muc"), ("bún bề bề", "bun-be-be"), ("sữa chua trân châu Hạ Long", "sua-chua-tran-chau")],
    "hai-duong": [("bún cá rô đồng", "bun-ca-ro-dong"), ("bánh đậu xanh", "banh-dau-xanh")],
    "ninh-binh": [("phở bò Nam Định", "pho-bo-nam-dinh"), ("bánh xíu páo", "")],
    "thai-nguyen": [("cơm lam", "com-lam"), ("bánh chưng Bờ Đậu", "")],
    "bac-ninh": [("nem Bùi", ""), ("bánh phu thê", "")],
    "thanh-hoa": [("nem chua", ""), ("bánh cuốn", ""), ("bánh khoái tép", "")],
    "vinh": [("cháo lươn", "chao-luon"), ("súp lươn", "sup-luon"), ("bánh mướt", "")],
    "quang-ngai": [("don", ""), ("ram bắp", "ram-bap"), ("cá bống sông Trà", "")],
    "gia-lai": [("bánh xèo tôm nhảy", ""), ("bún chả cá", "bun-cha-ca"), ("bánh hỏi lòng heo", "banh-hoi-long-heo"), ("nem chợ Huyện", "")],
    "tuy-hoa": [("bánh canh hẹ", "banh-canh-cha-ca"), ("bánh hỏi lòng heo", "banh-hoi-long-heo"), ("mắt cá ngừ đại dương", "")],
    "khanh-hoa": [("nem nướng Ninh Hòa", "nem-nuong-nha-trang"), ("bún sứa", "bun-sua-nha-trang"), ("bún chả cá", "bun-cha-ca"), ("bánh căn", "banh-can")],
    "phan-rang": [("bánh căn", "banh-can"), ("bánh canh chả cá", "banh-canh-cha-ca"), ("cơm gà Phan Rang", "com-ga-phan-rang")],
    "phan-thiet": [("bánh căn", "banh-can"), ("lẩu thả", "lau-tha"), ("bánh canh chả cá", "banh-canh-cha-ca"), ("bánh xèo", "banh-xeo")],
    "lam-dong": [("lẩu gà lá é", "lau-ga-la-e"), ("bánh căn", "banh-can"), ("bánh tráng nướng", "banh-trang-nuong"), ("nem nướng", "nem-nuong-nha-trang"), ("kem bơ", "kem-bo")],
    "dak-lak": [("bún đỏ", "bun-do"), ("bò một nắng", ""), ("cà phê Buôn Ma Thuột", "")],
    "dong-nai": [("gỏi cá Biên Hòa", ""), ("gỏi bưởi Tân Triều", "goi-buoi-tom-thit")],
    "vung-tau": [("bánh khọt", "banh-khot"), ("lẩu cá đuối", "lau-ca-duoi")],
    "tay-ninh": [("bánh canh Trảng Bàng", "banh-canh-trang-bang"), ("bánh tráng phơi sương", "")],
    "my-tho": [("hủ tiếu Mỹ Tho", "hu-tieu-my-tho")],
    "can-tho": [("lẩu mắm", "lau-mam"), ("bánh cống", "banh-cong"), ("nem nướng Cái Răng", ""), ("bún cá", "bun-ca")],
    "soc-trang": [("bún nước lèo", "bun-nuoc-leo"), ("bánh pía", ""), ("bánh cống", "banh-cong")],
    "tra-vinh": [("bún nước lèo", "bun-nuoc-leo"), ("bánh canh Bến Có", "")],
    "bac-lieu": [("bún bò cay", "bun-bo-cay"), ("bánh tằm bì", "banh-tam-bi")],
    "long-xuyen": [("bún cá", "bun-ca-long-xuyen"), ("cơm tấm Long Xuyên", "")],
    "an-giang": [("bún cá Long Xuyên", "bun-ca-long-xuyen")],
}

NHOM_GAN = [
    ["ha-noi", "ha-dong", "ha-noi-*"],
    ["tp-hcm", "ho-chi-minh-*", "di-an", "thuan-an", "thu-dau-mot"],
    ["da-nang", "da-nang-*", "hoi-an", "hue"],
    ["hai-phong", "hai-phong-*", "hai-duong", "quang-ninh"],
    ["ha-noi", "bac-ninh", "thai-nguyen", "hai-duong", "quang-ninh", "ninh-binh", "hai-phong", "thanh-hoa"],
    ["thanh-hoa", "vinh", "hue"],
    ["da-nang", "quang-ngai", "gia-lai", "tuy-hoa", "khanh-hoa"],
    ["khanh-hoa", "phan-rang", "phan-thiet", "lam-dong", "dak-lak", "tuy-hoa"],
    ["dong-nai", "vung-tau", "tay-ninh", "thu-dau-mot", "tp-hcm", "ho-chi-minh-thu-duc", "di-an", "phan-thiet"],
    ["can-tho", "can-tho-*", "vinh-long", "vi-thanh", "soc-trang"],
    ["can-tho", "vinh-long", "tra-vinh", "my-tho", "dong-thap", "long-xuyen", "an-giang", "soc-trang", "bac-lieu", "ca-mau", "vi-thanh"],
]


def gan(cid, co_trang):
    """Các nơi có trang nằm cùng nhóm với cid, giữ thứ tự, tối đa 16."""
    ra = []
    hop = lambda mau, x: x == mau or (mau.endswith("-*") and x.startswith(mau[:-1]))
    for g in NHOM_GAN:
        if any(hop(m, cid) for m in g):
            ra += [x for m in g for x in co_trang if hop(m, x) and x != cid and x not in ra]
    return list(dict.fromkeys(ra))[:16]
