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

# (buổi, [(món, đường dẫn hoặc "")], ghi chú)
THUC_DON = [
    ("Chiều 29 tháng Chạp, cúng tất niên", [("gà luộc", "/tet/ga-luoc/"), ("bánh chưng", "/mon/banh-chung-mini/"), ("canh măng khô chân giò", "/tet/canh-mang-kho-chan-gio/"), ("chả giò", "/mon/cha-gio/"), ("dưa hành", "/tet/dua-hanh-muoi/")], "Năm nay 29 là đêm giao thừa. Luộc gà và nấu canh trước, chiên chả giò sau cùng."),
    ("Mùng 1", [("miến gà", "/tet/mien-ga/"), ("thịt đông", "/tet/thit-dong/"), ("xôi gấc", "/mon/xoi-gac/"), ("nộm su hào", "/mon/nom-su-hao/")], "Dùng nước luộc gà hôm trước nấu miến, gần như không phải đi chợ."),
    ("Mùng 2", [("thịt kho trứng", "/mon/thit-kho-trung/"), ("canh khổ qua dồn thịt", "/tet/canh-kho-qua-don-thit/"), ("củ kiệu tôm khô", "/tet/cu-kieu-tom-kho/"), ("gỏi cuốn", "/mon/goi-cuon/")], "Nồi kho làm từ trước Tết, chỉ hâm lại. Gỏi cuốn cho đỡ ngấy."),
    ("Mùng 3, hóa vàng", [("bún thịt nướng", "/mon/bun-thit-nuong/"), ("giò xào", "/mon/gio-xao/"), ("dưa món", "/tet/dua-mon/"), ("chè đậu đỏ", "/mon/che-dau-do/")], "Chợ bắt đầu mở lại, thêm rau tươi. Bánh chưng còn thừa thì rán vàng hai mặt."),
]
LUONG = ["Thịt các loại: khoảng 150 đến 200 g mỗi người một bữa, tính cả thịt trong giò, nem.", "Gà: một con 1,5 đến 1,8 kg đủ một mâm cúng và một bữa miến.", "Bánh chưng cỡ vừa: 2 đến 3 cái, vì còn bánh được biếu.", "Rau xanh: mua cho 2 ngày đầu, củ quả (su hào, cà rốt, bí) mua cho 4 đến 5 ngày.", "Gạo, trứng, đậu phụ: mua dư một chút, dễ thành bữa nhẹ khi đã ngán cỗ."]
HOI = [
    ("Tết 2027 là ngày nào?", "Mùng 1 Tết Đinh Mùi là thứ Bảy 6/2/2027 dương lịch. Giao thừa là đêm thứ Sáu 5/2/2027."),
    ("Năm nay có 30 Tết không?", "Không. Tháng Chạp năm Bính Ngọ chỉ có 29 ngày nên 29 tháng Chạp là ngày cuối năm. Việc gì định để tới 30 thì làm sớm lên một ngày."),
    ("Cúng ông Công ông Táo ngày nào?", "23 tháng Chạp rơi vào thứ Bảy 30/1/2027. Nhiều nhà cúng trước đó một, hai ngày cho kịp."),
    ("Đồ ăn Tết cất thế nào cho an toàn?", "Món đã nấu nên chia hộp nhỏ, cho vào tủ lạnh trong vòng 2 giờ, ăn trong 3 đến 4 ngày và hâm sôi lại phần định ăn. Có mùi chua, nhớt hoặc mốc thì bỏ, đừng cắt phần hỏng để ăn tiếp."),
    ("Làm trước được những món nào?", "Dưa hành, dưa món, củ kiệu làm trước 1 đến 2 tuần. Chả giò cuốn sẵn cất ngăn đông. Thịt kho, thịt đông nấu trước 1 đến 2 ngày. Gà luộc, nem rán và xôi thì làm trong ngày."),
]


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
    coi = lambda u: os.path.exists(os.path.join(ROOT, u.strip("/"), "index.html"))
    lk = lambda t, u: f'<a href="{u}">{e(t)}</a>' if u and coi(u) else e(t)
    thuc_don = "".join(f'<div class="card"><h3 style="margin:0 0 4px">{e(b)}</h3><p style="margin:0">{", ".join(lk(t, u) for t, u in ms)}.</p>'
                       f'<p style="margin:6px 0 0;color:var(--mute)">{e(g)}</p></div>' for b, ms, g in THUC_DON)
    luong = "".join(f"<li>{e(x)}</li>" for x in LUONG)
    hoi = "".join(f'<div class="card"><h3 style="margin:0 0 4px">{e(q)}</h3><p style="margin:0">{e(t)}</p></div>' for q, t in HOI)
    body = f"""<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › Món Tết 2027</nav>
<h1>Tết Đinh Mùi 2027 nấu gì? Món dễ làm và lịch mua sắm</h1>
<p class="lead">Mùng 1 Tết rơi vào thứ Bảy 6/2/2027. Tháng Chạp năm nay thiếu, chỉ tới ngày 29, nên việc bếp núc phải xong sớm hơn mọi năm một ngày. Dưới đây là lịch chuẩn bị, thực đơn từ tất niên tới mùng 3 và công thức từng món.</p>
<h2>Lịch chuẩn bị</h2>
{lich}
<h2>Thực đơn từ tất niên tới mùng 3 cho nhà 4 người</h2>
<p>Thực đơn xếp để món nấu một lần dùng được hai bữa. Bấm vào tên món để xem công thức, thích món nào thì đổi món đó.</p>
{thuc_don}
<h2>Mua bao nhiêu là đủ?</h2>
<p>Ước lượng cho 4 người lớn, nhà đông khách thì cộng thêm theo số mâm.</p>
<ul>{luong}</ul>
<h2>{mons.count('class="card"')} món cho mâm cỗ và đãi khách</h2>
{mons}
<p>Còn dưa hành, thịt đông, củ kiệu, xôi gấc? Xem <a href="/mon/mon-tet/">tất cả công thức món Tết</a>.</p>
<a class="cta" href="/tet/sam-tet/">🛒 Danh sách sắm Tết 2027<small>bánh mứt, đồ khô, trang trí</small></a>
<p>Chưa biết mâm cỗ gồm món gì? Xem <a href="/tet/mam-co/">mâm cỗ ba miền</a>.</p>
<h2>Hỏi nhanh về Tết 2027</h2>
{hoi}
<h2>Đồ bếp nên có trước Tết</h2>
{do}
<a class="cta" href="/?ref=tet">🎲 Hết đồ Tết rồi, hôm nay ăn gì?<small>xóc quẻ chọn món, miễn phí</small></a>
<p style="font-size:13px;color:var(--mute)">Các nút Shopee là liên kết tiếp thị liên kết: bạn mua giá vẫn như bình thường, homnayangi nhận một phần hoa hồng nhỏ để duy trì trang. Số sao và lượt bán lấy từ Shopee, có thể đổi theo ngày.</p>"""
    path = "/tet/"
    os.makedirs(os.path.join(ROOT, "tet"), exist_ok=True)
    open(os.path.join(ROOT, "tet", "index.html"), "w", encoding="utf-8").write(
        page("Tết 2027 nấu gì? Thực đơn tất niên tới mùng 3, lịch chuẩn bị | Hôm nay ăn gì",
             "Mùng 1 Tết Đinh Mùi là 6/2/2027. Thực đơn cho nhà 4 người từ tất niên tới mùng 3, lịch chuẩn bị từng ngày, lượng cần mua và công thức từng món.",
             path, body, crumbs([("Hôm nay ăn gì", "/"), ("Món Tết 2027", path)])))
    print("trang Tết")
    return [(path, "0.9")]
