#!/usr/bin/env python3
"""Kiểm link hỏng: link quán ShopeeFood (link đầu của mỗi quán đang hiện) + link Shopee đồ dùng
trong seo/mon_video.json. Chỉ ĐỌC, không tự xoá hay ẩn quán. Ghi báo cáo Markdown ra stdout.
Chỉ hỏi link rút gọn trỏ đi đâu, không tải trang đích, 4 luồng, mỗi luồng nghỉ 0,2 giây.
HỎNG = 404/410, tên miền không phân giải, hoặc link không còn trỏ đi đâu; 403/429/5xx/hết giờ = "không kiểm được".
40 link đầu đều không kiểm được (máy chủ chặn) thì dừng sớm và nói rõ. Hết HAN_PHUT phút cũng dừng và báo phần đã kiểm.
"""
import collections, concurrent.futures as cf, http.client, json, os, socket, time, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; homnayangi-linkcheck/1.1; +https://homnayangi.xyz)"
# mã tiếp thị hợp lệ; mã thứ hai dùng cho 80 quán ở Vinh, chủ trang dặn giữ nguyên
MA = ("an_17399130532", "an_17311960435")


def check(url):
    u = urllib.parse.urlsplit(url)
    c = http.client.HTTPSConnection(u.netloc, timeout=10)
    try:
        c.request("GET", (u.path or "/") + (f"?{u.query}" if u.query else ""), headers={"User-Agent": UA})
        r = c.getresponse()
        return r.status, r.getheader("Location") or ""
    except socket.gaierror:
        return "dns", ""
    except (OSError, http.client.HTTPException):
        return "loi", ""
    finally:
        c.close()
        time.sleep(0.2)


def bang(tieu_de, rows):
    if rows:
        print(f"\n## {tieu_de} ({len(rows)})\n\n| Loại | Tên | Link | Mã |\n|---|---|---|---|")
        for r in rows[:60]:
            print("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")


def main():
    d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    mv = json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))
    items, seen = [], set()
    for m in mv["mon"]:
        for s in m.get("shopee") or []:
            if s["link"] not in seen:
                seen.add(s["link"]); items.append(("đồ dùng", s["name"], s["link"]))
    for p in d["partners"]:
        if not p.get("hidden") and p.get("links"):
            items.append(("quán", f'{p["name"]} ({p.get("city", "")})', p["links"][0]))
    limit = int(os.environ.get("GIOI_HAN") or 0)
    if limit:
        items = items[:limit]
    het = time.time() + 60 * float(os.environ.get("HAN_PHUT") or 40)
    hong, khong, mat_ma, dich, xong, dung = [], [], [], collections.Counter(), 0, ""
    with cf.ThreadPoolExecutor(4) as ex:
        for i in range(0, len(items), 40):
            lo = items[i:i + 40]
            for (loai, ten, url), (ma, toi) in zip(lo, ex.map(lambda x: check(x[2]), lo)):
                xong += 1
                dich[urllib.parse.urlsplit(toi).netloc or str(ma)] += 1
                if ma in (404, 410, "dns") or (ma in (301, 302, 303, 307, 308) and not toi):
                    hong.append((loai, ten, url, ma))
                elif ma not in (200, 301, 302, 303, 307, 308):
                    khong.append((loai, ten, url, ma))
                elif toi and not any(m in toi for m in MA):
                    mat_ma.append((loai, ten, url, urllib.parse.urlsplit(toi).netloc))
            if i == 40 and sum(1 for r in khong if r[0] == "quán") >= 40:
                dung = "máy chủ Shopee không trả lời máy kiểm"
                break
            if time.time() > het:
                dung = "hết giờ"
                break
    print(f"# Báo cáo link hỏng homnayangi\n\nĐã kiểm {xong}/{len(items)} link. Hỏng: **{len(hong)}**. "
          f"Đích không thấy mã tiếp thị: {len(mat_ma)}. Không kiểm được: {len(khong)}."
          + (f" Dừng sớm: {dung}." if dung else ""))
    print("\nLink trỏ tới: " + ", ".join(f"{k} {v}" for k, v in dich.most_common(8)))
    bang("Hỏng, cần thay link hoặc ẩn quán", hong)
    bang("Không thấy mã tiếp thị ở địa chỉ đích", mat_ma)
    bang("Không kiểm được", khong[:20])
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        f.write(f"hong={len(hong)}\n")


if __name__ == "__main__":
    main()
