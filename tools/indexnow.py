#!/usr/bin/env python3
"""Gửi IndexNow (Bing, Yandex, Seznam, Naver... dùng chung) danh sách trang .html đổi
giữa commit BEFORE và HEAD. Không có BEFORE hợp lệ thì gửi toàn bộ sitemap (tối đa 10.000 url).
Dùng:  python3 tools/indexnow.py <sha_truoc>
Khoá: file <khoá>.txt ở gốc repo (khoá IndexNow công khai theo thiết kế, không phải bí mật).
"""
import glob, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "homnayangi.xyz"
SITE = "https://" + HOST


def key():
    for f in glob.glob(os.path.join(ROOT, "*.txt")):
        k = os.path.basename(f)[:-4]
        if re.fullmatch(r"[0-9a-f]{32}", k) and open(f).read().strip() == k:
            return k
    sys.exit("Không thấy file khoá IndexNow.")


def changed(before):
    try:
        out = subprocess.check_output(["git", "-C", ROOT, "diff", "--name-only", before, "HEAD"], text=True,
                                      stderr=subprocess.DEVNULL)
    except Exception:
        return None
    urls = []
    for f in out.split():
        if f.endswith("index.html") and not f.startswith("admin/"):
            urls.append(SITE + "/" + f[: -len("index.html")])
    return urls


def from_sitemap():
    return re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(ROOT, "sitemap.xml")).read())


def main():
    before = sys.argv[1] if len(sys.argv) > 1 else ""
    urls = changed(before) if before and not set(before) <= {"0"} else None
    if urls is None:
        urls = from_sitemap()
    urls = sorted(set(urls))[:10000]
    if not urls:
        print("Không có trang nào đổi, không gửi.")
        return
    k = key()
    body = json.dumps({"host": HOST, "key": k, "keyLocation": f"{SITE}/{k}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("IndexNow", r.status, "-", len(urls), "url")
    except urllib.error.HTTPError as ex:
        # 202 = đã nhận, chờ xác minh khoá; 422/403 = khoá chưa lên trang (Pages chưa xuất bản xong)
        print("IndexNow trả", ex.code, ex.read()[:200])


if __name__ == "__main__":
    main()
