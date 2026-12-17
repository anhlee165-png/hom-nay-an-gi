// Định dạng tiền, ngày theo kiểu Việt Nam. Không phụ thuộc Intl để chạy giống nhau trên mọi máy.
export const money = (n) => {
  const s = Math.round(Math.abs(Number(n) || 0)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return (n < 0 ? '-' : '') + s + 'đ';
};
export const short = (n) => {
  const a = Math.abs(n);
  if (a >= 1e9) return (n / 1e9).toFixed(1).replace('.0', '').replace('.', ',') + ' tỷ';
  if (a >= 1e6) return (n / 1e6).toFixed(1).replace('.0', '').replace('.', ',') + 'tr';
  if (a >= 1e3) return Math.round(n / 1e3) + 'k';
  return String(Math.round(n));
};
// "50k" → 50000, "1tr2" → 1200000, "1,5tr" → 1500000, "120.000" → 120000
export function parseAmount(txt) {
  let s = String(txt || '').toLowerCase().replace(/\s|đ|vnd/g, '');
  if (!s) return 0;
  let m = s.match(/^(\d+)(?:[.,](\d+))?(tr|triệu|m|k|ng|nghìn|ngàn)(\d*)$/);
  if (m) {
    const unit = /^(tr|triệu|m)$/.test(m[3]) ? 1e6 : 1e3;
    const whole = Number(m[1]);
    const frac = m[2] || m[4] || '';
    return Math.round(whole * unit + (frac ? Number('0.' + frac) * unit : 0));
  }
  return Number(s.replace(/[^\d]/g, '')) || 0;
}
export const pad = (n) => String(n).padStart(2, '0');
export const toKey = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export const today = () => toKey(new Date());
export const fromKey = (k) => { const [y, m, d] = k.split('-').map(Number); return new Date(y, m - 1, d || 1); };
export const addDays = (k, n) => { const d = fromKey(k); d.setDate(d.getDate() + n); return toKey(d); };
export const ymOf = (k) => k.slice(0, 7);
export const addMonths = (ym, n) => { const [y, m] = ym.split('-').map(Number); const d = new Date(y, m - 1 + n, 1); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}`; };
export const monthLabel = (ym) => { const [y, m] = ym.split('-'); return `Tháng ${Number(m)}/${y}`; };
const WD = ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'];
export function dayLabel(k) {
  const t = today();
  if (k === t) return 'Hôm nay';
  if (k === addDays(t, -1)) return 'Hôm qua';
  const d = fromKey(k);
  return `${WD[d.getDay()]}, ${d.getDate()}/${d.getMonth() + 1}`;
}
export const daysInMonth = (ym) => { const [y, m] = ym.split('-').map(Number); return new Date(y, m, 0).getDate(); };

// Số thường kiểu Việt: 1.234,5
export function num(n, dp = 2) {
  if (!isFinite(n)) return '—';
  const f = Math.pow(10, dp); const v = Math.round(n * f) / f;
  const [i, d] = Math.abs(v).toString().split('.');
  return (v < 0 ? '-' : '') + i.replace(/\B(?=(\d{3})+(?!\d))/g, '.') + (d ? ',' + d : '');
}
// Đọc số có dấu thập phân: "5,5" hoặc "5.5" → 5.5 (dùng cho %, kg, m)
export const parseDec = (t) => { const v = parseFloat(String(t || '').replace(/\s/g, '').replace(',', '.')); return isFinite(v) ? v : 0; };
// Gõ tiền: chỉ giữ chữ số, chèn dấu chấm nghìn
export const fmtTyping = (t) => { const d = String(t || '').replace(/[^\d]/g, '').replace(/^0+(?=\d)/, ''); return d.replace(/\B(?=(\d{3})+(?!\d))/g, '.'); };
export const docTien = (t) => Number(String(t || '').replace(/[^\d]/g, '')) || 0;
// Đọc số tiền thành chữ ngắn: 26.215.000 → "26,2 triệu"
export function chuTien(n) {
  const a = Math.abs(n);
  if (a >= 1e9) return num(n / 1e9, 2) + ' tỷ';
  if (a >= 1e6) return num(n / 1e6, 2) + ' triệu';
  if (a >= 1e3) return num(n / 1e3, 0) + ' nghìn';
  return num(n, 0);
}
