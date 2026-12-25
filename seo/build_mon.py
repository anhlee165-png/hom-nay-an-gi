#!/usr/bin/env python3
"""Dựng trang tĩnh /mon/<slug>/ cho mỗi món có video Linda / mèo gà (danh sách ở seo/mon_video.json).

Gọi từ seo/build.py (trả về danh sách url để đưa vào sitemap). Chạy riêng cũng được:
    python3 seo/build_mon.py
Mỗi trang: tên món, video (nếu có), đồ dùng/nguyên liệu mua trên Shopee (link tiếp thị liên kết),
quán giao món đó theo thành phố (ShopeeFood), nút mở app chọn món.
"""
import json, os, unicodedata, re, html, urllib.parse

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
            f'<p style="color:var(--mute)">Khoảng {thoi_gian(ct["phut"])} · Độ khó: {e(ct["kho"].lower())} · Món {e(ct["vung"][:1].lower() + ct["vung"][1:] if ct["vung"].startswith("miền") else ct["vung"])}</p>'
            f'<div class="card"><h3 style="margin:0">Nguyên liệu</h3>{nl}</div>'
            f'<div class="card"><h3 style="margin:0 0 8px">Các bước</h3><ol style="margin:0;padding-left:22px">{buoc}</ol></div>'
            + (f'<div class="card"><h3 style="margin:0 0 6px">Mẹo nhỏ</h3><p style="margin:0">{e(ct["meo"])}</p></div>' if ct.get("meo") else ""))


def ld_cong_thuc(ten, path, desc, ct, vid, anh=None, ngay=None, dai=None):
    r = {"@context": "https://schema.org", "@type": "Recipe", "name": ten, "description": desc,
         "url": "https://homnayangi.xyz" + path, "author": {"@type": "Organization", "name": "Hôm nay ăn gì"},
         "totalTime": f"PT{ct['phut']}M", "recipeCuisine": "Việt Nam",
         "recipeIngredient": [f"{a}: {b}" for a, b, _ in ct["nl"]],
         "recipeInstructions": [{"@type": "HowToStep", "position": i, "text": b,
                                 "url": f"https://homnayangi.xyz{path}#buoc-{i}"} for i, b in enumerate(ct["buoc"], 1)]}
    if anh:
        r["image"] = ["https://homnayangi.xyz" + anh]
    elif vid:
        r["image"] = [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"]
    if vid and ngay:  # chỉ khai video khi biết ngày đăng thật (Google bắt buộc uploadDate)
        r["video"] = {"@type": "VideoObject", "name": f"Cách làm {lc(ten)}", "description": desc,
                      "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"], "uploadDate": ngay,
                      "embedUrl": f"https://www.youtube.com/embed/{vid}", **({"duration": dai} if dai else {})}
    return r


def build(d=None, page=None, crumbs=None, shop_card=None):
    """d = data.json đã đọc; page/crumbs/shop_card = hàm dựng của build.py (dùng chung giao diện)."""
    if page is None:  # chạy riêng
        import importlib.util
        spec = importlib.util.spec_from_file_location("b", os.path.join(ROOT, "seo", "build.py"))
        b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
        page, crumbs, shop_card = b.page, b.crumbs, b.shop_card
    if d is None:
        d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))
    ct_all = json.load(open(os.path.join(ROOT, "seo", "cong_thuc.json"), encoding="utf-8"))
    ten_trang = {m["dish"]: (m.get("title") or m["dish"]) for m in cfg["mon"]}
    partners = [p for p in d["partners"] if not p.get("hidden") and p.get("links")]
    cities = {c["id"]: c["name"] for c in d["cities"]}
    known = {}
    for meal, xs in d["dishes"].items():
        for x in xs:
            if not x.get("hidden"):
                known.setdefault(x["name"], (meal, x))
    urls, cards = [], []
    for m in cfg["mon"]:
        name = m["dish"]
        if name not in known:
            print("bỏ qua (không có trong data.json):", name)
            continue
        meal, dish = known[name]
        title_name = m.get("title") or name
        slug = slugify(title_name)
        path = f"/mon/{slug}/"
        n = norm(name)
        ps = [p for p in partners if any(norm(t) in n for t in p.get("tags", []))]
        by_city = {}
        for p in ps:
            by_city.setdefault(p.get("cityId") or "ha-noi", []).append(p)
        order = sorted(by_city, key=lambda c: (-len(by_city[c]), cities.get(c, c)))
        kname, kurl = KENH.get(m.get("kenh"), ("", None))
        app = f"/?mon={urllib.parse.quote(name)}&ref=mon-{m.get('kenh') or 'web'}"
        vid = yt_id(m.get("video"))
        video = (f'<div class="card" style="padding:0;overflow:hidden"><iframe style="width:100%;aspect-ratio:9/16;max-height:640px;border:0;display:block" '
                 f'src="https://www.youtube-nocookie.com/embed/{vid}" title="{e(title_name)}" loading="lazy" '
                 f'allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>') if vid else ""
        anh = f"/mon/anh/{slug}.jpg"  # ảnh thành phẩm 1080x810 (có tệp thì hiện, không thì thôi)
        anh = anh if os.path.exists(ROOT + anh) else None
        hinh = (f'<figure style="margin:0 0 16px"><img src="{anh}" alt="{e(title_name)}" width="1080" height="810" style="width:100%;height:auto;border-radius:16px;display:block">'
                f'<figcaption style="font-size:13px;color:var(--mute);margin-top:4px">Hình minh hoạ tạo bằng AI</figcaption></figure>') if anh else ""
        shop_items = m.get("shopee") or []
        mua = ""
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
        intro = (f"{title_name} trong video của kênh {kname}." if kname and vid else f"Công thức {lc(title_name)} nấu tại nhà.") + \
                (f" Ăn ngoài quán thì {price}." if price else "") + \
                (f" Trang này gom {len(ps)} quán giao {lc(name)} ở {len(by_city)} thành phố, kèm đồ dùng để tự nấu ở nhà." if ps else " Kèm đồ dùng, nguyên liệu nên mua để tự nấu ở nhà.")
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
        body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/mon/">Công thức món ăn</a> › {e(title_name)}</nav>
<h1>{e(title_name)}: cách làm tại nhà{" và quán giao tận nơi" if ps else ""}</h1>
<p class="lead">{e(intro)}{kenh_link}</p>
{hinh}{video}
{ctb}
{mua}
<a class="cta" href="{e(app)}">🎲 Lười nấu? Tìm quán {e(lc(name))} gần bạn<small>miễn phí, không cần cài app</small></a>
<h2>Quán giao {e(lc(name))} tận nơi</h2>
{shops}
{lien}"""
        desc = (f"Cách làm {lc(title_name)} khoảng {thoi_gian(ct['phut'])}: {len(ct['nl'])} nguyên liệu, {len(ct['buoc'])} bước." + (f" Kèm {len(ps)} quán giao tận nơi trên ShopeeFood." if ps else " Có định lượng cho cả nhà.") if ct else
                f"{title_name}: {len(ps)} quán giao tận nơi trên ShopeeFood và đồ dùng để tự nấu tại nhà.")
        ld = [crumbs([("Hôm nay ăn gì", "/"), ("Công thức món ăn", "/mon/"), (title_name, path)])]
        if ct:
            ld.append(ld_cong_thuc(title_name, path, desc, ct, vid, anh, m.get("video_ngay"), m.get("video_dai")))
        out = os.path.join(ROOT, "mon", slug)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
            page(f"Cách làm {lc(title_name)} tại nhà, nguyên liệu và từng bước | Hôm nay ăn gì", desc, path, body, ld)
            .replace("https://homnayangi.xyz/web.png", "https://homnayangi.xyz" + (anh or "/web.png")))
        urls.append((path, "0.7"))
        cards.append((slug, title_name, kname, len(ps)))
    # trang danh sách
    li = "".join(f'<div class="card"><h3 style="margin:0"><a href="/mon/{s}/">{e(t)}</a></h3>'
                 f'<p style="margin:4px 0 0;color:var(--mute)">{e(k)}{f" · {n} quán" if n else ""}</p></div>' for s, t, k, n in cards)
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Công thức món ăn</nav>
<h1>Công thức món ăn, có video Linda và mèo gà</h1>
<p class="lead">{len(cards)} công thức có nguyên liệu và từng bước. Chọn tự nấu, hoặc đặt quán gần bạn.</p>{li}"""
    os.makedirs(os.path.join(ROOT, "mon"), exist_ok=True)
    open(os.path.join(ROOT, "mon", "index.html"), "w", encoding="utf-8").write(
        page("Công thức món ăn Việt dễ nấu, có video | Hôm nay ăn gì", "Các món trong video Linda Làm Dâu Việt và Cat & Rooster Kitchen: quán giao tận nơi và đồ dùng để tự nấu.",
             "/mon/", body, crumbs([("Hôm nay ăn gì", "/"), ("Công thức món ăn", "/mon/")])))
    urls.insert(0, ("/mon/", "0.8"))
    print(len(cards), "trang món")
    return urls


if __name__ == "__main__":
    build()
