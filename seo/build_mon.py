#!/usr/bin/env python3
"""Dựng trang tĩnh /mon/<slug>/ cho mỗi món có video Linda / mèo gà (danh sách ở seo/mon_video.json).

Gọi từ seo/build.py (trả về danh sách url để đưa vào sitemap). Chạy riêng cũng được:
    python3 seo/build_mon.py
Mỗi trang: tên món, video (nếu có), đồ dùng/nguyên liệu mua trên Shopee (link tiếp thị liên kết),
quán giao món đó theo thành phố (ShopeeFood), nút mở app chọn món.
"""
import collections, hashlib, importlib.util, json, os, sys, unicodedata, re, html, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KENH = {
    "linda": ("Linda Làm Dâu Việt", "https://www.youtube.com/@lindalamdauviet"),
    "meoga": ("Cat & Rooster Kitchen", "https://www.youtube.com/channel/UCs0OvZV31W3AoVdltrebsjg"),
}
MAX_SHOPS = 30


def e(t):
    return html.escape(str(t), quote=True)


def norm(t):
    return unicodedata.normalize("NFC", t.lower()).replace("mỳ", "mì")


def slugify(t):
    t = unicodedata.normalize("NFD", t.lower()).replace("đ", "d")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def lc(t):
    return t[:1].lower() + t[1:]


def yt_id(u):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([A-Za-z0-9_-]{6,})", u or "")
    return m.group(1) if m else None


def thoi_gian(p):
    return f"{p} phút" if p < 60 else f"{p // 60} giờ" + (f" {p % 60} phút" if p % 60 else "")


def cho_text(ct):
    """Thời gian ngâm, ủ, chờ đông (trường "cho_ngay"; món Tết ghi sẵn chữ ở "cho") nói riêng với thời gian tay làm."""
    c = ct.get("cho_ngay")
    if isinstance(ct.get("cho"), str):
        return lc(ct["cho"])
    if not c:
        return ""
    return f"thêm {c} ngày chờ ngấm" if c >= 1 else "thêm thời gian ngâm hoặc để qua đêm"


# trang gom món (đường dẫn, tên, mô tả, điều kiện lọc)
NHOM = [
    ("mon-tet", "Món Tết dễ làm ở nhà", "Dưa hành, thịt đông, củ kiệu, xôi gấc và các món mâm cỗ, món nào cũng có định lượng và từng bước.", lambda n, c, m: m.get("tet") or n in ("Bánh chưng", "Thịt kho trứng", "Chả giò", "Giò heo hầm măng", "Xôi ngũ sắc", "Nộm hoa chuối", "Khô heo xé sợi")),
    ("nau-nhanh-30-phut", "Món nấu nhanh dưới 30 phút", "Tan làm về vẫn kịp bữa tối. Các món xong trong 30 phút, xếp từ nhanh nhất.", lambda n, c, m: c["phut"] <= 30 and not c.get("cho_ngay") and ({"trua", "toi"} & set(c["bua"]))),
    ("mon-an-sang", "Món ăn sáng tự nấu", "Phở, bún, xôi, cháo và bánh mì nấu tại nhà, kèm thời gian và mức độ khó.", lambda n, c, m: "sang" in c["bua"]),
    ("mon-tu-thit-bo", "Món ngon từ thịt bò", "Kho, xào, hầm hay cuốn lá lốt: các món bò Việt có định lượng rõ ràng.", lambda n, c, m: any("bò" in x[0].lower() and x[2] == "t" for x in c["nl"])),
    ("mon-ca-tom", "Món cá, tôm, hải sản", "Canh chua, cá kho, tôm rim và các món từ cua, mực, sò.", lambda n, c, m: any(re.search(r"(^|\s)(cá|tôm|cua|mực|sò|trai)(\s|$)", x[0].lower()) and x[2] == "t" for x in c["nl"][:2])),
    ("che-banh-an-vat", "Chè, bánh và món ăn vặt", "Chè, bánh dân gian, sinh tố và món nhâm nhi cho cả nhà.", lambda n, c, m: "vat" in c["bua"]),
]


def cong_thuc(ten, ct):
    """Khối công thức: nguyên liệu + từng bước (seo/cong_thuc.json, cùng dữ liệu với app Hôm nay ăn gì)."""
    nhom = {"t": "Chính", "g": "Gạo, bún, bột", "k": "Đồ khác", "r": "Rau, đồ thơm", "v": "Gia vị"}
    nl = ""
    for k, nhan in nhom.items():
        xs = [x for x in ct["nl"] if x[2] == k]
        if xs:
            nl += f"<p style=\"margin:10px 0 4px\"><b>{nhan}</b></p><ul style=\"margin:0;padding-left:20px\">" + \
                  "".join(f"<li>{e(a)}: {e(b)}</li>" for a, b, _ in xs) + "</ul>"
    buoc = "".join(f'<li id="buoc-{i}" style="margin:0 0 10px">{e(b)}</li>' for i, b in enumerate(ct["buoc"], 1))
    return (f'<h2 id="cong-thuc">Cách làm {e(lc(ten))}</h2>'
            f'<p style="color:var(--mute)">Khoảng {thoi_gian(ct["phut"])}{", " + cho_text(ct) if ct.get("cho_ngay") else ""} · Độ khó: {e(ct["kho"].lower())} · Món {e(ct["vung"][:1].lower() + ct["vung"][1:] if ct["vung"].startswith("miền") else ct["vung"])}</p>'
            f'<div class="card"><h3 style="margin:0">Nguyên liệu</h3>{nl}</div>'
            f'<div class="card"><h3 style="margin:0 0 8px">Các bước</h3><ol style="margin:0;padding-left:22px">{buoc}</ol></div>'
            + (f'<div class="card"><h3 style="margin:0 0 6px">Mẹo nhỏ</h3><p style="margin:0">{e(ct["meo"])}</p></div>' if ct.get("meo") else ""))


def ld_cong_thuc(ten, path, desc, ct, vid, anh=None, ngay=None, dai=None):
    r = {"@context": "https://schema.org", "@type": "Recipe", "name": ten, "description": desc,
         "url": "https://homnayangi.xyz" + path, "author": {"@type": "Organization", "name": "Hôm nay ăn gì"},
         "totalTime": f"PT{ct['phut'] + round(ct.get('cho_ngay', 0) * 1440)}M", "recipeCuisine": "Việt Nam",
         "recipeIngredient": [f"{a}: {b}" for a, b, _ in ct["nl"]],
         "recipeInstructions": [{"@type": "HowToStep", "position": i, "text": b,
                                 "url": f"https://homnayangi.xyz{path}#buoc-{i}"} for i, b in enumerate(ct["buoc"], 1)]}
    if anh:
        r["image"] = [urllib.parse.urljoin("https://homnayangi.xyz", anh)]
    elif vid:
        r["image"] = [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"]
    if vid and ngay:  # chỉ khai video khi biết ngày đăng thật (Google bắt buộc uploadDate)
        r["video"] = {"@type": "VideoObject", "name": f"Cách làm {lc(ten)}", "description": desc,
                      "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"], "uploadDate": ngay,
                      "embedUrl": f"https://www.youtube.com/embed/{vid}", **({"duration": dai} if dai else {})}
    return r


def anh_commons(x):
    """Ảnh giấy phép tự do trên Wikimedia Commons (seo/anh_tu_do.json): địa chỉ ảnh, cỡ hiển thị, dòng ghi nguồn bắt buộc."""
    ten = unicodedata.normalize("NFC", x["tep"]).replace(" ", "_")
    m, q = hashlib.md5(ten.encode()).hexdigest(), urllib.parse.quote(ten)
    goc = "https://upload.wikimedia.org/wikipedia/commons/"
    w, h = x["w"], x["h"]
    if w > 1280:
        url, h, w = f"{goc}thumb/{m[0]}/{m[:2]}/{q}/1280px-{q}", round(h * 1280 / w), 1280
    else:
        url = f"{goc}{m[0]}/{m[:2]}/{q}"
    gp = x["giay_phep"]
    if gp == "PD":
        gp = "phạm vi công cộng"
    elif gp == "CC0":
        gp = '<a href="https://creativecommons.org/publicdomain/zero/1.0/" rel="noopener" target="_blank">CC0</a>'
    else:
        loai, so = gp[3:].rsplit(" ", 1)
        gp = f'<a href="https://creativecommons.org/licenses/{loai.lower()}/{so}/" rel="noopener" target="_blank">{gp}</a>'
    return url, w, h, (f'Ảnh: {e(x["tac_gia"])}, {gp}, qua <a href="https://commons.wikimedia.org/wiki/File:{q}" rel="noopener" target="_blank">Wikimedia Commons</a>')


def build(d=None, page=None, crumbs=None, shop_card=None):
    """d = data.json đã đọc; page/crumbs/shop_card = hàm dựng của build.py (dùng chung giao diện)."""
    if page is None:  # chạy riêng
        spec = importlib.util.spec_from_file_location("b", os.path.join(ROOT, "seo", "build.py"))
        b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
        page, crumbs, shop_card = b.page, b.crumbs, b.shop_card
    if d is None:
        d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))
    ct_all = json.load(open(os.path.join(ROOT, "seo", "cong_thuc.json"), encoding="utf-8"))
    tu_do = json.load(open(os.path.join(ROOT, "seo", "anh_tu_do.json"), encoding="utf-8"))
    loi_mo = json.load(open(os.path.join(ROOT, "seo", "loi_mo.json"), encoding="utf-8"))
    ten_trang = {m["dish"]: (m.get("title") or m["dish"]) for m in cfg["mon"]}
    partners = [p for p in d["partners"] if not p.get("hidden") and p.get("links")]
    cities = {c["id"]: c["name"] for c in d["cities"]}
    known = {}
    for meal, xs in d["dishes"].items():
        for x in xs:
            if not x.get("hidden"):
                known.setdefault(x["name"], (meal, x))
    spec_tp = importlib.util.spec_from_file_location("thanh_pho", os.path.join(ROOT, "seo", "thanh_pho.py"))
    tp = importlib.util.module_from_spec(spec_tp); spec_tp.loader.exec_module(tp)
    sys.path.insert(0, os.path.join(ROOT, "seo"))
    import noi_tet as nt
    noi_co = {}  # slug món -> thành phố coi đây là món quen
    for c, xs in tp.DAC_SAN.items():
        for _, sl in xs:
            if sl and c in cities and c not in noi_co.setdefault(sl, []) and os.path.exists(os.path.join(ROOT, c, "index.html")):
                noi_co[sl].append(c)
    urls, cards, goi = [], [], []
    for m in cfg["mon"]:
        name = m["dish"]
        rieng = name not in known and m.get("rieng") and name in ct_all  # chỉ có công thức, app chưa có món này
        if name not in known and not rieng:
            print("bỏ qua (không có trong data.json):", name)
            continue
        meal, dish = known.get(name, (None, {}))
        title_name = m.get("title") or name
        slug = slugify(title_name)
        path = f"/mon/{slug}/"
        n = norm(name)
        # "bo_quan": nhãn quán chỉ gần giống tên món (vd "chả cá" ra quán bún chả cá) thì không gom quán
        ps = [] if rieng or m.get("bo_quan") else [p for p in partners if any(norm(t) in n for t in p.get("tags", []))]
        # nhãn chung nhất của các quán gom được: "cơm gà" chứ không nói quá thành "cơm gà Hải Nam"
        nhan = collections.Counter(norm(t) for p in ps for t in p.get("tags", []) if norm(t) in n)
        nhan = lc(name) if nhan.get(n, 0) == len(ps) else " hoặc ".join(t for t, _ in nhan.most_common(2))
        by_city = {}
        for p in ps:
            by_city.setdefault(p.get("cityId") or "ha-noi", []).append(p)
        order = sorted(by_city, key=lambda c: (-len(by_city[c]), cities.get(c, c)))
        kname, kurl = KENH.get(m.get("kenh"), ("", None))
        app = f"/?mon={urllib.parse.quote(name)}&ref=mon-{m.get('kenh') or 'web'}" if not rieng else "/?ref=mon-web"
        vid = yt_id(m.get("video"))
        video = (f'<div class="card" style="padding:0;overflow:hidden"><iframe style="width:100%;aspect-ratio:9/16;max-height:640px;border:0;display:block" '
                 f'src="https://www.youtube-nocookie.com/embed/{vid}" title="{e(title_name)}" loading="lazy" '
                 f'allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>') if vid else ""
        anh = f"/mon/anh/{slug}.jpg"  # ảnh thành phẩm 1080x810 (có tệp thì hiện, không thì thôi)
        anh = anh if os.path.exists(ROOT + anh) else None
        hinh = (f'<figure style="margin:0 0 16px"><img src="{anh}" alt="{e(title_name)}" width="1080" height="810" style="width:100%;height:auto;border-radius:16px;display:block">'
                f'<figcaption style="font-size:13px;color:var(--mute);margin-top:4px">Hình minh hoạ tạo bằng AI</figcaption></figure>') if anh else ""
        if not anh and not vid and name in tu_do:
            anh, aw, ah, nguon = anh_commons(tu_do[name])
            hinh = (f'<figure style="margin:0 0 16px"><img src="{anh}" alt="{e(title_name)}" width="{aw}" height="{ah}" style="width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:16px;display:block">'
                    f'<figcaption style="font-size:13px;color:var(--mute);margin-top:4px">{nguon}</figcaption></figure>')
        shop_items = m.get("shopee") or []
        mua = ""
        noi = "".join(f'<li><a href="/{c}/">Ăn gì ở {e(cities[c])}</a></li>' for c in noi_co.get(slug, []))
        noi = f'<h2>Món quen ở đâu?</h2><ul class="links">{noi}</ul>' if noi else ""
        if shop_items:
            li = "".join(f'<li><a href="{e(s["link"])}" rel="sponsored nofollow noopener" target="_blank">{e(s["name"])}</a> <small>(link tiếp thị liên kết)</small></li>'
                         for s in shop_items)
            mua = (f'<h2>Mua đồ dùng, nguyên liệu</h2><ul class="links">{li}</ul>'
                   f'<p style="font-size:13px;color:var(--mute)">Đây là liên kết tiếp thị liên kết Shopee: bạn mua giá vẫn như bình thường, '
                   f'homnayangi nhận một phần hoa hồng nhỏ để duy trì trang.</p>')
        shops, shown = "", 0
        for c in order:
            if shown >= MAX_SHOPS:
                break
            take = by_city[c][: max(1, min(6, MAX_SHOPS - shown))]
            shops += f'<h3 style="margin:18px 0 4px">{e(cities.get(c, c))}</h3>' + "".join(shop_card(p) for p in take)
            shown += len(take)
        if not shops:
            shops = '<p class="lead">Máy đang tìm thêm quán bán món này. Mở bản đầy đủ để tìm quán gần bạn trên bản đồ.</p>'
        price = f"khoảng {dish['price']}k một suất" if dish.get("price") else ""
        mo = loi_mo.get(name, "")  # lời mở viết riêng từng món (seo/loi_mo.json)
        intro = mo + (" " if mo else "") + (f"{title_name} trong video của kênh {kname}." if kname and vid else "" if mo else f"Công thức {lc(title_name)} nấu tại nhà.") + \
                (f" Ăn ngoài quán thì {price}." if price else "") + \
                (f" Trang này gom {len(ps)} quán có {nhan} ở {len(by_city)} thành phố, kèm đồ dùng để tự nấu ở nhà." if ps else "" if mo else " Kèm đồ dùng, nguyên liệu nên mua để tự nấu ở nhà.")
        intro = " ".join(intro.split())
        kenh_link = f' · <a href="{e(kurl)}" target="_blank" rel="noopener">Xem thêm video {e(kname)}</a>' if kurl else ""
        ct = ct_all.get(name)
        ctb = cong_thuc(title_name, ct) if ct else ""
        lien = ""
        if ct:  # món gần giống: cùng bữa, chung nhiều nguyên liệu nhất
            toi = {x[0] for x in ct["nl"]}
            gan = sorted((k for k in ct_all if k != name and k in ten_trang and set(ct_all[k]["bua"]) & set(ct["bua"])),
                         key=lambda k: (-len(toi & {x[0] for x in ct_all[k]["nl"]}), abs(ct_all[k]["phut"] - ct["phut"]), k))[:5]
            lien = "<h2>Món khác dễ nấu</h2><ul class=\"links\">" + "".join(
                f'<li><a href="/mon/{slugify(ten_trang[k])}/">{e(ten_trang[k])}</a> <small>· {thoi_gian(ct_all[k]["phut"])}</small></li>' for k in gan) + "</ul>"
        if ct:
            nhom_cua = [(s, t) for s, t, _, loc in NHOM if loc(name, ct, m)]
            if nhom_cua:
                lien += "<p>Xem thêm: " + " · ".join(f'<a href="/mon/{s}/">{e(t)}</a>' for s, t in nhom_cua) + "</p>"
        lien += nt.cho_mon(slug)
        quan = (f'<a class="cta" href="{e(app)}">🎲 Lười nấu? Tìm quán {e(lc(name))} gần bạn<small>miễn phí, không cần cài app</small></a>'
                f'\n<h2>Quán có {e(nhan)} giao tận nơi</h2>\n{shops}') if not rieng else \
               f'<a class="cta" href="{e(app)}">🎲 Chưa biết hôm nay ăn gì? Xóc quẻ chọn món<small>miễn phí, không cần cài app</small></a>'
        body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/mon/">Công thức món ăn</a> › {e(title_name)}</nav>
<h1>{e(title_name)}: cách làm tại nhà{" và quán giao tận nơi" if ps else ""}</h1>
<p class="lead">{e(intro)}{kenh_link}</p>
{hinh}{video}
{ctb}
{noi}
{mua}
{quan}
{lien}"""
        desc = (f"Cách làm {lc(title_name)} khoảng {thoi_gian(ct['phut'])}: {len(ct['nl'])} nguyên liệu, {len(ct['buoc'])} bước." + (f" Kèm {len(ps)} quán có {nhan} trên ShopeeFood." if ps else " Có định lượng cho cả nhà.") if ct else
                f"{title_name}: {len(ps)} quán có {nhan} trên ShopeeFood và đồ dùng để tự nấu tại nhà.")
        if mo and ct:  # mô tả trên Google: câu đầu của lời mở + số liệu công thức
            cau = mo.split(". ")[0].rstrip(".") + "."
            desc = f"{cau} Cách làm {lc(title_name)} khoảng {thoi_gian(ct['phut'])}, {len(ct['nl'])} nguyên liệu, {len(ct['buoc'])} bước."
        ld = [crumbs([("Hôm nay ăn gì", "/"), ("Công thức món ăn", "/mon/"), (title_name, path)])]
        if ct:
            ld.append(ld_cong_thuc(title_name, path, desc, ct, vid, anh, m.get("video_ngay"), m.get("video_dai")))
        out = os.path.join(ROOT, "mon", slug)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
            page(f"Cách làm {lc(title_name)} tại nhà, nguyên liệu và từng bước | Hôm nay ăn gì", desc, path, body, ld)
            .replace("https://homnayangi.xyz/web.png", urllib.parse.urljoin("https://homnayangi.xyz", anh or "/web.png")))
        urls.append((path, "0.7"))
        cards.append((slug, title_name, kname if vid else "", len(ps)))
        if ct:
            goi.append((slug, title_name, name, ct, m, bool(vid)))
    # trang gom món theo dịp, bữa, nguyên liệu
    nut = ""
    for s, t, mota, loc in NHOM:
        xs = sorted((g for g in goi if loc(g[2], g[3], g[4])), key=lambda g: (g[3]["phut"], g[1]))
        if len(xs) < 5:
            continue
        goc = {x[0]: "/mon/" for x in xs}
        if s == "mon-tet":  # 10 món cỗ đã có trang riêng ở /tet/<món>/ (seo/build_tet2.py)
            tet = json.load(open(os.path.join(ROOT, "seo", "cong_thuc_tet.json"), encoding="utf-8"))
            them_tet = [(slugify(k), k, k, v, {}, False) for k, v in tet.items() if os.path.exists(os.path.join(ROOT, "tet", slugify(k), "index.html"))]
            goc.update({x[0]: "/tet/" for x in them_tet})
            xs = sorted(xs + them_tet, key=lambda g: (g[3]["phut"], g[1]))
        nut += f'<li><a href="/mon/{s}/">{e(t)}</a> <small>· {len(xs)} món</small></li>'
        the = "".join(
            f'<div class="card"><h3 style="margin:0"><a href="{goc[sl]}{sl}/">{e(tt)}</a></h3>'
            f'<p style="margin:4px 0 0;color:var(--mute)">{thoi_gian(c["phut"])}{", " + cho_text(c) if cho_text(c) else ""} · {e(c["kho"].lower())} · {len(c["nl"])} nguyên liệu{" · có video" if v else ""}</p>'
            + (f'<p style="margin:6px 0 0">{e(c["meo"])}</p>' if c.get("meo") else "") + "</div>" for sl, tt, _, c, _, v in xs)
        them = '<p>Xem thêm <a href="/tet/">lịch chuẩn bị Tết</a>, <a href="/tet/mam-co/">mâm cỗ ba miền</a> và <a href="/tet/sam-tet/">danh sách sắm Tết</a>.</p>' if s == "mon-tet" else ""
        path = f"/mon/{s}/"
        os.makedirs(os.path.join(ROOT, "mon", s), exist_ok=True)
        ds = {"@context": "https://schema.org", "@type": "ItemList", "name": t, "itemListElement": [
            {"@type": "ListItem", "position": i, "name": g[1], "url": f"https://homnayangi.xyz{goc[g[0]]}{g[0]}/"} for i, g in enumerate(xs, 1)]}
        khac = "".join(f'<li><a href="/mon/{a}/">{e(b)}</a></li>' for a, b, _, _ in NHOM if a != s)
        open(os.path.join(ROOT, "mon", s, "index.html"), "w", encoding="utf-8").write(page(
            f"{t}: {len(xs)} công thức có định lượng | Hôm nay ăn gì", mota, path,
            f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/mon/">Công thức món ăn</a> › {e(t)}</nav>
<h1>{e(t)}</h1>
<p class="lead">{e(mota)}</p>
{the}{them}
<a class="cta" href="/?ref=mon-web">🎲 Vẫn chưa chọn được? Xóc quẻ chọn món<small>miễn phí, không cần cài app</small></a>
<h2>Nhóm món khác</h2><ul class="links">{khac}</ul>""",
            [crumbs([("Hôm nay ăn gì", "/"), ("Công thức món ăn", "/mon/"), (t, path)]), ds]))
        urls.append((path, "0.8"))
    # trang danh sách
    li = "".join(f'<div class="card"><h3 style="margin:0"><a href="/mon/{s}/">{e(t)}</a></h3>'
                 f'<p style="margin:4px 0 0;color:var(--mute)">{e(k)}{f" · {n} quán" if n else ""}</p></div>' for s, t, k, n in cards)
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Công thức món ăn</nav>
<h1>Công thức món ăn, có video Linda và mèo gà</h1>
<p class="lead">{len(cards)} công thức có nguyên liệu và từng bước. Chọn tự nấu, hoặc đặt quán gần bạn.</p><h2>Chọn theo nhóm</h2><ul class="links">{nut}</ul><h2>Tất cả công thức</h2>{li}"""
    os.makedirs(os.path.join(ROOT, "mon"), exist_ok=True)
    open(os.path.join(ROOT, "mon", "index.html"), "w", encoding="utf-8").write(
        page("Công thức món ăn Việt dễ nấu, có video | Hôm nay ăn gì", "Các món trong video Linda Làm Dâu Việt và Cat & Rooster Kitchen: quán giao tận nơi và đồ dùng để tự nấu.",
             "/mon/", body, crumbs([("Hôm nay ăn gì", "/"), ("Công thức món ăn", "/mon/")])))
    urls.insert(0, ("/mon/", "0.8"))
    print(len(cards), "trang món")
    return urls


if __name__ == "__main__":
    build()
