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
    "meoga": ("Cat & Rooster Kitchen", None),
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
        app = f"/?mon={urllib.parse.quote(name)}&ref=mon-{m.get('kenh','')}"
        vid = yt_id(m.get("video"))
        video = (f'<div class="card" style="padding:0;overflow:hidden"><iframe style="width:100%;aspect-ratio:9/16;max-height:640px;border:0;display:block" '
                 f'src="https://www.youtube-nocookie.com/embed/{vid}" title="{e(title_name)}" loading="lazy" '
                 f'allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>') if vid else ""
        shop_items = m.get("shopee") or []
        mua = ""
        if shop_items:
            li = "".join(f'<li><a href="{e(s["link"])}" rel="sponsored nofollow noopener" target="_blank">{e(s["name"])}</a> <small>(link tiếp thị liên kết)</small></li>'
                         for s in shop_items)
            mua = (f'<h2>Mua đồ dùng, nguyên liệu trong video</h2><ul class="links">{li}</ul>'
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
        intro = (f"{title_name} trong video của kênh {kname}." if kname else f"{title_name}.") + \
                (f" Ăn ngoài quán thì {price}." if price else "") + \
                f" Trang này gom {len(ps)} quán giao {lc(name)} ở {len(by_city)} thành phố, kèm đồ dùng để tự nấu ở nhà."
        kenh_link = f' · <a href="{e(kurl)}" target="_blank" rel="noopener">Xem thêm video {e(kname)}</a>' if kurl else ""
        body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/mon/">Món trong video</a> › {e(title_name)}</nav>
<h1>{e(title_name)}: tự nấu hay đặt quán?</h1>
<p class="lead">{e(intro)}{kenh_link}</p>
{video}
<a class="cta" href="{e(app)}">🎲 Tìm quán {e(lc(name))} gần bạn<small>miễn phí, không cần cài app</small></a>
{mua}
<h2>Quán giao {e(lc(name))} tận nơi</h2>
{shops}"""
        desc = f"{title_name}: video nấu món, {len(ps)} quán giao tận nơi trên ShopeeFood và đồ dùng để tự nấu tại nhà."
        ld = [crumbs([("Hôm nay ăn gì", "/"), ("Món trong video", "/mon/"), (title_name, path)])]
        out = os.path.join(ROOT, "mon", slug)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
            page(f"{title_name}: xem video, đặt quán hoặc tự nấu | Hôm nay ăn gì", desc, path, body, ld))
        urls.append((path, "0.7"))
        cards.append((slug, title_name, kname, len(ps)))
    # trang danh sách
    li = "".join(f'<div class="card"><h3 style="margin:0"><a href="/mon/{s}/">{e(t)}</a></h3>'
                 f'<p style="margin:4px 0 0;color:var(--mute)">{e(k)} · {n} quán</p></div>' for s, t, k, n in cards)
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Món trong video</nav>
<h1>Món trong video Linda và mèo gà</h1>
<p class="lead">Xem video nấu, rồi chọn: tự nấu với đồ dùng gợi ý, hoặc đặt quán gần bạn.</p>{li}"""
    os.makedirs(os.path.join(ROOT, "mon"), exist_ok=True)
    open(os.path.join(ROOT, "mon", "index.html"), "w", encoding="utf-8").write(
        page("Món trong video Linda và mèo gà | Hôm nay ăn gì", "Các món trong video Linda Làm Dâu Việt và Cat & Rooster Kitchen: quán giao tận nơi và đồ dùng để tự nấu.",
             "/mon/", body, crumbs([("Hôm nay ăn gì", "/"), ("Món trong video", "/mon/")])))
    urls.insert(0, ("/mon/", "0.8"))
    print(len(cards), "trang món")
    return urls


if __name__ == "__main__":
    build()
