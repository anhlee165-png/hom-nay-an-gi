"""Nối trang món, trang thành phố tới từng trang món Tết /tet/<món>/ (chỉ hiện trong mùa Tết 2027).

HOP: slug /mon/ -> món Tết hay ăn kèm hoặc nấu cùng nguyên liệu."""
import datetime, html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HET = datetime.date(2027, 2, 21)  # sau rằm tháng Giêng thì tự ẩn
GA, MANG, MIEN, HANH, NGAM, MON, KQ, KIEU, TET, DONG = (
    "ga-luoc", "canh-mang-kho-chan-gio", "mien-ga", "dua-hanh-muoi", "thit-heo-ngam-nuoc-mam",
    "dua-mon", "canh-kho-qua-don-thit", "cu-kieu-tom-kho", "banh-tet-nhan-dau-thit", "thit-dong")
HOP = {
    "banh-chung-mini": [HANH, DONG, TET], "xoi-gac": [GA, HANH], "xoi-ngu-sac": [GA, MANG], "xoi-xeo": [GA, HANH], "xoi-man-thap-cam": [GA, TET],
    "thit-kho-trung": [KIEU, KQ, TET], "gio-heo-ham-mang": [MANG, DONG], "canh-bong-tha": [MANG, GA, MIEN], "cha-gio": [HANH, KIEU],
    "gio-xao": [HANH, DONG], "nom-hoa-chuoi": [GA, MANG], "nom-su-hao": [GA, DONG], "kho-heo-xe-soi": [KIEU, NGAM], "mut-dua": [KIEU, TET],
    "goi-cuon": [NGAM, KIEU], "banh-trang-cuon-thit-heo": [NGAM, MON], "thit-luoc-mam-tom": [NGAM, HANH], "canh-bi-do": [KQ], "canh-chua-ca": [KQ],
    "sup-ga-nam": [MIEN, GA], "pho-ga": [GA, MIEN], "chan-ga-sa-tac": [GA], "com-ga-hoi-an": [GA], "com-ga-hai-nam": [GA], "goi-buoi-tom-thit": [KIEU],
    "tom-rim": [MON, KIEU], "thit-gac-bep-kho-toi-hanh": [HANH, DONG], "bun-moc": [MANG], "che-kho": [DONG, HANH], "goi-du-du": [MON], "ga-u-muoi": [GA],
}
BAC = "ha-noi ha-dong hai-phong quang-ninh hai-duong ninh-binh thai-nguyen bac-ninh thanh-hoa vinh".split()
TRUNG = "da-nang hoi-an hue quang-ngai quang-tri tuy-hoa khanh-hoa phan-rang phan-thiet gia-lai pleiku dak-lak lam-dong".split()


def _link(ds):
    ten = {}
    for k in json.load(open(os.path.join(ROOT, "seo", "cong_thuc_tet.json"), encoding="utf-8")):
        from build_mon import slugify
        ten[slugify(k)] = k
    return [(s, html.escape(ten[s])) for s in ds if s in ten]


def con_mua():
    return datetime.date.today() < HET


def cho_mon(slug):
    ds = _link(HOP.get(slug, [])) if con_mua() else []
    if not ds:
        return ""
    return ('<h2>Hợp mâm cỗ Tết</h2><ul class="links">' + "".join(f'<li><a href="/tet/{s}/">{t}</a></li>' for s, t in ds)
            + '</ul><p>Xem thêm <a href="/tet/mam-co/">mâm cỗ Tết ba miền</a>.</p>')


def cho_thanh_pho(cid, ten_tp):
    if not con_mua():
        return ""
    la = lambda xs: any(cid == x or cid.startswith(x + "-") for x in xs)
    ds = [GA, MANG, HANH, DONG, MIEN] if la(BAC) else [NGAM, MON, TET, GA] if la(TRUNG) else [KQ, KIEU, TET, NGAM]
    a = ", ".join(f'<a href="/tet/{s}/">{t[:1].lower() + t[1:]}</a>' for s, t in _link(ds))
    return (f'<h2>Tết này ở {html.escape(ten_tp)} tự nấu món gì?</h2><p>Nhiều quán nghỉ mấy ngày đầu năm, nên có sẵn vài món nhà làm: {a}. '
            f'Lên thực đơn ở <a href="/tet/">món Tết 2027</a>, mua đồ theo <a href="/tet/sam-tet/">lịch sắm Tết</a>.</p>')
