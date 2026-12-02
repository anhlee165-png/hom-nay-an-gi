#!/usr/bin/env python3
"""Trang "Quán <món> ở <thành phố>" (/<thanh-pho>/quan-<mon>/) dựng từ quán thật trong data.json.

Gọi từ seo/build.py cho từng thành phố. Chỉ làm trang khi một nhãn món có từ MIN_QUAN quán
trở lên ở thành phố đó, để trang nào cũng là một danh sách đáng xem (ít mà chất).
"""
import html, json, re, unicodedata

MIN_QUAN = 5
MAX_QUAN = 30
# nhãn quá chung hoặc trùng nghĩa với trang bữa ăn thì bỏ
BO_NHAN = {"đồ ăn vặt", "ăn vặt", "đồ uống", "cơm", "bún", "mì", "nhậu", "món nhậu"}


def e(t):
    return html.escape(str(t), quote=True)


def norm(t):
    return unicodedata.normalize("NFC", t.lower().strip()).replace("mỳ", "mì")


def slugify(t):
    t = unicodedata.normalize("NFD", t.lower()).replace("đ", "d")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def hoa(t):
    return t[:1].upper() + t[1:]


def menu_mon(p, tag, n=3):
    """Vài món trong menu quán khớp nhãn (kèm giá) để trang có nội dung riêng, không chỉ tên quán."""
    k = [w for w in norm(tag).split() if len(w) > 1]
    out = []
    for f in p.get("photos") or []:
        nm = norm(f.get("name", ""))
        if k and all(w in nm for w in k) and f.get("price"):
            out.append(f"{f['name']} {int(f['price']) // 1000}k")
        if len(out) >= n:
            break
    return out


def card(p, tag):
    link = p["links"][0]
    img = (f'<img src="{e(p["cover"])}" alt="{e(p["name"])}" loading="lazy" width="96" height="60">'
           if p.get("cover") else "")
    addr = p.get("address") or p.get("area") or ""
    khac = [t for t in p.get("tags", []) if norm(t) != norm(tag)][:4]
    mm = menu_mon(p, tag)
    return (f'<div class="card shop">{img}<div><h3>{e(p["name"])}</h3>'
            f'<p>{e(addr)}</p>'
            + (f'<p>Trong menu: {e(", ".join(mm))}</p>' if mm else "")
            + (f'<p>Quán còn bán: {e(", ".join(khac))}</p>' if khac else "")
            + f'<a class="btn" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">Xem menu & đặt trên ShopeeFood →</a></div></div>')


def nhom_theo_nhan(cp):
    g = {}
    for p in cp:
        for t in {norm(x) for x in p.get("tags", []) if x.strip()}:
            if t in BO_NHAN:
                continue
            g.setdefault(t, []).append(p)
    return {t: ps for t, ps in g.items() if len(ps) >= MIN_QUAN}


def build_city(c, cp, page, crumbs, root, meal_slugs):
    """Dựng trang quán theo món cho 1 thành phố. Trả về [(path, nhãn, số quán)] theo số quán giảm dần."""
    import os
    city, cid = c["name"], c["id"]
    g = nhom_theo_nhan(cp)
    ds = sorted(g.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    made = []
    slugs = {}
    sets = []
    for tag, ps in ds:
        s = "quan-" + slugify(tag)
        ids = {p["id"] for p in ps}
        # bỏ nhãn gần trùng (vd "nem chua" và "nem chua rán" cùng một nhóm quán)
        if s in slugs or s in meal_slugs or any((t2 in tag or tag in t2) and len(ids & o) >= 0.7 * len(ids) for t2, o in sets):
            continue
        slugs[s] = tag; sets.append((tag, ids))
    for tag, ps in ds:
        s = "quan-" + slugify(tag)
        if slugs.get(s) != tag:
            continue
        path = f"/{cid}/{s}/"
        ps = sorted(ps, key=lambda p: (not p.get("photos"), not p.get("cover"), p["name"]))[:MAX_QUAN]
        n = len(ps)
        T = hoa(tag)
        title = f"Quán {tag} ở {city} giao tận nơi: {n} quán đặt được trên ShopeeFood"
        ten = ", ".join(p["name"] for p in ps[:3])
        desc = (f"Thèm {tag} ở {city}? {n} quán {tag} đang giao trên ShopeeFood như {ten}… "
                f"Có địa chỉ, món trong menu và nút đặt ngay. Chưa chọn được thì xóc một quẻ.")
        khac = [(s2, t2, len(g[t2])) for s2, t2 in slugs.items() if t2 != tag][:12]
        khac_li = "".join(f'<li><a href="/{cid}/{s2}/">Quán {e(t2)} ({k})</a></li>' for s2, t2, k in khac)
        app = f"/?city={cid}&ref=seo"
        body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/{cid}/">{e(city)}</a> › Quán {e(tag)}</nav>
<h1>Quán {e(tag)} ở {e(city)} giao tận nơi</h1>
<p class="lead">{n} quán {e(tag)} ở {e(city)} đang nhận đơn trên ShopeeFood. Bấm vào quán để xem menu, giá và phí giao ngay trong app. Danh sách được cập nhật khi có quán mới.</p>
{''.join(card(p, tag) for p in ps)}
<a class="cta" href="{e(app)}">🎋 Chưa chắc ăn {e(tag)}? Xóc một quẻ cho trời chọn<small>{e(city)} · miễn phí, không cần cài app</small></a>
<h2>Món khác ở {e(city)}</h2>
<ul class="links">{khac_li}<li><a href="/{cid}/">Tất cả bữa ở {e(city)}</a></li></ul>"""
        ld = [crumbs([("Hôm nay ăn gì", "/"), (city, f"/{cid}/"), (f"Quán {tag}", path)]),
              {"@context": "https://schema.org", "@type": "ItemList", "name": f"Quán {tag} ở {city}",
               "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                    "item": {"@type": "Restaurant", "name": p["name"], "servesCuisine": T,
                                             **({"address": p["address"]} if p.get("address") else {}),
                                             **({"image": p["cover"]} if p.get("cover") else {})}}
                                   for i, p in enumerate(ps)]}]
        out = os.path.join(root, cid, s)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page(title, desc, path, body, ld))
        made.append((path, tag, n))
    return made
