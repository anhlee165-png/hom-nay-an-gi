"""Trang /tet/: món Tết và lịch mua sắm Tết Đinh Mùi 2027 (link tiếp thị liên kết Shopee). AL Group 24/12/2026.
Lấy sản phẩm từ seo/do_bep.json và seo/mon_video.json nên không nhập lại link; giá, sao theo Shopee ngày trong do_bep.json."""
import json, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda t: html.escape(str(t), quote=True)
SUB = "homnayangitet"  # sub_id riêng để tách đơn từ trang Tết

MON = [  # (tên, đường dẫn trang món đã có, ghi chú, món trong mon_video.json để lấy nguyên liệu)
    ("Bánh chưng", "banh-chung-mini", "Ngâm nếp qua đêm, gói trước Tết 2 đến 3 ngày là vừa ăn.", "Bánh chưng"),
    ("Thịt kho trứng", "thit-kho-trung", "Nồi thịt kho ăn dần mấy ngày Tết, kho kỹ để dành được lâu hơn.", "Thịt kho trứng"),
    ("Chả giò", "cha-gio", "Cuốn sẵn, cấp đông từng khay, khách tới chỉ việc chiên.", "Chả giò"),
    ("Thịt lợn gác bếp", "thit-gac-bep-kho-toi-hanh", "Món nhâm nhi khi có khách, làm trước từ đầu tháng Chạp.", "Thịt lợn gác bếp"),
    ("Khô heo xé sợi", "kho-heo-xe-soi", "Đựng hũ kín, làm quà biếu cũng hợp.", "Khô heo xé sợi"),
    ("Xôi ngũ sắc", "xoi-ngu-sac", "Đĩa xôi nhiều màu cho mâm cúng.", "Xôi ngũ sắc"),
    ("Chè đậu đỏ", "che-dau-do", "Món ngọt sau bữa cơm nhiều đạm.", "Chè đậu đỏ"),
    ("Nộm hoa chuối", "nom-hoa-chuoi", "Chua nhẹ, đỡ ngán bánh chưng và thịt.", "Nộm hoa chuối"),
]
LICH = [
    ("Đến 24/1/2027", "Mua đồ bếp cần giao hàng: nồi, chảo, khuôn bánh, máy xay. Đặt sớm vì sát Tết hàng thường giao chậm."),
    ("30/1/2027 (23 tháng Chạp)", "Cúng ông Công ông Táo. Mua đồ khô: nếp, đậu, gia vị, bánh tráng."),
    ("2/2 đến 4/2/2027", "Ngâm nếp, gói và luộc bánh chưng. Cuốn chả giò cất ngăn đông."),
    ("5/2/2027 (29 tháng Chạp)", "Đêm giao thừa. Tháng Chạp năm nay chỉ có 29 ngày, không có 30 Tết."),
    ("6/2/2027", "Mùng 1 Tết Đinh Mùi."),
]
BEP = ["26857988054", "28319682210", "26217057863", "17596957920", "44607459735", "54351392433"]

def build(page, crumbs):
    bep = json.load(open(os.path.join(ROOT, "seo", "do_bep.json"), encoding="utf-8"))
    mon = {m["dish"]: m for m in json.load(open(os.path.join(ROOT, "seo", "mon_video.json"), encoding="utf-8"))["mon"]}
    a = lambda link, ten: (f'<a href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">{e(ten)}</a> <small>(link tiếp thị liên kết)</small>')
    mons = ""
    for ten, slug, ghi, khoa in MON:
        if not os.path.exists(os.path.join(ROOT, "mon", slug, "index.html")):
            continue
        mua = "".join(f"<li>{a(s['link'], s['name'])}</li>" for s in mon.get(khoa, {}).get("shopee", []))
        mons += (f'<div class="card"><h3 style="margin:0 0 4px"><a href="/mon/{slug}/">{e(ten)}</a></h3>'
                 f'<p style="margin:0;color:var(--mute)">{e(ghi)}</p>'
                 + (f'<ul style="margin:8px 0 0;padding-left:20px">{mua}</ul>' if mua else "") + "</div>")
    lich = "".join(f'<div class="card"><b>{e(n)}</b><p style="margin:4px 0 0">{e(v)}</p></div>' for n, v in LICH)
    theo = {x["id"]: x for x in bep["do"]}
    do = "".join(
        f'<div class="card"><h3 style="margin:0 0 4px">{e(x["ten"])}</h3>'
        f'<p style="margin:0 0 8px;color:var(--mute)">Khoảng {format(x["gia"], ",").replace(",", ".")}đ · {x["sao"]}★ · đã bán {e(x["da_ban"])} (theo Shopee ngày {e(bep["cap_nhat"])})</p>'
        + a(x["link"].replace("sub_id=homnayangi", "sub_id=" + SUB), "Xem giá hôm nay trên Shopee") + "</div>"
        for x in (theo[i] for i in BEP if i in theo))
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Món Tết 2027</nav>
<h1>Tết Đinh Mùi 2027 nấu gì? Món dễ làm và lịch mua sắm</h1>
<p class="lead">Mùng 1 Tết rơi vào thứ Bảy 6/2/2027. Trang này gom món Tết đã có video, nguyên liệu cần mua và mốc ngày để không bị dồn việc.</p>
<h2>Lịch chuẩn bị</h2>
{lich}
<h2>{mons.count('class="card"')} món cho mâm cỗ và đãi khách</h2>
{mons}
<p>Còn dưa hành, thịt đông, củ kiệu, xôi gấc? Xem <a href="/mon/mon-tet/">tất cả công thức món Tết</a>.</p>
<a class="cta" href="/tet/sam-tet/">🛒 Danh sách sắm Tết 2027<small>bánh mứt, đồ khô, trang trí</small></a>
<p>Chưa biết mâm cỗ gồm món gì? Xem <a href="/tet/mam-co/">mâm cỗ ba miền</a>.</p>
<h2>Đồ bếp nên có trước Tết</h2>
{do}
<a class="cta" href="/?ref=tet">🎲 Hết đồ Tết rồi, hôm nay ăn gì?<small>xóc quẻ chọn món, miễn phí</small></a>
<p style="font-size:13px;color:var(--mute)">Các nút Shopee là liên kết tiếp thị liên kết: bạn mua giá vẫn như bình thường, homnayangi nhận một phần hoa hồng nhỏ để duy trì trang. Số sao và lượt bán lấy từ Shopee, có thể đổi theo ngày.</p>"""
    path = "/tet/"
    os.makedirs(os.path.join(ROOT, "tet"), exist_ok=True)
    open(os.path.join(ROOT, "tet", "index.html"), "w", encoding="utf-8").write(
        page("Món Tết 2027 dễ làm + lịch mua sắm Tết Đinh Mùi | Hôm nay ăn gì",
             "Mùng 1 Tết Đinh Mùi là 6/2/2027. Món Tết có video, nguyên liệu cần mua và lịch chuẩn bị từng ngày cho đỡ dồn việc.",
             path, body, crumbs([("Hôm nay ăn gì", "/"), ("Món Tết 2027", path)])))
    print("trang Tết")
    return [(path, "0.9")]
