"""Trang con mùa Tết 2027: /tet/sam-tet/ (hàng Tết, link tiếp thị liên kết Shopee) và /tet/mam-co/ (mâm cỗ ba miền), /tet/<món>/ (công thức ở seo/cong_thuc_tet.json).
AL Group 25/12/2026. Hàng hoá ở seo/hang_tet.json: 'p' = shopid/itemid; giá, sao, lượt bán theo Shopee ngày cap_nhat."""
import json, os, html, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_mon import anh_commons, cong_thuc, ld_cong_thuc, thoi_gian, slugify, lc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda t: html.escape(str(t), quote=True)
GHI = ('<p style="font-size:13px;color:var(--mute)">Các nút Shopee là liên kết tiếp thị liên kết: bạn mua giá vẫn như bình thường, homnayangi nhận một phần '
       'hoa hồng nhỏ để duy trì trang. Chúng tôi chưa dùng thử từng món; số sao và lượt bán lấy từ Shopee, giá đổi theo ngày.</p>')

def link(p, sub):
    return ("https://s.shopee.vn/an_redir?origin_link=" + urllib.parse.quote("https://shopee.vn/product/" + p, safe="")
            + "&affiliate_id=17399130532&sub_id=" + sub)

def the(x, ngay, sub):
    return (f'<div class="card"><h3 style="margin:0 0 4px">{e(x["ten"])}</h3><p style="margin:0 0 8px;color:var(--mute)">'
            f'Khoảng {format(x["gia"], ",").replace(",", ".")}đ · {e(x["sao"])}★ · đã bán {e(x["ban"])} (theo Shopee ngày {e(ngay)})</p>'
            f'<a href="{e(link(x["p"], sub))}" rel="sponsored nofollow noopener" target="_blank">Xem giá hôm nay trên Shopee</a> '
            f'<small>(link tiếp thị liên kết)</small></div>')

# Mâm cỗ: (món, slug trang công thức nếu có)
MAM = [
    ("Mâm cỗ Tết miền Bắc", "Mâm truyền thống thường tính theo bát và đĩa, nhà ít người thì chọn 6 đến 8 món là đủ đầy.", [
        ("Bánh chưng", "banh-chung-mini"), ("Gà luộc", "T:Gà luộc"), ("Giò lụa, giò xào", None), ("Nem rán", "cha-gio"),
        ("Canh măng khô chân giò", "T:Canh măng khô chân giò"), ("Miến gà", "T:Miến gà"), ("Xôi gấc hoặc xôi ngũ sắc", "xoi-ngu-sac"),
        ("Dưa hành muối", "T:Dưa hành muối"), ("Thịt đông", "T:Thịt đông"), ("Nộm chua ngọt", "nom-hoa-chuoi")]),
    ("Mâm cỗ Tết miền Trung", "Nhiều món cuốn và món mặn để được lâu, ăn kèm dưa món cho đỡ ngán.", [
        ("Bánh tét", "T:Bánh tét nhân đậu thịt"), ("Thịt heo ngâm nước mắm", "T:Thịt heo ngâm nước mắm"), ("Dưa món", "T:Dưa món"), ("Tré hoặc nem chua", None),
        ("Chả bò", None), ("Gà bóp rau răm", None), ("Tôm rim", "tom-rim"), ("Cuốn thịt heo với rau và bánh tráng", None)]),
    ("Mâm cỗ Tết miền Nam", "Trời nóng nên hợp món canh thanh và món kho ăn dần với cơm hoặc bánh tráng.", [
        ("Bánh tét", "T:Bánh tét nhân đậu thịt"), ("Thịt kho trứng nước dừa", "thit-kho-trung"), ("Canh khổ qua dồn thịt", "T:Canh khổ qua dồn thịt"),
        ("Củ kiệu tôm khô", "T:Củ kiệu tôm khô"), ("Lạp xưởng", None), ("Chả giò", "cha-gio"), ("Gỏi cuốn", "goi-cuon"), ("Dưa giá", None)]),
]
KE = [
    ("Trước Tết 2 tuần", "Mua đồ khô: miến, măng, nấm, bánh tráng, nước mắm, lạp xưởng. Đặt khuôn, nồi, khay nếu cần giao hàng. Ngâm củ kiệu vì cần 7 đến 10 ngày mới ngấm."),
    ("Trước Tết 5 đến 7 ngày", "Muối dưa hành, làm dưa món. Cuốn chả giò, xếp khay cất ngăn đông."),
    ("Trước Tết 2 đến 3 ngày", "Gói và luộc bánh chưng, bánh tét. Ngâm măng, luộc lại nhiều nước. Kho nồi thịt."),
    ("Ngày làm cỗ", "Luộc gà, nấu canh, đồ xôi, chiên nem sau cùng để lên mâm còn nóng giòn."),
]

def duong(s):
    """slug trang món thường, hoặc 'T:<tên>' = công thức Tết ở /tet/<slug>/."""
    if not s:
        return None
    if s.startswith("T:"):
        return f"/tet/{slugify(s[2:])}/"
    return f"/mon/{s}/" if os.path.exists(os.path.join(ROOT, "mon", s, "index.html")) else None

# hàng gợi ý theo món: chỉ món thật sự dùng tới
HOP = {"Miến gà": ["688445715/25016633249"], "Thịt heo ngâm nước mắm": ["1072058003/43151415170"], "Dưa món": ["1072058003/43151415170"],
       "Củ kiệu tôm khô": ["305913391/14723122780"], "Canh khổ qua dồn thịt": ["688445715/25016633249"], "Thịt đông": ["1072058003/43151415170"]}

# lời mở, lỗi hay gặp, thay nguyên liệu, hỏi đáp riêng cho từng món Tết
THEM = json.load(open(os.path.join(ROOT, "seo", "them_tet.json"), encoding="utf-8"))

ANH = json.load(open(os.path.join(ROOT, "seo", "anh_tet.json"), encoding="utf-8"))  # ảnh thật giấy phép tự do, Wikimedia Commons

def muc(tieu_de, cap):
    return f"<h2>{e(tieu_de)}</h2>" + "".join(f'<div class="card"><b>{e(a)}</b><p style="margin:4px 0 0">{e(b)}</p></div>' for a, b in cap)

LICH_SAM = [
    ("Từ nay tới Chủ nhật 24/1", "Đặt đồ khô và đồ dùng giao hàng: miến, măng, nấm, bánh tráng, nồi, khuôn, hũ thuỷ tinh. Ngâm củ kiệu trong tuần 24 đến 27/1 cho kịp ngấm."),
    ("Thứ Bảy 30/1 (23 tháng Chạp, cúng ông Táo)", "Mua đồ cúng ông Táo, dọn bếp và tủ lạnh lấy chỗ. Bắt đầu muối dưa hành, làm dưa món."),
    ("Chủ nhật 31/1 đến thứ Ba 2/2 (24 đến 26 Chạp)", "Mua bánh mứt, hạt, trà, nước ngọt, bao lì xì. Mua lá, nếp, đậu xanh nếu tự gói bánh. Làm thịt ngâm mắm."),
    ("Thứ Tư 3/2 và thứ Năm 4/2 (27 và 28 Chạp)", "Gói, luộc bánh. Mua thịt, gà, giò chả, rau củ để được lâu. Hoa và mâm quả mua đợt này còn tươi qua Tết."),
    ("Thứ Sáu 5/2 (29 Chạp, giao thừa)", "Chỉ mua thêm rau thơm, đậu hũ, bún tươi. Năm nay không có ngày 30 Tết nên đừng để dành việc sang hôm sau."),
]
LUONG_SAM = [
    ("Bánh chưng hoặc bánh tét", "2 đến 3 cái cỡ vừa"), ("Gà", "1 con cúng giao thừa, thêm 1 con cất ngăn đông nếu cúng nhiều bữa"),
    ("Thịt heo", "2 đến 3 kg cho cả món kho, canh và nem"), ("Giò, chả", "1 kg"), ("Trứng", "20 quả"),
    ("Rau củ để lâu", "bắp cải, cà rốt, su hào, bí: khoảng 4 đến 5 kg"), ("Rau lá", "đủ ăn 2 ngày, phần sau mua khi chợ mở lại"),
    ("Miến, măng, nấm khô", "500 g miến, 200 g măng, 100 g nấm"), ("Bánh mứt, hạt", "1 đến 1,5 kg tất cả các loại"),
]
HOI_SAM = [
    ("Tết 2027 rơi vào ngày nào?", "Mùng 1 Tết Đinh Mùi là thứ Bảy 6/2/2027. Giao thừa là đêm thứ Sáu 5/2, tức 29 tháng Chạp, vì tháng này không có ngày 30."),
    ("Nên mua gì online, mua gì ngoài chợ?", "Đồ khô, bánh kẹo đóng gói, đồ trang trí và đồ bếp mua online để so giá. Thịt cá, rau, hoa và trái cây nên xem tận tay ngoài chợ."),
    ("Mua đồ khô cần nhìn gì?", "Xem ngày sản xuất, hạn dùng, tên nơi sản xuất và đánh giá có ảnh thật. Măng, mộc nhĩ, tôm khô màu quá trắng hoặc quá đỏ thì nên bỏ qua."),
    ("Làm sao để không lãng phí?", "Chia thịt thành phần đủ một bữa rồi mới cấp đông, ghi ngày lên túi. Ăn hết đồ tươi trước, đồ khô để sau. Bánh mứt chỉ bóc từng gói."),
]

def ghi(page, crumbs, path, ten, title, desc, body, them=None):
    d = os.path.join(ROOT, *path.strip("/").split("/"))
    os.makedirs(d, exist_ok=True)
    nav = f'<nav class="crumb"><a href="/">Hôm nay ăn gì</a> › <a href="/tet/">Món Tết 2027</a> › {e(ten)}</nav>\n'
    ld = [crumbs([("Hôm nay ăn gì", "/"), ("Món Tết 2027", "/tet/"), (ten, path)])] + (them or [])
    anh = f"/tet/anh/{path.strip('/').split('/')[-1]}.jpg"  # thẻ tóm tắt để lưu/chia sẻ (tạo bằng seo/the_tet.py)
    if os.path.exists(ROOT + anh):
        body += (f'<h2>Lưu hình này vào điện thoại</h2><p><a href="{anh}"><img src="{anh}" alt="{e(ten)}: thẻ tóm tắt" width="1080" height="1350" '
                 f'loading="lazy" style="width:100%;height:auto;border-radius:12px"></a></p>')
    t = page(title, desc, path, nav + body, ld)
    if os.path.exists(ROOT + anh):
        t = t.replace("https://homnayangi.xyz/web.png", "https://homnayangi.xyz" + anh)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(t)

def build(page, crumbs):
    h = json.load(open(os.path.join(ROOT, "seo", "hang_tet.json"), encoding="utf-8"))
    n = sum(len(g["do"]) for g in h["nhom"])
    nhom = "".join(f'<h2>{e(g["ten"])}</h2><p>{e(g["meo"])}</p>' + "".join(the(x, h["cap_nhat"], "homnayangitet") for x in g["do"]) for g in h["nhom"])
    ghi(page, crumbs, "/tet/sam-tet/", "Sắm Tết", "Sắm Tết 2027 cần mua gì? Danh sách và lịch mua cho gia đình | Hôm nay ăn gì",
        f"Danh sách sắm Tết Đinh Mùi 2027: bánh mứt, nguyên liệu nấu cỗ, đồ trang trí. {n} món chấm cao trên Shopee và mốc nên đặt hàng.",
        f"""<h1>Sắm Tết 2027: cần mua gì, mua lúc nào?</h1>
<p class="lead">Mùng 1 Tết Đinh Mùi là thứ Bảy 6/2/2027. Đồ khô và đồ dùng nên đặt trước ngày 24/1 vì sát Tết hàng hay giao chậm. Dưới đây là {n} món từ 4,7 sao, từ 1.000 lượt bán trên Shopee.</p>
<div class="card"><b>Mẹo khỏi mua thừa</b><p style="margin:4px 0 0">Ghi thực đơn mâm cỗ trước rồi mới lên danh sách. Năm nay tháng Chạp chỉ có 29 ngày, chợ thường mở lại sau mùng 3, nên đồ tươi tính đủ cho khoảng 3 đến 4 ngày là vừa.</p></div>
<h2>Lịch sắm Tết theo từng ngày</h2>
{"".join(f'<div class="card"><b>{e(a)}</b><p style="margin:4px 0 0">{e(b)}</p></div>' for a, b in LICH_SAM)}
<h2>Nhà 4 người nên mua bao nhiêu?</h2>
<p>Mức gợi ý cho khoảng 4 ngày Tết, có vài lượt khách. Nhà về quê hoặc ăn cỗ ở ông bà thì bớt một nửa đồ tươi.</p>
<div class="card"><ul style="margin:0;padding-left:20px">{"".join(f"<li><b>{e(a)}:</b> {e(b)}</li>" for a, b in LUONG_SAM)}</ul></div>
{nhom}
{muc("Hỏi nhanh khi sắm Tết", HOI_SAM)}
<a class="cta" href="/tet/mam-co/">🧧 Xem gợi ý mâm cỗ ba miền<small>kèm món đã có công thức</small></a>
<p>Cần nồi, chảo, máy xay thì xem <a href="/do-bep/">đồ bếp đáng mua</a>.</p>
{GHI}""")
    mam = ""
    for ten, mo, mon in MAM:
        li = "".join("<li>" + (f'<a href="{duong(s)}">{e(m)}</a> <small>(có công thức)</small>' if duong(s) else e(m)) + "</li>" for m, s in mon)
        mam += f'<h2>{e(ten)}</h2><p>{e(mo)}</p><div class="card"><ul style="margin:0;padding-left:20px">{li}</ul></div>'
    ke = "".join(f'<div class="card"><b>{e(a)}</b><p style="margin:4px 0 0">{e(b)}</p></div>' for a, b in KE)
    chon = "".join(the(x, h["cap_nhat"], "homnayangimamco") for x in h["nhom"][1]["do"] + [h["nhom"][2]["do"][1]])
    ghi(page, crumbs, "/tet/mam-co/", "Mâm cỗ ba miền", "Mâm cỗ Tết ba miền Bắc, Trung, Nam gồm những món gì? | Hôm nay ăn gì",
        "Gợi ý mâm cỗ Tết 2027 miền Bắc, miền Trung, miền Nam: món chính, món ăn kèm, thứ tự chuẩn bị và công thức từng món.",
        f"""<h1>Mâm cỗ Tết ba miền gồm những món gì?</h1>
<p class="lead">Mỗi nhà một nếp, dưới đây là những món hay gặp ở từng miền để bạn chọn cho vừa số người ăn. Món có đường dẫn là món đã có công thức từng bước.</p>
{mam}
<h2>Nhà ít người thì chọn món thế nào?</h2>
<p>Không cần làm đủ danh sách. Một mâm gọn cho 4 người nên có đủ năm vị trí, mỗi vị trí chọn một món:</p>
<ul><li><b>Bánh hoặc xôi:</b> bánh chưng, bánh tét hoặc xôi gấc.</li><li><b>Món mặn chính:</b> gà luộc (Bắc), thịt heo ngâm mắm (Trung), thịt kho trứng (Nam).</li><li><b>Món chiên hoặc cuốn:</b> nem rán, chả giò, cuốn thịt heo.</li><li><b>Canh:</b> măng khô chân giò, miến gà hoặc khổ qua dồn thịt.</li><li><b>Món chua giải ngấy:</b> dưa hành, dưa món hoặc củ kiệu.</li></ul>
<h2>Ba miền khác nhau ở đâu?</h2>
<p>Miền Bắc Tết lạnh nên có thịt đông, canh măng và bánh chưng gói lá dong. Mâm cổ truyền hay bày 4 bát, 4 đĩa, nhiều người hiểu là bốn mùa, bốn phương; nhà làm cỗ to thì 6 bát, 6 đĩa hoặc hơn.</p>
<p>Miền Trung chuộng món ngâm, món cuốn để được lâu và đậm vị: thịt ngâm nước mắm, tré, chả bò, ăn với dưa món và bánh tráng.</p>
<p>Miền Nam trời nắng, mâm cỗ có nồi thịt kho nước dừa ăn mấy ngày và canh khổ qua, nhiều người nấu với ý mong cái khổ của năm cũ qua đi.</p>
<h2>Làm món nào trước?</h2>
{ke}
<h2>Đồ khô nên mua trước</h2>
{chon}
<p>Danh sách đầy đủ ở trang <a href="/tet/sam-tet/">sắm Tết 2027</a>, lịch theo ngày ở trang <a href="/tet/">món Tết 2027</a>.</p>
<a class="cta" href="/?ref=mamco">🎲 Hết cỗ rồi, hôm nay ăn gì?<small>xóc quẻ chọn món, miễn phí</small></a>
{GHI}""")
    ct = json.load(open(os.path.join(ROOT, "seo", "cong_thuc_tet.json"), encoding="utf-8"))
    hang = {x["p"]: x for g in h["nhom"] for x in g["do"]}
    urls = [("/tet/sam-tet/", "0.9"), ("/tet/mam-co/", "0.9")]
    for ten, c in ct.items():
        path = f"/tet/{slugify(ten)}/"
        mua = "".join(the(hang[p], h["cap_nhat"], "homnayangitetmon") for p in HOP.get(ten, []))
        khac = sorted((k for k in ct if k != ten), key=lambda k: (ct[k]["mien"] != c["mien"], k))[:5]
        cho = f'<p><b>Lưu ý thời gian:</b> {e(c["cho"])}.</p>' if c.get("cho") else ""
        desc = f"Cách làm {lc(ten)} ngày Tết: {len(c['nl'])} nguyên liệu, {len(c['buoc'])} bước, khoảng {thoi_gian(c['phut'])}. Kèm cách bảo quản."
        t = THEM.get(ten, {})
        desc = t.get("ta", desc)
        mo = f'<p>{e(t["mo"])}</p>' if t.get("mo") else ""
        them = "".join(muc(k, t[m]) for k, m in [("Lỗi hay gặp và cách chữa", "loi"), ("Thiếu nguyên liệu thì thay bằng gì?", "thay"), (f"Hỏi nhanh về {lc(ten)}", "hoi")] if t.get(m))
        hinh, anh = "", None
        if ten in ANH:
            anh, aw, ah, nguon = anh_commons(ANH[ten])
            hinh = (f'<figure style="margin:0 0 16px"><img src="{anh}" alt="{e(ANH[ten].get("alt", ten))}" width="{aw}" height="{ah}" style="width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:16px;display:block">'
                    f'<figcaption style="font-size:13px;color:var(--mute);margin-top:4px">{nguon}</figcaption></figure>')
        ld = ld_cong_thuc(ten, path, desc, c, None, anh)
        if c.get("cho"):  # tổng thời gian thật còn cộng ngày chờ nên không ghi totalTime
            ld.pop("totalTime")
        ghi(page, crumbs, path, ten, f"Cách làm {lc(ten)} ngày Tết, từng bước dễ theo | Hôm nay ăn gì", desc,
            f"""<h1>Cách làm {e(lc(ten))} ngày Tết</h1>
<p class="lead">Món quen trong mâm cỗ {e(c["vung"])}. {len(c["buoc"])} bước, làm khoảng {thoi_gian(c["phut"])}{", chưa tính thời gian chờ" if c.get("cho") else ""}.</p>
{hinh}{mo}
{cong_thuc(ten, c)}
{cho}
<div class="card"><b>Bảo quản</b><p style="margin:4px 0 0">{e(c["luu"])}</p></div>
{them}
{"<h2>Nguyên liệu, đồ dùng mua sẵn</h2>" + mua if mua else ""}
<h2>Món Tết khác</h2>
<ul class="links">{"".join(f'<li><a href="/tet/{slugify(k)}/">{e(k)}</a> <small>· miền {e(ct[k]["mien"])}</small></li>' for k in khac)}</ul>
<a class="cta" href="/tet/mam-co/">🧧 Xem mâm cỗ ba miền<small>và thứ tự nên làm trước, làm sau</small></a>
<p>Lên danh sách mua ở trang <a href="/tet/sam-tet/">sắm Tết 2027</a>.</p>
{GHI if mua else ""}""", [ld])
        urls.append((path, "0.8"))
    print(len(urls), "trang con Tết")
    return urls
