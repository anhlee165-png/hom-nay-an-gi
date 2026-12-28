#!/usr/bin/env python3
"""Dựng /app/du-lieu.json: bản dữ liệu gọn cho app điện thoại Hôm nay ăn gì (com.algroup.homnayangi).

App đóng gói sẵn tệp này để chạy không cần mạng, và mỗi ngày tải lại một lần từ
https://homnayangi.xyz/app/du-lieu.json. Nhờ vậy sửa món, quán, câu quẻ ở trang quản trị thì app
đổi theo mà không phải nộp lại cửa hàng. Gọi từ seo/build.py; chạy riêng: python3 seo/build_app.py
Link quán và link Shopee giữ NGUYÊN VĂN như data.json, mon_video.json, do_bep.json.
"""
import hashlib, importlib.util, json, os, re, unicodedata, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://homnayangi.xyz"
BUA = ["sang", "trua", "toi", "khuya", "vat", "uong", "nhau"]
RA = os.path.join(ROOT, "app", "du-lieu.json")


def doc(ten):
    return json.load(open(os.path.join(ROOT, *ten.split("/")), encoding="utf-8"))


def tinh_theo_sf():
    """Tên tỉnh của từng mã khu vực, dùng chung bảng PROV của trang chủ."""
    m = re.search(r"const PROV=(\{.*?\})", open(os.path.join(ROOT, "index.html"), encoding="utf-8").read())
    return json.loads(m.group(1)) if m else {}


def anh_tu_do(x):
    """Ảnh Wikimedia Commons: [ảnh lớn, ảnh nhỏ, dòng ghi nguồn bắt buộc, trang nguồn]."""
    ten = unicodedata.normalize("NFC", x["tep"]).replace(" ", "_")
    m, q = hashlib.md5(ten.encode()).hexdigest(), urllib.parse.quote(ten)
    goc = "https://upload.wikimedia.org/wikipedia/commons/"
    nho = lambda w: f"{goc}thumb/{m[0]}/{m[:2]}/{q}/{w}px-{q}" if x["w"] > w else f"{goc}{m[0]}/{m[:2]}/{q}"
    gp = "phạm vi công cộng" if x["giay_phep"] == "PD" else x["giay_phep"]
    return [nho(1280), nho(330), f'Ảnh: {x["tac_gia"]}, {gp}, qua Wikimedia Commons', f"https://commons.wikimedia.org/wiki/File:{q}"]


def build(bm=None):
    if bm is None:
        spec = importlib.util.spec_from_file_location("build_mon", os.path.join(ROOT, "seo", "build_mon.py"))
        bm = importlib.util.module_from_spec(spec); spec.loader.exec_module(bm)
    d = doc("data.json")
    hien = lambda xs: [x for x in xs or [] if x and not x.get("hidden")]
    tinh = tinh_theo_sf()

    cong_thuc, tet = doc("seo/cong_thuc.json"), doc("seo/cong_thuc_tet.json")
    video = {m["dish"]: m for m in doc("seo/mon_video.json")["mon"]}
    tu_do = {**doc("seo/anh_tu_do.json"), **doc("seo/anh_tet.json")}
    loi_mo = doc("seo/loi_mo.json")
    ct = []
    for ten, c in {**tet, **cong_thuc}.items():
        m = video.get(ten, {})
        tieu_de = m.get("title") or ten
        vid = bm.yt_id(m.get("video"))
        slug = bm.slugify(tieu_de)
        r = {"id": bm.slugify(ten), "ten": ten, "bua": c["bua"], "vung": c["vung"], "phut": c["phut"], "kho": c["kho"],
             "nl": c["nl"], "buoc": c["buoc"],
             "nhom": [s for s, _, _, loc in bm.NHOM if loc(ten, c, m) or (s == "mon-tet" and ten in tet)]}
        cho = bm.cho_text(c)
        if cho: r["cho"] = cho
        if c.get("meo"): r["meo"] = c["meo"]
        if c.get("luu"): r["luu"] = c["luu"]
        if loi_mo.get(ten): r["mo"] = loi_mo[ten]
        if vid: r["video"] = vid
        if m.get("shopee"): r["mua"] = [{"ten": s["name"], "link": s["link"]} for s in m["shopee"]]
        if os.path.exists(os.path.join(ROOT, "mon", "anh", slug + ".jpg")):
            u = f"{SITE}/mon/anh/{slug}.jpg"
            r["anh"] = [u, u, "Hình minh hoạ tạo bằng AI", ""]
        elif ten in tu_do:
            r["anh"] = anh_tu_do(tu_do[ten])
        elif vid:
            u = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
            r["anh"] = [u, u, "", ""]
        ct.append(r)

    bep = doc("seo/do_bep.json")
    ra = {
        "v": 1,
        "ne": d.get("config", {}).get("AVOID_DAYS", 3),
        "mon": {b: [[x["name"], x.get("price") or 0, x.get("cat") or ""] for x in hien(d["dishes"].get(b))] for b in BUA},
        "tp": [[c["id"], c["name"], c.get("sf") or c["id"], tinh.get(c.get("sf") or c["id"], c["name"])] for c in hien(d["cities"])],
        "quan": [[p["name"], p.get("area") or "", p.get("cityId") or "ha-noi", p["links"], [t for t in p.get("tags") or [] if t]]
                 + ([p["cover"]] if p.get("cover") else []) for p in hien(d["partners"]) if p.get("links")],
        "cau": {k: [x["text"] for x in hien(v)] for k, v in d["jokes"].items() if hien(v)},
        "ct": ct,
        "bep": {"cap_nhat": bep["cap_nhat"], "do": [{"ten": x["ten"], "gia": x["gia"], "link": x["link"]} for x in bep["do"]]},
    }
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    with open(RA, "w", encoding="utf-8") as f:
        json.dump(ra, f, ensure_ascii=False, separators=(",", ":"))
    print(f"app/du-lieu.json: {len(ct)} công thức, {sum(map(len, ra['mon'].values()))} món, {len(ra['quan'])} quán, {len(ra['tp'])} nơi")


if __name__ == "__main__":
    build()
