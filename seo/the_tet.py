"""Tạo thẻ ảnh /tet/anh/*.jpg: chạy file này từ gốc repo (ra /tmp/card/*.html, khổ 1080x1350) rồi chụp từng trang bằng Chromium."""
import json,html,sys
sys.path.insert(0,'seo')
from build_mon import slugify,thoi_gian
import build_tet2 as t
e=html.escape
CSS="""*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#fff8f1;font-family:Inter,'Be Vietnam Pro','Noto Sans',sans-serif;color:#1e1b18;padding:64px 64px 0;position:relative}
.k{color:#c8321a;font-weight:700;font-size:32px}h1{font-size:76px;line-height:1.1;margin:10px 0 28px;letter-spacing:-1px}.s{font-size:32px;color:#7a6f66;margin-bottom:28px}
ol,ul{padding:0;list-style:none}li{font-size:32px;line-height:1.38;margin-bottom:18px;display:flex;gap:20px}li b.n{flex:0 0 52px;height:52px;border-radius:50%;background:#c8321a;color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px}
.f{position:absolute;left:0;right:0;bottom:0;background:#c8321a;color:#fff;padding:28px 64px;font-size:32px;font-weight:700;display:flex;justify-content:space-between}
.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:28px}.g h2,.c h2{font-size:38px;color:#c8321a;margin-bottom:18px}.g li,.c li{font-size:31px;margin-bottom:16px}.c{display:grid;grid-template-columns:1fr 1fr;gap:36px 48px}.o{flex:0 0 34px;height:34px;border:3px solid #c8321a;border-radius:8px;margin-top:5px}.nl{font-size:30px;line-height:1.45;border-top:3px solid #efd9c6;border-bottom:3px solid #efd9c6;padding:20px 0;margin-bottom:28px}"""
def w(f,b,url): open(f'/tmp/card/{f}.html','w').write(f'<meta charset=utf-8><style>{CSS}</style>{b}<div class=f><span>{url}</span><span>Hôm nay ăn gì?</span></div>')
import os;os.makedirs('/tmp/card',exist_ok=True)
for ten,c in json.load(open('seo/cong_thuc_tet.json')).items():
    s=slugify(ten)
    w(s,f'<div class=k>Món Tết miền {c["mien"]}</div><h1>{e(ten)}</h1><div class=nl><b>Cần có:</b> '+", ".join(f'{e(a[:1].lower()+a[1:])} ({e(b)})' for a,b,_ in c['nl'])+'</div><ol>'+"".join(f'<li><b class=n>{i}</b><span>{e(b)}</span></li>' for i,b in enumerate(c['buoc'],1))+'</ol>','homnayangi.xyz/tet')
w('mam-co','<div class=k>Tết Đinh Mùi 2027</div><h1>Mâm cỗ Tết ba miền có gì?</h1><div class=s>Mỗi nhà một nếp, đây là những món hay gặp.</div><div class=g>'+"".join('<div><h2>'+n.replace('Mâm cỗ Tết miền ','Miền ')+'</h2><ul>'+"".join(f'<li>{e(m)}</li>' for m,_ in x)+'</ul></div>' for n,_,x in t.MAM)+'</div>','homnayangi.xyz/tet/mam-co/')
L=[("Đồ khô, mua sớm",["Nếp, đậu xanh","Miến, măng khô","Nấm hương, mộc nhĩ","Nước mắm, gia vị","Lạp xưởng, tôm khô"]),("Bánh mứt, trà",["2 đến 3 loại mứt","Hạt dưa, hạt điều","Trà, nước uống","Khay đựng mứt"]),("Trước Tết 2 đến 3 ngày",["Thịt heo, gà, giò chả","Lá dong hoặc lá chuối","Rau, dưa, củ kiệu","Trái cây mâm ngũ quả"]),("Nhà cửa, lì xì",["Bao lì xì, đổi tiền lẻ","Hoa, cây quất, cành đào","Đèn, dây trang trí","Đồ dùng dọn dẹp"])]
w('sam-tet','<div class=k>Tết Đinh Mùi 2027 · mùng 1 là thứ Bảy 6/2</div><h1>Danh sách sắm Tết khỏi quên</h1><div class=s>Lưu hình lại, mua món nào gạch món đó.</div><div class=c>'+"".join(f'<div><h2>{a}</h2><ul>'+"".join(f'<li><span class=o></span>{x}</li>' for x in b)+'</ul></div>' for a,b in L)+'</div>','homnayangi.xyz/tet/sam-tet/')
