"""Trang /do-bep/: đồ bếp đáng mua trên Shopee (link tiếp thị liên kết). AL Group 17/12/2026.
Dữ liệu: seo/do_bep.json (giá, sao, đã bán ghi theo Shopee ngày cập nhật; có thể đổi)."""
import json, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda t: html.escape(str(t), quote=True)

def build(page, crumbs):
    cfg = json.load(open(os.path.join(ROOT, "seo", "do_bep.json"), encoding="utf-8"))
    xs = cfg["do"]
    cards = "".join(
        f'<div class="card"><h3 style="margin:0 0 4px">{e(x["ten"])}</h3>'
        f'<p style="margin:0 0 8px;color:var(--mute)">Khoảng {format(x["gia"], ",").replace(",", ".")}đ · {x["sao"]}★ · đã bán {e(x["da_ban"])} (theo Shopee ngày {e(cfg["cap_nhat"])})</p>'
        f'<a href="{e(x["link"])}" rel="sponsored nofollow noopener" target="_blank">Xem giá hôm nay trên Shopee</a> '
        f'<small>(link tiếp thị liên kết)</small></div>'
        for x in xs)
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Đồ bếp đáng mua</nav>
<h1>Đồ bếp đáng mua để tự nấu ở nhà</h1>
<p class="lead">Nồi, chảo, máy xay, kéo bếp được nhiều người mua và chấm điểm cao trên Shopee (từ 4,7 sao, từ 1.000 lượt bán). Giá và khuyến mãi đổi theo ngày, bấm vào để xem giá mới nhất.</p>
<a class="cta" href="/mon/">🍳 Xem món nấu trong video<small>Linda và mèo gà</small></a>
{cards}
<p style="font-size:13px;color:var(--mute)">Các nút trên là liên kết tiếp thị liên kết Shopee: bạn mua giá vẫn như bình thường, homnayangi nhận một phần hoa hồng nhỏ để duy trì trang. Chúng tôi không tự viết đánh giá; số sao và lượt bán lấy từ Shopee.</p>"""
    path = "/do-bep/"
    os.makedirs(os.path.join(ROOT, "do-bep"), exist_ok=True)
    open(os.path.join(ROOT, "do-bep", "index.html"), "w", encoding="utf-8").write(
        page("Đồ bếp đáng mua: nồi, chảo, máy xay được chấm cao trên Shopee | Hôm nay ăn gì",
             f"{len(xs)} món đồ bếp từ 4,7 sao, nhiều lượt bán trên Shopee: bộ nồi, chảo inox, chảo gang, máy xay, kéo bếp.",
             path, body, crumbs([("Hôm nay ăn gì", "/"), ("Đồ bếp đáng mua", path)])))
    print(len(xs), "đồ bếp")
    return [(path, "0.7")]
