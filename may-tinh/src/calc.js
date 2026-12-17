// Công thức tính – thuần JS, không phụ thuộc giao diện (test được bằng node).
// Thông số luật cập nhật 17/12/2026. Khi luật đổi: sửa P ở đây + tăng phiên bản app.
export const P = {
  capNhat: '12/2026',
  // Thuế TNCN từ kỳ tính thuế 2026: NQ 110/2025/UBTVQH15 + Luật Thuế TNCN 2025 (biểu 5 bậc)
  giamTruBanThan: 15_500_000,
  giamTruNPT: 6_200_000,
  bacThue: [[10e6, 0.05], [30e6, 0.10], [60e6, 0.20], [100e6, 0.30], [Infinity, 0.35]],
  // Bảo hiểm người lao động: BHXH 8%, BHYT 1,5%, BHTN 1%
  tyLeNLD: { bhxh: 0.08, bhyt: 0.015, bhtn: 0.01 },
  // Doanh nghiệp: BHXH 17,5% (gồm TNLĐ-BNN 0,5%), BHYT 3%, BHTN 1%
  tyLeDN: { bhxh: 0.175, bhyt: 0.03, bhtn: 0.01 },
  luongCoSo: 2_530_000, // từ 01/7/2026 (trần BHXH, BHYT = 20 lần)
  luongVung: { 1: 5_310_000, 2: 4_730_000, 3: 4_140_000, 4: 3_700_000 }, // NĐ 293/2025, từ 01/01/2026 (trần BHTN = 20 lần)
  // Giá điện sinh hoạt 5 bậc từ 01/11/2026 (QĐ 2892/QĐ-BCT), chưa VAT
  bacDien: [[100, 1901], [100, 2289], [200, 2894], [300, 3456], [Infinity, 3844]],
  vatDien: 8,
};

const r0 = (n) => Math.round(n);

export function thueTNCN(tnTinhThue, bac = P.bacThue) {
  let con = Math.max(0, tnTinhThue), truoc = 0, thue = 0; const chiTiet = [];
  for (const [den, ts] of bac) {
    if (con <= 0) break;
    const phan = Math.min(con, den - truoc);
    if (phan > 0) { thue += phan * ts; chiTiet.push({ tu: truoc, den, ts, phan, thue: phan * ts }); }
    con -= phan; truoc = den;
  }
  return { thue: r0(thue), chiTiet };
}

// Lương Gross → Net. luongBH: lương đóng bảo hiểm (bỏ trống = bằng gross)
export function grossToNet({ gross, npt = 0, vung = 1, luongBH }) {
  const base = luongBH > 0 ? luongBH : gross;
  const capXH = 20 * P.luongCoSo, capTN = 20 * P.luongVung[vung];
  const bXH = Math.min(base, capXH), bTN = Math.min(base, capTN);
  const bhxh = r0(bXH * P.tyLeNLD.bhxh), bhyt = r0(bXH * P.tyLeNLD.bhyt), bhtn = r0(bTN * P.tyLeNLD.bhtn);
  const bh = bhxh + bhyt + bhtn;
  const giamTru = P.giamTruBanThan + npt * P.giamTruNPT;
  const tnTinhThue = Math.max(0, gross - bh - giamTru);
  const { thue, chiTiet } = thueTNCN(tnTinhThue);
  const dn = r0(bXH * (P.tyLeDN.bhxh + P.tyLeDN.bhyt) + bTN * P.tyLeDN.bhtn);
  return { gross, bhxh, bhyt, bhtn, bh, giamTru, tnTinhThue, thue, chiTiet, net: gross - bh - thue, dnDong: dn, tongChiPhi: gross + dn };
}

// Net → Gross: tìm nhị phân (hàm net tăng đơn điệu theo gross)
export function netToGross({ net, npt = 0, vung = 1, luongBH }) {
  let lo = net, hi = net * 3 + 50e6;
  for (let i = 0; i < 80; i++) {
    const mid = (lo + hi) / 2;
    if (grossToNet({ gross: mid, npt, vung, luongBH }).net < net) lo = mid; else hi = mid;
  }
  return grossToNet({ gross: Math.ceil(hi), npt, vung, luongBH });
}

export function tienDien(kwh, vat = P.vatDien, bac = P.bacDien) {
  let con = Math.max(0, kwh), sum = 0; const chiTiet = [];
  bac.forEach(([sl, gia], i) => {
    if (con <= 0) return;
    const dung = Math.min(con, sl);
    chiTiet.push({ bac: i + 1, kwh: dung, gia, tien: dung * gia });
    sum += dung * gia; con -= dung;
  });
  const thue = r0(sum * vat / 100);
  return { chuaVat: r0(sum), thue, tong: r0(sum) + thue, chiTiet };
}

// Vay trả góp. kieu: 'giam' (dư nợ giảm dần, gốc đều) | 'deu' (trả đều mỗi tháng)
export function vay({ goc, laiNam, thang, kieu = 'giam' }) {
  const r = laiNam / 100 / 12, n = Math.max(1, Math.round(thang));
  const bang = []; let du = goc, tongLai = 0;
  const a = kieu === 'deu' ? (r === 0 ? goc / n : goc * r / (1 - Math.pow(1 + r, -n))) : 0;
  for (let k = 1; k <= n; k++) {
    const lai = du * r;
    const tg = kieu === 'deu' ? (k === n ? du : a - lai) : goc / n;
    du = Math.max(0, du - tg); tongLai += lai;
    bang.push({ ky: k, goc: r0(tg), lai: r0(lai), tra: r0(tg + lai), con: r0(du) });
  }
  return { bang, tongLai: r0(tongLai), tongTra: r0(goc + tongLai), thangDau: bang[0]?.tra || 0, thangCuoi: bang[n - 1]?.tra || 0 };
}

// Gửi tiết kiệm: lãi cuối kỳ, có thể tái tục gốc + lãi nhiều kỳ
export function tietKiem({ goc, laiNam, kyThang, soKy = 1, taiTucLai = true }) {
  const bang = []; let von = goc, tongLai = 0;
  for (let k = 1; k <= Math.max(1, soKy); k++) {
    const lai = r0(von * laiNam / 100 * kyThang / 12);
    tongLai += lai; if (taiTucLai) von += lai;
    bang.push({ ky: k, lai, von: taiTucLai ? von : goc + tongLai });
  }
  return { bang, tongLai, nhan: goc + tongLai };
}

// Chia tiền đi chơi: ai đã trả bao nhiêu → ai chuyển cho ai (ít lượt chuyển nhất có thể)
export function chiaNhom(nguoi, lamTron = 1000) {
  const ds = nguoi.filter((x) => x.ten);
  const tong = ds.reduce((s, x) => s + (x.tra || 0), 0);
  const moi = ds.length ? tong / ds.length : 0;
  const bal = ds.map((x) => ({ ten: x.ten, du: (x.tra || 0) - moi }));
  const no = bal.filter((b) => b.du < -0.5).map((b) => ({ ...b, du: -b.du })).sort((a, b) => b.du - a.du);
  const co = bal.filter((b) => b.du > 0.5).sort((a, b) => b.du - a.du);
  const chuyen = []; let i = 0, j = 0;
  while (i < no.length && j < co.length) {
    const t = Math.min(no[i].du, co[j].du);
    const tien = Math.round(t / lamTron) * lamTron;
    if (tien > 0) chuyen.push({ tu: no[i].ten, den: co[j].ten, tien });
    no[i].du -= t; co[j].du -= t;
    if (no[i].du < 0.5) i++; if (co[j].du < 0.5) j++;
  }
  return { tong, moi: r0(moi), chuyen };
}

export function chiaDeu({ tong, nguoi, phiPct = 0, giam = 0, lamTron = 1000 }) {
  const sau = Math.max(0, tong - giam) * (1 + phiPct / 100);
  const n = Math.max(1, nguoi);
  const moi = Math.ceil(sau / n / lamTron) * lamTron;
  return { sau: r0(sau), moi, du: moi * n - r0(sau) };
}

// Vàng: 1 lượng (cây) = 10 chỉ = 37,5 g; 1 chỉ = 10 phân
export const DV_VANG = [['luong', 'Lượng (cây)', 37.5], ['chi', 'Chỉ', 3.75], ['phan', 'Phân', 0.375], ['g', 'Gram', 1], ['oz', 'Ounce (troy)', 31.1034768]];
export function doiVang(sl, dv) { const g = sl * (DV_VANG.find((d) => d[0] === dv)?.[2] || 1); return DV_VANG.map(([k, ten, gg]) => ({ k, ten, v: g / gg })); }

// Đất đai
export const DV_DAT = [['m2', 'm²', 1], ['saoB', 'Sào Bắc Bộ', 360], ['saoT', 'Sào Trung Bộ', 500], ['cong', 'Công (tầm nhỏ, Nam Bộ)', 1000], ['congL', 'Công tầm lớn (Nam Bộ)', 1296], ['mauB', 'Mẫu Bắc Bộ', 3600], ['mauT', 'Mẫu Trung Bộ', 5000], ['ha', 'Hécta (ha)', 10000], ['km2', 'km²', 1e6]];
export function doiDat(sl, dv) { const m = sl * (DV_DAT.find((d) => d[0] === dv)?.[2] || 1); return DV_DAT.map(([k, ten, mm]) => ({ k, ten, v: m / mm })); }

export function gachLat({ dai, rong, gD, gR, haoHut = 5, vienHop = 0 }) {
  const dt = dai * rong, dtVien = (gD / 100) * (gR / 100);
  const vien = dtVien > 0 ? Math.ceil(dt / dtVien * (1 + haoHut / 100)) : 0;
  return { dt, vien, hop: vienHop > 0 ? Math.ceil(vien / vienHop) : 0 };
}
export function sonTuong({ dai, rong, cao, tru = 0, lop = 2, dinhMuc = 10, tran = false }) {
  const dt = Math.max(0, 2 * (dai + rong) * cao - tru + (tran ? dai * rong : 0));
  const lit = dinhMuc > 0 ? dt * lop / dinhMuc : 0;
  return { dt, lit, thung18: Math.ceil(lit / 18), thung5: Math.ceil(lit / 5) };
}

// BMI ngưỡng châu Á (WHO khu vực Tây Thái Bình Dương)
export function bmi(kg, cm) {
  const m = cm / 100; const v = m > 0 ? kg / (m * m) : 0;
  const lv = v < 18.5 ? ['Thiếu cân', '#f59f00'] : v < 23 ? ['Bình thường', '#2f9e44'] : v < 25 ? ['Thừa cân', '#f59f00'] : v < 30 ? ['Béo phì độ I', '#e03131'] : ['Béo phì độ II', '#c92a2a'];
  return { v, nhan: lv[0], mau: lv[1], tu: 18.5 * m * m, den: 22.9 * m * m };
}

// Ô tô lăn bánh (tham khảo, các khoản sửa được)
export const KV_XE = { hn: { ten: 'Hà Nội', tb: 12, bien: 20_000_000 }, hcm: { ten: 'TP.HCM', tb: 10, bien: 20_000_000 }, tp: { ten: 'TP trực thuộc TW khác', tb: 10, bien: 1_000_000 }, tinh: { ten: 'Tỉnh khác', tb: 10, bien: 1_000_000 }, huyen: { ten: 'Xã, huyện vùng III', tb: 10, bien: 200_000 } };
export function lanBanh({ gia, tbPct, bien, dangKiem = 340_000, duongBo = 1_560_000, tnds = 480_700, khac = 0 }) {
  const truocBa = r0(gia * tbPct / 100);
  const ds = [['Giá xe', gia], [`Lệ phí trước bạ ${tbPct}%`, truocBa], ['Biển số', bien], ['Đăng kiểm', dangKiem], ['Phí đường bộ 1 năm', duongBo], ['Bảo hiểm TNDS bắt buộc', tnds]];
  if (khac) ds.push(['Khoản khác', khac]);
  return { ds, tong: ds.reduce((s, x) => s + x[1], 0) };
}

export function soNgay(a, b) { return Math.round((b - a) / 86400000); }
