#!/usr/bin/env python3
"""Kiểm link hỏng: link quán ShopeeFood (link đầu của mỗi quán đang hiện) + link Shopee đồ dùng
trong seo/mon_video.json. Chỉ ĐỌC, không tự xoá hay ẩn quán. Ghi báo cáo Markdown ra stdout.
Gửi chậm (1 yêu cầu mỗi ~0,3 giây) để không làm phiền máy chủ Shopee.
Chỉ coi là HỎNG khi trả 404/410 hoặc tên miền không phân giải; 403/429/5xx là "không kiểm được".
"""
import json, os, socket, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; homnayangi-linkcheck/1.0; +https://homnayangi.xyz)"


def check(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as ex:
        return ex.code, url
    except (urllib.error.URLError, socket.timeout) as ex:
        reason = getattr(ex, "reason", ex)
        if isinstance(reason, socket.gaierror):
            return "dns", url
        return "loi", url


def main():
    d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    items = []
    for p in d["partners"]:
        if p.get("hidden") or not p.get("links"):
            continue
        items.append(("quán", f'{p["name"]} ({p.get("city","")})', p["links"][0]))
    mv = json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))
    seen = set()
    for m in mv["mon"]:
        for s in m.get("shopee") or []:
            if s["link"] not in seen:
                seen.add(s["link"]); items.append(("đồ dùng", s["name"], s["link"]))
    limit = int(os.environ.get("GIOI_HAN", "0") or 0)
    if limit:
        items = items[:limit]
    hong, khong_kiem = [], []
    for kind, name, url in items:
        code, final = check(url)
        if code in (404, 410, "dns"):
            hong.append((kind, name, url, code))
        elif code not in (200, 301, 302):
            khong_kiem.append((kind, name, url, code))
        time.sleep(0.3)
    print(f"# Báo cáo link hỏng homnayangi\n\nĐã kiểm {len(items)} link. Hỏng: **{len(hong)}**. Không kiểm được (bị chặn/lỗi tạm): {len(khong_kiem)}.\n")
    if hong:
        print("## Hỏng (cần thay link hoặc ẩn quán)\n\n| Loại | Tên | Link | Mã |\n|---|---|---|---|")
        for r in hong:
            print("| " + " | ".join(str(x) for x in r) + " |")
    if khong_kiem:
        print(f"\n## Không kiểm được ({len(khong_kiem)}), 20 dòng đầu\n\n| Loại | Tên | Link | Mã |\n|---|---|---|---|")
        for r in khong_kiem[:20]:
            print("| " + " | ".join(str(x) for x in r) + " |")
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        f.write(f"hong={len(hong)}\n")


if __name__ == "__main__":
    main()
