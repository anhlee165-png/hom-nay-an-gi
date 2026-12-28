#!/usr/bin/env python3
"""Dựng trang SEO tĩnh "thành phố × bữa ăn" cho homnayangi.xyz từ data.json.

Chạy lại mỗi khi data.json đổi:  python3 seo/build.py
Sinh ra: /<thanh-pho>/index.html, /<thanh-pho>/<bua>/index.html, sitemap.xml, robots.txt
Chỉ làm trang cho thành phố đã có quán (tránh trang rỗng, mỏng nội dung).
"""
import collections, importlib.util
import json, html, os, unicodedata, datetime, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://homnayangi.xyz"
MIN_PARTNERS = 10  # thành phố có ít hơn số quán này thì chưa làm trang

MEALS = [
    # key, slug, tiêu đề ngắn, câu hỏi, giờ, mô tả khoảnh khắc
    ("sang", "sang-nay-an-gi", "Ăn sáng", "Sáng nay ăn gì", "6:00–9:30",
     "Sáng ra vội đi làm, đi học mà đứng trước cửa vẫn chưa nghĩ ra ăn gì."),
    ("trua", "trua-nay-an-gi", "Ăn trưa", "Trưa nay ăn gì", "10:30–13:00",
     "11 giờ, cả phòng nhìn nhau hỏi câu quen thuộc mà không ai chịu trả lời."),
    ("toi", "toi-nay-an-gi", "Ăn tối", "Tối nay ăn gì", "17:00–20:00",
     "Tan làm mệt, không muốn nấu, mở app đặt món lướt mãi vẫn chưa chọn được."),
    ("khuya", "an-dem", "Ăn đêm", "Đêm nay ăn gì", "22:00–2:00",
     "Gần nửa đêm, bụng réo, cần món nóng hoặc món nhâm nhi mà quán vẫn còn giao."),
    ("vat", "an-vat", "Ăn vặt", "Ăn vặt gì", "14:00–17:00",
     "Giữa chiều buồn miệng, muốn gì đó lai rai cho qua cơn thèm."),
    ("uong", "uong-gi", "Đồ uống", "Hôm nay uống gì", "cả ngày",
     "Cần ly gì đó cho tỉnh táo hoặc giải nhiệt mà menu dài quá chọn không nổi."),
    ("nhau", "nhau-gi", "Món nhậu", "Nhậu gì hôm nay", "18:00–23:00",
     "Hội bạn đã chốt kèo, chỉ còn mỗi việc chọn món đưa cay."),
]

def norm(t):
    return unicodedata.normalize("NFC", t.lower()).replace("mỳ", "mì")

def e(t):
    return html.escape(str(t), quote=True)

def vis(xs):
    return [x for x in xs if not x.get("hidden")]

def money(k):  # giá trong dishes là nghìn đồng
    return f"{k}k"

CSS = """:root{--bg:#fff8f1;--card:#fff;--ink:#1e1b18;--mute:#7a6f66;--pri:#ff5a36;--line:#f0e3d6}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
.wrap{max-width:720px;margin:0 auto;padding:16px}a{color:var(--pri)}
nav.crumb{font-size:13px;color:var(--mute)}nav.crumb a{color:var(--mute)}
h1{font-size:26px;line-height:1.25;margin:8px 0}h2{font-size:20px;margin:28px 0 10px}
.lead{color:var(--mute);margin:0 0 16px}
.cta{display:block;text-align:center;background:var(--pri);color:#fff;text-decoration:none;font-weight:700;font-size:18px;padding:16px;border-radius:16px;margin:16px 0}
.cta small{display:block;font-weight:400;font-size:13px;opacity:.9}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;margin:10px 0}
#que{text-align:center}#que b{display:block;font-size:22px;margin:6px 0}#que button{font:inherit;border:0;background:var(--ink);color:#fff;border-radius:999px;padding:10px 18px;font-weight:600;cursor:pointer}
ul.dish{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}
ul.dish li{background:#fff;border:1px solid var(--line);border-radius:12px;padding:8px 10px;font-size:15px}ul.dish span{color:var(--mute);font-size:13px}
.shop{display:flex;gap:12px;align-items:center}.shop img{width:96px;height:60px;object-fit:cover;border-radius:10px;flex:none;background:#eee}
.shop h3{font-size:16px;margin:0}.shop p{margin:2px 0;font-size:13px;color:var(--mute)}
.btn{display:inline-block;margin-top:4px;font-size:14px;font-weight:600;text-decoration:none}
.links{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.links a{display:inline-block;background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 12px;text-decoration:none;color:var(--ink);font-size:14px}
footer{color:var(--mute);font-size:13px;margin:32px 0 16px}
@media(max-width:420px){ul.dish{grid-template-columns:1fr}.shop img{width:72px;height:48px}}"""

# Đếm lượt vào + lượt bấm đặt món (không cookie, không dữ liệu cá nhân), đọc ở /so-lieu/.
TRACK = """<script>(function(){try{var N="https://abacus.jasoncameron.dev/hit/homnayangi-xyz/",d=new Date(Date.now()+7*36e5).toISOString().slice(0,10).replace(/-/g,""),h=function(k){try{fetch(N+k,{keepalive:true}).catch(function(){})}catch(e){}};var S=window.sessionStorage,f=document.referrer||"",r=(new URLSearchParams(location.search).get("ref")||"").toLowerCase().replace(/[^a-z0-9]/g,"").slice(0,12);if(!r)r=/google\\./.test(f)?"google":/bing\\./.test(f)?"bing":/facebook|fb\\.|messenger/.test(f)?"fb":/youtube|youtu\\.be/.test(f)?"yt":/zalo/.test(f)?"zalo":/tiktok/.test(f)?"tt":/homnayangi/.test(f)?"":f?"khac":"thang";var v=0;try{v=S.getItem("hv")}catch(e){}if(!v){try{S.setItem("hv",1)}catch(e){}h("v-"+d);if(r)h("r-"+r+"-"+d)}h("p-"+d);document.addEventListener("click",function(e){var a=e.target&&e.target.closest&&e.target.closest("a[href*='shopee.vn']");if(a)h((/s\\.shopee/.test(a.href)?"m-":"c-")+d)},true)}catch(e){}})();</script>"""

def page(title, desc, path, body, jsonld):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/web.png">
<meta property="og:locale" content="vi_VN">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ff5a36">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🍜</text></svg>">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body><div class="wrap">
{body}
<footer>Hôm nay ăn gì? · <a href="/">homnayangi.xyz</a> · Một sản phẩm của AL Group. Một số liên kết là liên kết tiếp thị liên kết, bạn mua giá vẫn như bình thường. · <a href="/do-bep/">Đồ bếp đáng mua</a> · <a href="/tet/">Món Tết 2027</a><br>© 2026 AL Group · <a href="https://algroupholding.com">algroupholding.com</a> · Liên hệ hỗ trợ: hotro.algroupholding@gmail.com</footer>
</div>{TRACK}</body></html>
"""

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(items)]}

def shop_card(p, dish_hint=None):
    link = p["links"][0]
    img = f'<img src="{e(p["cover"])}" alt="{e(p["name"])}" loading="lazy" width="96" height="60">' if p.get("cover") else ""
    addr = p.get("address") or p.get("area") or ""
    tags = ", ".join(p.get("tags", [])[:5])
    return (f'<div class="card shop">{img}<div><h3>{e(p["name"])}</h3>'
            f'<p>{e(addr)}</p><p>Có: {e(tags)}</p>'
            f'<a class="btn" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">Xem menu & đặt trên ShopeeFood →</a></div></div>')

def mon_ct():
    """{tên món viết thường: slug} của món đã có trang công thức /mon/<slug>/."""
    sp = importlib.util.spec_from_file_location("build_mon", os.path.join(ROOT, "seo", "build_mon.py"))
    bm = importlib.util.module_from_spec(sp); sp.loader.exec_module(bm)
    ct = json.load(open(os.path.join(ROOT, "seo", "cong_thuc.json"), encoding="utf-8"))
    ds = json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))["mon"]
    ds = {m["dish"].lower(): bm.slugify(m.get("title") or m["dish"]) for m in ds if m["dish"] in ct}
    return {k: v for k, v in ds.items() if os.path.exists(os.path.join(ROOT, "mon", v, "index.html"))}

def trang_chu(hubs):
    """Ghi khối liên kết thành phố vào index.html (giữa 2 dấu SEO-LINKS) để Google lần ra trang con.
    Khối thu gọn mặc định, không phải dãy link chân trang."""
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    a, b = "<!--SEO-LINKS-->", "<!--/SEO-LINKS-->"
    if a not in s:
        return
    hubs = sorted(hubs, key=lambda h: -h[2])
    li = "".join(f'<a href="/{cid}/">{e(n)}</a>' for cid, n, _ in hubs)
    ds = mon_ct()  # nút "Tự nấu ở nhà" ở kết quả xóc quẻ, xúc xắc đọc bảng này
    nhom = [("mon-tet", "🧧 Món Tết"), ("nau-nhanh-30-phut", "⏱️ Dưới 30 phút"), ("mon-an-sang", "🌅 Ăn sáng"),
            ("mon-tu-thit-bo", "🥩 Thịt bò"), ("mon-ca-tom", "🐟 Cá, tôm"), ("che-banh-an-vat", "🍮 Chè, ăn vặt")]
    nau = (f'<div class="seo-dir"><b style="font-size:14px">🍳 Tự nấu ở nhà · {len(ds)} công thức</b><div class="seo-ls">'
           + "".join(f'<a href="/mon/{s_}/">{t_}</a>' for s_, t_ in nhom if os.path.exists(os.path.join(ROOT, "mon", s_, "index.html")))
           + '<a href="/mon/">Xem tất cả</a></div></div>')
    blk = (f'{a}{nau}<details class="seo-dir"><summary>📍 Quán ngon theo thành phố · {len(hubs)} nơi</summary>'
           f'<div class="seo-ls">{li}<a href="/mon/">🍳 Công thức món ăn</a><a href="/tet/">🧧 Món Tết 2027</a></div></details>'
           f'<script>window.SEO_CITIES={json.dumps([h[0] for h in hubs])};window.MON_CT={json.dumps(ds, ensure_ascii=False)}</script>{b}')
    s = s[:s.index(a)] + blk + s[s.index(b) + len(b):]
    open(p, "w", encoding="utf-8").write(s)


def build():
    d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    partners = [p for p in vis(d["partners"]) if p.get("links")]
    today = datetime.date.today().isoformat()
    urls = [("/", "1.0")]
    made = []
    hubs = []
    nau = mon_ct()
    sp = importlib.util.spec_from_file_location("thanh_pho", os.path.join(ROOT, "seo", "thanh_pho.py"))
    tp = importlib.util.module_from_spec(sp); sp.loader.exec_module(tp)
    sys.path.insert(0, os.path.join(ROOT, "seo"))
    import noi_tet as nt
    dem = collections.Counter(p.get("cityId") or "ha-noi" for p in partners)
    co_trang = {c["id"]: c["name"] for c in d["cities"] if dem[c["id"]] >= MIN_PARTNERS}
    ten_mon = lambda t: f'<a href="/mon/{nau[t.lower()]}/">{e(t)}</a>' if t.lower() in nau else e(t)
    for c in d["cities"]:
        cp = [p for p in partners if (p.get("cityId") or "ha-noi") == c["id"]]
        if len(cp) < MIN_PARTNERS:
            continue
        city, cid = c["name"], c["id"]
        meal_links = []
        for key, slug, short, q, hours, moment in MEALS:
            dishes = vis(d["dishes"].get(key, []))
            rows, used, matched = [], set(), []
            for dsh in dishes:
                n = norm(dsh["name"])
                ps = [p for p in cp if any(norm(t) in n for t in p.get("tags", []))]
                matched.append((dsh, ps))
                for p in ps:
                    if p["id"] not in used:
                        used.add(p["id"]); rows.append((dsh["name"], p))
            if not rows:
                continue
            path = f"/{cid}/{slug}/"
            app = f"/?city={cid}&meal={key}&ref=seo"
            title = f"{q} ở {city}? Xóc quẻ chọn món + {len(rows)} quán giao tận nơi"
            desc = (f"{q} ở {city}: {len(dishes)} món hợp giờ {hours.lower()} như "
                    f"{', '.join(x['name'] for x in dishes[:4])}… kèm {len(rows)} quán {city} đặt được trên ShopeeFood. "
                    f"Lưỡng lự thì xóc một quẻ cho trời chọn.")
            dish_li = "".join(f'<li>{ten_mon(x["name"])} <span>· khoảng {money(x["price"])}' +
                              (f' · {len(ps)} quán' if ps else "") + "</span></li>" for x, ps in matched)
            shops = "".join(shop_card(p) for _, p in rows[:24])
            pool = json.dumps([[x["name"], [p["links"][0] for p in ps][:3], [p["name"] for p in ps][:3]]
                               for x, ps in matched], ensure_ascii=False)
            other = "".join(f'<li><a href="/{cid}/{s2}/">{e(q2)} ở {e(city)}</a></li>'
                            for k2, s2, _, q2, *_ in MEALS if k2 != key)
            body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/{cid}/">{e(city)}</a> › {e(short)}</nav>
<h1>{e(q)} ở {e(city)}?</h1>
<p class="lead">{e(moment)} Trang này gom sẵn {len(dishes)} món hợp khung {e(hours)} và {len(rows)} quán ở {e(city)} đang giao trên ShopeeFood. Không chọn nổi thì để trời quyết.</p>
<div class="card" id="que"><div>🎋 Xóc nhanh một quẻ {e(short.lower())}</div><b id="qmon">?</b><div id="qshop" style="font-size:14px;color:var(--mute)"></div><p><button id="qbtn" type="button">Xóc quẻ</button></p></div>
<a class="cta" href="{e(app)}">🎲 Mở bản đầy đủ: xóc quẻ, ném xúc xắc, quay xem ai trả tiền<small>{e(city)} · {e(short)} · miễn phí, không cần cài app</small></a>
<h2>{len(dishes)} món {e(short.lower())} hay được chọn</h2>
<ul class="dish">{dish_li}</ul>
<p style="font-size:14px;color:var(--mute)">Bấm tên món có gạch chân để xem cách nấu ở nhà.</p>
<h2>Quán {e(short.lower())} ở {e(city)} giao tận nơi</h2>
{shops}
<h2>Mẹo chọn món nhanh</h2>
<p>Đi nhóm đông thì để mỗi người xóc một quẻ, món nào ra hai lần là chốt. Muốn công bằng chuyện trả tiền thì dùng nút "quay xem ai trả tiền" trong <a href="{e(app)}">bản đầy đủ</a>. Món giá ở trên là mức tham khảo một suất, giá thật xem trong menu từng quán.</p>
<h2>Bữa khác ở {e(city)}</h2>
<ul class="links">{other}</ul>
<script>(function(){{var P={pool},b=document.getElementById("qbtn"),m=document.getElementById("qmon"),s=document.getElementById("qshop");b.onclick=function(){{var x=P[Math.floor(Math.random()*P.length)];m.textContent=x[0];s.innerHTML="";if(x[1].length){{s.append("Gần đây có: ");x[1].forEach(function(u,i){{var a=document.createElement("a");a.href=u;a.rel="sponsored nofollow noopener";a.target="_blank";a.textContent=x[2][i];s.append(a);if(i<x[1].length-1)s.append(", ")}})}}else s.textContent="Món này mở bản đầy đủ để xem thêm quán.";b.textContent="Xóc lại"}}}})();</script>"""
            ld = [crumbs([("Hôm nay ăn gì", "/"), (city, f"/{cid}/"), (short, path)]),
                  {"@context": "https://schema.org", "@type": "ItemList", "name": f"Quán {short.lower()} ở {city}",
                   "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                        "item": {"@type": "Restaurant", "name": p["name"],
                                                 **({"address": p["address"]} if p.get("address") else {}),
                                                 **({"image": p["cover"]} if p.get("cover") else {})}}
                                       for i, (_, p) in enumerate(rows[:24])]}]
            out = os.path.join(ROOT, cid, slug)
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page(title, desc, path, body, ld))
            urls.append((path, "0.8")); made.append(path)
            meal_links.append((slug, q, short, len(dishes), len(rows)))
        # bỏ link "Bữa khác" trỏ tới bữa không đủ quán để làm trang (tránh link 404)
        built = {m[0] for m in meal_links}
        for m in meal_links:
            fp = os.path.join(ROOT, cid, m[0], "index.html")
            t = open(fp, encoding="utf-8").read()
            t2 = re.sub(r'<li><a href="/%s/([a-z-]+)/">[^<]*</a></li>' % re.escape(cid),
                        lambda mm: mm.group(0) if mm.group(1) in built else "", t)
            if t2 != t:
                open(fp, "w", encoding="utf-8").write(t2)
        hubs.append((cid, city, len(cp)))
        # trang thành phố
        path = f"/{cid}/"
        theo_mon = collections.defaultdict(list)
        for p in cp:
            for t in dict.fromkeys(norm(t) for t in p.get("tags", [])):
                theo_mon[t].append(p)
        dong = sorted((x for x in theo_mon.items() if len(x[1]) >= 2), key=lambda x: (-len(x[1]), x[0]))
        # bỏ món trùng gần hết quán với món đã liệt kê (vd "lòng" và "cháo lòng")
        gon = []
        for t, ps in dong:
            if not any((t in t0 or t0 in t) and len({x["id"] for x in ps} & {x["id"] for x in p0}) >= 0.7 * len(ps) for t0, p0 in gon):
                gon.append((t, ps))
        dong = gon[:12]
        title = f"Ăn gì ở {city}? {len(cp)} quán giao tận nơi, chọn theo món và theo bữa"
        desc = (f"Hôm nay ăn gì ở {city}: {len(cp)} quán đặt được trên ShopeeFood"
                + (", nhiều nhất là " + ", ".join(f"{t} ({len(ps)} quán)" for t, ps in dong[:4]) if dong else "")
                + ". Chọn theo bữa hoặc xóc quẻ cho trời chọn.")
        li = "".join(f'<div class="card"><h3 style="margin:0"><a href="/{cid}/{s}/">{e(q)} ở {e(city)}?</a></h3><p style="margin:4px 0 0;color:var(--mute)">{n1} món · {n2} quán</p></div>'
                     for s, q, _, n1, n2 in meal_links)
        them = ""
        if dong:
            them += f"<h2>Món nào ở {e(city)} có nhiều quán giao?</h2>" + "".join(
                f'<div class="card"><h3 style="margin:0">{e(t[:1].upper() + t[1:])} <span style="font-weight:400;font-size:14px;color:var(--mute)">· {len(ps)} quán</span></h3><ul class="links">'
                + "".join(f'<li><a href="{e(p["links"][0])}" rel="sponsored nofollow noopener" target="_blank">{e(p["name"])}</a></li>' for p in ps[:4])
                + "</ul></div>" for t, ps in dong)
        ds = tp.DAC_SAN.get(cid)
        if ds:
            them += (f"<h2>Món quen của {e(city)}</h2><p>Người ở xa tới {e(city)} hay hỏi: "
                     + ", ".join(f'<a href="/mon/{s_}/">{e(t_)}</a>' if s_ and os.path.exists(os.path.join(ROOT, "mon", s_, "index.html")) else e(t_) for t_, s_ in ds)
                     + ". Món có gạch chân là có công thức tự nấu.</p>")
        them += nt.cho_thanh_pho(cid, city)
        g = tp.gan(cid, co_trang)
        if g:
            them += "<h2>Ăn gì ở nơi gần đây?</h2><ul class=\"links\">" + "".join(f'<li><a href="/{x}/">Ăn gì ở {e(co_trang[x])}</a></li>' for x in g) + "</ul>"
        them += '<h2>Tự nấu ở nhà</h2><p>Hôm nào không muốn đặt, xem <a href="/mon/">công thức các món quen</a> hoặc <a href="/mon/nau-nhanh-30-phut/">món nấu dưới 30 phút</a>.</p>'
        body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › {e(city)}</nav>
<h1>Hôm nay ăn gì ở {e(city)}?</h1>
<p class="lead">Chọn bữa bên dưới để xem món hợp giờ và quán ở {e(city)} đang giao. Hoặc mở thẳng trò xóc quẻ để trời chọn giúp.</p>
<a class="cta" href="/?city={cid}&amp;ref=seo">🎲 Xóc quẻ chọn món ở {e(city)}<small>miễn phí, không cần cài app</small></a>
{li}{them}"""
        open(os.path.join(ROOT, cid, "index.html"), "w", encoding="utf-8").write(
            page(title, desc, path, body, crumbs([("Hôm nay ăn gì", "/"), (city, path)])))
        urls.insert(1, (path, "0.9")); made.append(path)
    # trang món có video Linda / mèo gà (seo/mon_video.json), phòng IT thêm 02/12
    try:
        spec = importlib.util.spec_from_file_location("build_mon", os.path.join(ROOT, "seo", "build_mon.py"))
        bm = importlib.util.module_from_spec(spec); spec.loader.exec_module(bm)
        urls += bm.build(d, page, crumbs, shop_card)
    except Exception as ex:  # lỗi trang món không được làm hỏng trang thành phố
        print("LỖI build_mon:", ex)
    # trang đồ bếp đáng mua (seo/do_bep.json, link Shopee aff), thêm 17/12
    try:
        spec = importlib.util.spec_from_file_location("build_do_bep", os.path.join(ROOT, "seo", "build_do_bep.py"))
        bd = importlib.util.module_from_spec(spec); spec.loader.exec_module(bd)
        urls += bd.build(page, crumbs)
    except Exception as ex:
        print("LỖI build_do_bep:", ex)
    # trang món Tết + lịch mua sắm (seo/build_tet.py), thêm 24/12
    try:
        spec = importlib.util.spec_from_file_location("build_tet", os.path.join(ROOT, "seo", "build_tet.py"))
        bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
        urls += bt.build(page, crumbs)
    except Exception as ex:
        print("LỖI build_tet:", ex)
    # /tet/sam-tet/ và /tet/mam-co/ (seo/build_tet2.py, seo/hang_tet.json), thêm 25/12
    try:
        spec = importlib.util.spec_from_file_location("build_tet2", os.path.join(ROOT, "seo", "build_tet2.py"))
        b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
        urls += b2.build(page, crumbs)
    except Exception as ex:
        print("LỖI build_tet2:", ex)
    # dữ liệu gọn cho app điện thoại (/app/du-lieu.json), thêm 28/12
    try:
        spec = importlib.util.spec_from_file_location("build_app", os.path.join(ROOT, "seo", "build_app.py"))
        ba = importlib.util.module_from_spec(spec); spec.loader.exec_module(ba)
        ba.build()
    except Exception as ex:
        print("LỖI build_app:", ex)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for u, pr in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    # Search Console kẹt với tên sitemap.xml ("Không thể tìm nạp") nên chia thêm 2 tệp tên khác, 26/12 đọc được ngay
    bua = {m[1] for m in MEALS}
    la_bua = lambda u: u.strip("/").split("/")[-1] in bua
    for ten, ds in (("sitemap-chinh.xml", [u for u, _ in urls if not la_bua(u)]), ("sitemap-bua.xml", [u for u, _ in urls if la_bua(u)])):
        open(os.path.join(ROOT, ten), "w").write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in ds) + "</urlset>\n")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /so-lieu/\n\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/sitemap-chinh.xml\nSitemap: {SITE}/sitemap-bua.xml\n")
    trang_chu(hubs)
    print(len(made), "trang:"); print("\n".join(made))

if __name__ == "__main__":
    build()
