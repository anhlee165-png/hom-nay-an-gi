// 12 máy tính. Mỗi máy: ô nhập (nhớ lần trước) → thẻ kết quả.
import { useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';
import { C, s, Card, Seg } from './ui';
import { money, num, parseDec, docTien, fmtTyping } from './fmt';
import { useInputs } from './store';
import { MoneyField, moneyHint, NumField, Row2, Chips, Result, Table, Note } from './kit';
import * as K from './calc';

const pct = (v) => num(v * 100, 1) + '%';

function Luong({ onPro }) {
  const [v, set] = useInputs('luong', { chieu: 'g2n', tien: '30.000.000', npt: 0, vung: 1, bh: '' });
  const a = docTien(v.tien), luongBH = docTien(v.bh);
  const r = v.chieu === 'g2n' ? K.grossToNet({ gross: a, npt: v.npt, vung: v.vung, luongBH }) : K.netToGross({ net: a, npt: v.npt, vung: v.vung, luongBH });
  return (<>
    <Card>
      <Seg value={v.chieu} onChange={(x) => set({ chieu: x })} options={[['g2n', 'Gross → Net'], ['n2g', 'Net → Gross']]} />
      <MoneyField label={v.chieu === 'g2n' ? 'Lương Gross (tổng, trước bảo hiểm và thuế)' : 'Lương Net (thực nhận mong muốn)'} value={v.tien} onChange={(t) => set({ tien: t })} hint={moneyHint(a)} />
      <Chips label="Số người phụ thuộc" value={v.npt} onChange={(x) => set({ npt: x })} options={[0, 1, 2, 3, 4].map((n) => [n, String(n)])} />
      <Chips label="Vùng (nơi công ty hoạt động)" value={v.vung} onChange={(x) => set({ vung: x })} options={[[1, 'Vùng I'], [2, 'Vùng II'], [3, 'Vùng III'], [4, 'Vùng IV']]} />
      <MoneyField label="Lương đóng bảo hiểm (bỏ trống nếu bằng Gross)" value={v.bh} onChange={(t) => set({ bh: t })} />
    </Card>
    <Result tool="luong" title={v.chieu === 'g2n' ? 'Lương thực nhận (Net)' : 'Lương Gross cần thỏa thuận'} big={money(v.chieu === 'g2n' ? r.net : r.gross)}
      rows={[['Lương Gross', money(r.gross)], ['BHXH 8%', '-' + money(r.bhxh)], ['BHYT 1,5%', '-' + money(r.bhyt)], ['BHTN 1%', '-' + money(r.bhtn)],
        ['Giảm trừ gia cảnh', money(r.giamTru)], ['Thu nhập tính thuế', money(r.tnTinhThue)], ['Thuế TNCN', '-' + money(r.thue)], ['Thực nhận (Net)', money(r.net), true],
        ['Công ty đóng bảo hiểm thêm', money(r.dnDong)], ['Tổng chi phí công ty trả', money(r.tongChiPhi)]]} />
    {r.chiTiet.length ? <Table head={['Bậc', 'Phần thu nhập', 'Thuế suất', 'Thuế']} rows={r.chiTiet.map((b, i) => [i + 1, money(b.phan), pct(b.ts), money(b.thue)])} onPro={onPro} /> : null}
    <Note>Theo luật áp dụng từ kỳ tính thuế 2026: giảm trừ bản thân 15,5 triệu, người phụ thuộc 6,2 triệu/tháng; biểu thuế 5 bậc (5–35%). Trần đóng BHXH, BHYT 20 lần lương cơ sở ({money(20 * K.P.luongCoSo)}); BHTN 20 lần lương tối thiểu vùng. Kết quả tham khảo, số chính xác theo bảng lương công ty.</Note>
  </>);
}

function Dien() {
  const [v, set] = useInputs('dien', { kwh: '250', vat: 8, cu: '', moi: '' });
  const kwh = v.cu && v.moi ? Math.max(0, parseDec(v.moi) - parseDec(v.cu)) : parseDec(v.kwh);
  const r = K.tienDien(kwh, v.vat);
  return (<>
    <Card>
      <NumField label="Số điện dùng trong tháng" value={v.kwh} onChange={(t) => set({ kwh: t, cu: '', moi: '' })} suffix="kWh" />
      <Text style={[s.label, { marginTop: 10 }]}>Hoặc nhập chỉ số công tơ</Text>
      <Row2>{[<NumField key="a" label="Chỉ số cũ" value={v.cu} onChange={(t) => set({ cu: t })} />, <NumField key="b" label="Chỉ số mới" value={v.moi} onChange={(t) => set({ moi: t })} />]}</Row2>
      <Chips label="Thuế GTGT" value={v.vat} onChange={(x) => set({ vat: x })} options={[[8, '8%'], [10, '10%']]} />
    </Card>
    <Result tool="dien" title={`Tiền điện ${num(kwh, 0)} kWh`} big={money(r.tong)} sub={`Trung bình ${money(kwh ? r.tong / kwh : 0)}/kWh`}
      rows={[...r.chiTiet.map((b) => [`Bậc ${b.bac}: ${num(b.kwh, 0)} kWh × ${money(b.gia)}`, money(b.tien)]), ['Cộng chưa thuế', money(r.chuaVat)], [`Thuế GTGT ${v.vat}%`, money(r.thue)], ['Tổng tiền', money(r.tong), true]]} />
    <Note>Biểu giá điện sinh hoạt 5 bậc áp dụng từ 01/11/2026 (bậc 1: 0–100 kWh, 2: 101–200, 3: 201–400, 4: 401–700, 5: từ 701). Nhà thuê trọ có hợp đồng đủ điều kiện được tính theo định mức số người.</Note>
  </>);
}

function Vay({ onPro }) {
  const [v, set] = useInputs('vay', { goc: '500.000.000', lai: '9', thang: '120', kieu: 'giam', donVi: 'thang' });
  const thang = parseDec(v.thang) * (v.donVi === 'nam' ? 12 : 1);
  const r = K.vay({ goc: docTien(v.goc), laiNam: parseDec(v.lai), thang, kieu: v.kieu });
  return (<>
    <Card>
      <MoneyField label="Số tiền vay" value={v.goc} onChange={(t) => set({ goc: t })} hint={moneyHint(docTien(v.goc))} />
      <Row2>{[<NumField key="a" label="Lãi suất" value={v.lai} onChange={(t) => set({ lai: t })} suffix="%/năm" />, <NumField key="b" label="Thời hạn" value={v.thang} onChange={(t) => set({ thang: t })} suffix={v.donVi === 'nam' ? 'năm' : 'tháng'} />]}</Row2>
      <Chips value={v.donVi} onChange={(x) => set({ donVi: x })} options={[['thang', 'Tính theo tháng'], ['nam', 'Tính theo năm']]} />
      <Text style={s.label}>Cách trả</Text>
      <Seg value={v.kieu} onChange={(x) => set({ kieu: x })} options={[['giam', 'Dư nợ giảm dần'], ['deu', 'Trả đều mỗi tháng']]} />
    </Card>
    <Result tool="vay" title={v.kieu === 'deu' ? 'Trả mỗi tháng' : 'Trả tháng đầu'} big={money(r.thangDau)} sub={v.kieu === 'giam' ? `Giảm dần tới ${money(r.thangCuoi)} tháng cuối` : null}
      rows={[['Số tiền vay', money(docTien(v.goc))], ['Thời hạn', `${num(thang, 0)} tháng`], ['Tổng tiền lãi', money(r.tongLai)], ['Tổng phải trả', money(r.tongTra), true]]} />
    <Table head={['Kỳ', 'Gốc', 'Lãi', 'Phải trả', 'Còn nợ']} rows={r.bang.map((b) => [b.ky, money(b.goc), money(b.lai), money(b.tra), money(b.con)])} onPro={onPro} />
    <Note>Dư nợ giảm dần: gốc chia đều, lãi tính trên số còn nợ (ngân hàng hay dùng). Trả đều: mỗi tháng trả một số như nhau (vay tiêu dùng, trả góp). Lãi suất thả nổi sau ưu đãi sẽ làm số thật thay đổi.</Note>
  </>);
}

function TietKiem({ onPro }) {
  const [v, set] = useInputs('tk', { goc: '100.000.000', lai: '5,5', ky: 12, soKy: '1' });
  const r = K.tietKiem({ goc: docTien(v.goc), laiNam: parseDec(v.lai), kyThang: v.ky, soKy: Math.max(1, Math.round(parseDec(v.soKy))) });
  return (<>
    <Card>
      <MoneyField label="Số tiền gửi" value={v.goc} onChange={(t) => set({ goc: t })} hint={moneyHint(docTien(v.goc))} />
      <NumField label="Lãi suất" value={v.lai} onChange={(t) => set({ lai: t })} suffix="%/năm" />
      <Chips label="Kỳ hạn" value={v.ky} onChange={(x) => set({ ky: x })} options={[[1, '1 tháng'], [3, '3 tháng'], [6, '6 tháng'], [9, '9 tháng'], [12, '12 tháng'], [24, '24 tháng'], [36, '36 tháng']]} />
      <NumField label="Số kỳ gửi liên tiếp (tự tái tục cả gốc lẫn lãi)" value={v.soKy} onChange={(t) => set({ soKy: t })} suffix="kỳ" />
    </Card>
    <Result tool="tk" title="Nhận về khi đáo hạn" big={money(r.nhan)} rows={[['Tiền gốc', money(docTien(v.goc))], ['Tiền lãi', money(r.tongLai), true], ['Tổng thời gian', `${v.ky * r.bang.length} tháng`]]} />
    {r.bang.length > 1 ? <Table head={['Kỳ', 'Lãi kỳ này', 'Gốc + lãi']} rows={r.bang.map((b) => [b.ky, money(b.lai), money(b.von)])} onPro={onPro} /> : null}
    <Note>Tính theo lãi cuối kỳ: lãi = gốc × lãi suất năm × số tháng / 12. Rút trước hạn thường chỉ hưởng lãi không kỳ hạn.</Note>
  </>);
}

function Chia() {
  const [v, set] = useInputs('chia', { kieu: 'deu', tong: '1.250.000', nguoi: '5', phi: '0', giam: '', tron: 1000, ds: [{ ten: 'An', tra: '600.000' }, { ten: 'Bình', tra: '0' }, { ten: 'Chi', tra: '300.000' }] });
  if (v.kieu === 'deu') {
    const r = K.chiaDeu({ tong: docTien(v.tong), nguoi: Math.max(1, Math.round(parseDec(v.nguoi))), phiPct: parseDec(v.phi), giam: docTien(v.giam), lamTron: v.tron });
    return (<>
      <Card>
        <Seg value={v.kieu} onChange={(x) => set({ kieu: x })} options={[['deu', 'Chia đều hóa đơn'], ['nhom', 'Ai trả bao nhiêu']]} />
        <MoneyField label="Tổng hóa đơn" value={v.tong} onChange={(t) => set({ tong: t })} hint={moneyHint(docTien(v.tong))} />
        <Row2>{[<NumField key="a" label="Số người" value={v.nguoi} onChange={(t) => set({ nguoi: t })} suffix="người" />, <NumField key="b" label="Phí phục vụ / VAT" value={v.phi} onChange={(t) => set({ phi: t })} suffix="%" />]}</Row2>
        <MoneyField label="Giảm giá, voucher (nếu có)" value={v.giam} onChange={(t) => set({ giam: t })} />
        <Chips label="Làm tròn lên" value={v.tron} onChange={(x) => set({ tron: x })} options={[[1, 'Không'], [1000, '1.000đ'], [5000, '5.000đ'], [10000, '10.000đ']]} />
      </Card>
      <Result tool="chia" title="Mỗi người góp" big={money(r.moi)} rows={[['Tổng phải trả', money(r.sau)], ['Thu đủ', money(r.moi * Math.max(1, Math.round(parseDec(v.nguoi))))], ['Dư (do làm tròn)', money(r.du)]]} />
    </>);
  }
  const ds = v.ds.map((x) => ({ ten: x.ten.trim(), tra: docTien(x.tra) }));
  const r = K.chiaNhom(ds, v.tron > 1 ? v.tron : 1);
  const edit = (i, patch) => set({ ds: v.ds.map((x, k) => (k === i ? { ...x, ...patch } : x)) });
  return (<>
    <Card>
      <Seg value={v.kieu} onChange={(x) => set({ kieu: x })} options={[['deu', 'Chia đều hóa đơn'], ['nhom', 'Ai trả bao nhiêu']]} />
      <Text style={s.label}>Mỗi người đã trả bao nhiêu (ăn uống, xăng, phòng…)</Text>
      {v.ds.map((x, i) => (
        <View key={i} style={{ flexDirection: 'row', gap: 8, marginBottom: 8, alignItems: 'center' }}>
          <TextInput style={[s.input, { flex: 1 }]} value={x.ten} onChangeText={(t) => edit(i, { ten: t })} placeholder="Tên" placeholderTextColor="#aab" />
          <TextInput style={[s.input, { flex: 1.3, fontWeight: '700' }]} value={x.tra} keyboardType="number-pad" inputMode="numeric" onChangeText={(t) => edit(i, { tra: fmtTyping(t) })} placeholder="0" placeholderTextColor="#aab" />
          <Pressable hitSlop={8} onPress={() => set({ ds: v.ds.filter((_, k) => k !== i) })}><Text style={{ fontSize: 18, color: C.sub }}>✕</Text></Pressable>
        </View>
      ))}
      <Pressable onPress={() => set({ ds: [...v.ds, { ten: '', tra: '' }] })} style={{ padding: 10, borderRadius: 10, borderWidth: 1, borderStyle: 'dashed', borderColor: C.primary, alignItems: 'center' }}>
        <Text style={{ color: C.primary, fontWeight: '700' }}>+ Thêm người</Text>
      </Pressable>
    </Card>
    <Result tool="chia" title={`Mỗi người chịu (${ds.filter((x) => x.ten).length} người)`} big={money(r.moi)} sub={`Tổng chi cả nhóm ${money(r.tong)}`}
      summary={r.chuyen.map((c) => `${c.tu} → ${c.den} ${money(c.tien)}`).join(' · ')}
      rows={r.chuyen.length ? r.chuyen.map((c) => [`${c.tu} chuyển cho ${c.den}`, money(c.tien), true]) : [['Mọi người đã trả đủ phần mình', '✓']]} />
  </>);
}

function Vang() {
  const [v, set] = useInputs('vang', { sl: '1', dv: 'chi', gia: '', giaDv: 'chi' });
  const r = K.doiVang(parseDec(v.sl), v.dv);
  const g = r.find((x) => x.k === 'g').v;
  const giaG = docTien(v.gia) / (K.DV_VANG.find((d) => d[0] === v.giaDv)?.[2] || 1);
  return (<>
    <Card>
      <NumField label="Số lượng vàng" value={v.sl} onChange={(t) => set({ sl: t })} />
      <Chips value={v.dv} onChange={(x) => set({ dv: x })} options={K.DV_VANG.map(([k, t]) => [k, t])} />
      <MoneyField label="Giá bán ra hôm nay (xem ở tiệm vàng, tùy chọn)" value={v.gia} onChange={(t) => set({ gia: t })} hint={moneyHint(docTien(v.gia))} />
      <Chips value={v.giaDv} onChange={(x) => set({ giaDv: x })} options={[['chi', 'Giá mỗi chỉ'], ['luong', 'Giá mỗi lượng']]} />
    </Card>
    <Result tool="vang" title={`${num(parseDec(v.sl), 3)} ${K.DV_VANG.find((d) => d[0] === v.dv)[1].toLowerCase()} vàng`} big={giaG ? money(g * giaG) : num(g, 3) + ' g'} sub={giaG ? `≈ ${num(g, 3)} gram` : null}
      rows={r.map((x) => [x.ten, num(x.v, 4)])} />
    <Note>1 lượng (1 cây) = 10 chỉ = 37,5 g · 1 chỉ = 10 phân = 3,75 g · 1 ounce = 31,1 g. Giá vàng thay đổi từng giờ, app không tự tải giá (chạy không cần mạng).</Note>
  </>);
}

function Dat() {
  const [v, set] = useInputs('dat', { sl: '1', dv: 'saoB', gia: '' });
  const r = K.doiDat(parseDec(v.sl), v.dv);
  const m2 = r[0].v, gia = docTien(v.gia);
  return (<>
    <Card>
      <NumField label="Diện tích" value={v.sl} onChange={(t) => set({ sl: t })} />
      <Chips value={v.dv} onChange={(x) => set({ dv: x })} options={K.DV_DAT.map(([k, t]) => [k, t])} />
      <MoneyField label="Giá mỗi m² (tùy chọn)" value={v.gia} onChange={(t) => set({ gia: t })} hint={moneyHint(gia)} />
    </Card>
    <Result tool="dat" title="Quy đổi diện tích" big={num(m2, 2) + ' m²'} sub={gia ? `Thành tiền ${money(m2 * gia)}` : null} rows={r.slice(1).map((x) => [x.ten, num(x.v, 4)])} />
    <Note>Sào, mẫu, công khác nhau theo vùng: sào Bắc Bộ 360 m², sào Trung Bộ ~500 m², công Nam Bộ 1.000 m² (tầm lớn 1.296 m²). Khi mua bán, căn cứ diện tích m² trên sổ đỏ.</Note>
  </>);
}

function XayDung() {
  const [v, set] = useInputs('xd', { kieu: 'gach', dai: '5', rong: '4', cao: '3,2', gach: '60x60', gD: '60', gR: '60', hao: '5', hop: '4', tru: '4', lop: 2, dm: '10', tran: false });
  const [gD, gR] = v.gach === 'khac' ? [parseDec(v.gD), parseDec(v.gR)] : v.gach.split('x').map(Number);
  const dai = parseDec(v.dai), rong = parseDec(v.rong);
  return (<>
    <Card>
      <Seg value={v.kieu} onChange={(x) => set({ kieu: x })} options={[['gach', 'Lát gạch nền'], ['son', 'Sơn tường']]} />
      <Row2>{[<NumField key="a" label="Chiều dài phòng" value={v.dai} onChange={(t) => set({ dai: t })} suffix="m" />, <NumField key="b" label="Chiều rộng" value={v.rong} onChange={(t) => set({ rong: t })} suffix="m" />]}</Row2>
      {v.kieu === 'gach' ? (<>
        <Chips label="Kích thước gạch (cm)" value={v.gach} onChange={(x) => set({ gach: x })} options={['30x30', '40x40', '50x50', '60x60', '80x80', '60x120', 'khac'].map((k) => [k, k === 'khac' ? 'Khác' : k])} />
        {v.gach === 'khac' ? <Row2>{[<NumField key="a" label="Dài viên" value={v.gD} onChange={(t) => set({ gD: t })} suffix="cm" />, <NumField key="b" label="Rộng viên" value={v.gR} onChange={(t) => set({ gR: t })} suffix="cm" />]}</Row2> : null}
        <Row2>{[<NumField key="a" label="Hao hụt" value={v.hao} onChange={(t) => set({ hao: t })} suffix="%" />, <NumField key="b" label="Số viên mỗi hộp" value={v.hop} onChange={(t) => set({ hop: t })} suffix="viên" />]}</Row2>
      </>) : (<>
        <Row2>{[<NumField key="a" label="Chiều cao tường" value={v.cao} onChange={(t) => set({ cao: t })} suffix="m" />, <NumField key="b" label="Trừ cửa, cửa sổ" value={v.tru} onChange={(t) => set({ tru: t })} suffix="m²" />]}</Row2>
        <Chips label="Số lớp sơn" value={v.lop} onChange={(x) => set({ lop: x })} options={[[1, '1 lớp'], [2, '2 lớp'], [3, '3 lớp']]} />
        <NumField label="Định mức (xem trên thùng sơn)" value={v.dm} onChange={(t) => set({ dm: t })} suffix="m²/lít/lớp" />
        <Chips label="Sơn cả trần" value={v.tran} onChange={(x) => set({ tran: x })} options={[[false, 'Không'], [true, 'Có']]} />
      </>)}
    </Card>
    {v.kieu === 'gach' ? (() => { const r = K.gachLat({ dai, rong, gD, gR, haoHut: parseDec(v.hao), vienHop: parseDec(v.hop) }); return (
      <Result tool="xd" title={`Gạch ${gD}x${gR} cho ${num(r.dt, 2)} m²`} big={`${num(r.vien, 0)} viên`} rows={[['Diện tích sàn', num(r.dt, 2) + ' m²'], ['Đã cộng hao hụt', v.hao + '%'], r.hop ? ['Số hộp cần mua', `${r.hop} hộp`, true] : null]} />); })()
      : (() => { const r = K.sonTuong({ dai, rong, cao: parseDec(v.cao), tru: parseDec(v.tru), lop: v.lop, dinhMuc: parseDec(v.dm), tran: v.tran }); return (
      <Result tool="xd" title={`Sơn ${num(r.dt, 1)} m² × ${v.lop} lớp`} big={`${num(r.lit, 1)} lít`} rows={[['Diện tích cần sơn', num(r.dt, 1) + ' m²'], ['Thùng 18 lít', `${r.thung18} thùng`], ['Hoặc lon 5 lít', `${r.thung5} lon`]]} />); })()}
    <Note>Số liệu ước tính để đi mua vật liệu. Gạch chéo, phòng nhiều góc nên cộng hao hụt 8–10%.</Note>
  </>);
}

function BMI() {
  const [v, set] = useInputs('bmi', { kg: '60', cm: '165' });
  const r = K.bmi(parseDec(v.kg), parseDec(v.cm));
  return (<>
    <Card>
      <Row2>{[<NumField key="a" label="Cân nặng" value={v.kg} onChange={(t) => set({ kg: t })} suffix="kg" />, <NumField key="b" label="Chiều cao" value={v.cm} onChange={(t) => set({ cm: t })} suffix="cm" />]}</Row2>
    </Card>
    <Result tool="bmi" title="Chỉ số BMI" big={num(r.v, 1)} bigColor={r.mau} sub={r.nhan}
      rows={[['Cân nặng hợp lý với chiều cao này', `${num(r.tu, 1)} – ${num(r.den, 1)} kg`], ['Thiếu cân', 'dưới 18,5'], ['Bình thường', '18,5 – 22,9'], ['Thừa cân', '23 – 24,9'], ['Béo phì', 'từ 25']]} />
    <Note>Ngưỡng BMI cho người châu Á (WHO khu vực Tây Thái Bình Dương, Bộ Y tế dùng). Chỉ để tham khảo, không thay lời khuyên của bác sĩ. Không dùng cho trẻ em, phụ nữ mang thai.</Note>
  </>);
}

function PhanTram() {
  const [v, set] = useInputs('pt', { kieu: 'giam', a: '450.000', b: '30', c: '' });
  const A = docTien(v.a), B = parseDec(v.b), Cn = docTien(v.c);
  const kieu = v.kieu;
  let res;
  if (kieu === 'giam') res = <Result tool="pt" title={`Giảm ${num(B, 1)}%`} big={money(A * (1 - B / 100))} rows={[['Giá gốc', money(A)], ['Tiết kiệm', money(A * B / 100), true]]} />;
  else if (kieu === 'cua') res = <Result tool="pt" title={`${num(B, 2)}% của ${money(A)}`} big={money(A * B / 100)} rows={[['Cộng thêm', money(A * (1 + B / 100))], ['Trừ đi', money(A * (1 - B / 100))]]} />;
  else if (kieu === 'goc') res = <Result tool="pt" title="Giá gốc trước khi giảm" big={money(B < 100 ? A / (1 - B / 100) : 0)} rows={[['Giá đã giảm', money(A)], ['Mức giảm', num(B, 1) + '%']]} />;
  else { const d = A ? (Cn - A) / A : 0; res = <Result tool="pt" title={d >= 0 ? 'Tăng' : 'Giảm'} big={num(Math.abs(d) * 100, 2) + '%'} bigColor={d >= 0 ? C.thu : C.chi} rows={[['Từ', money(A)], ['Thành', money(Cn)], ['Chênh lệch', money(Cn - A)]]} />; }
  return (<>
    <Card>
      <Chips value={kieu} onChange={(x) => set({ kieu: x })} options={[['giam', 'Giá sau giảm'], ['cua', 'X% của số'], ['goc', 'Tìm giá gốc'], ['tang', 'Tăng/giảm bao nhiêu %']]} />
      <MoneyField label={kieu === 'goc' ? 'Giá đã giảm' : kieu === 'tang' ? 'Số cũ' : 'Số tiền'} value={v.a} onChange={(t) => set({ a: t })} />
      {kieu === 'tang' ? <MoneyField label="Số mới" value={v.c} onChange={(t) => set({ c: t })} /> : <NumField label="Phần trăm" value={v.b} onChange={(t) => set({ b: t })} suffix="%" />}
    </Card>
    {res}
  </>);
}

function LanBanh() {
  const [v, set] = useInputs('xe', { gia: '600.000.000', kv: 'hn', tb: '', bien: '', khac: '' });
  const kv = K.KV_XE[v.kv];
  const tbPct = v.tb !== '' ? parseDec(v.tb) : kv.tb;
  const bien = v.bien !== '' ? docTien(v.bien) : kv.bien;
  const r = K.lanBanh({ gia: docTien(v.gia), tbPct, bien, khac: docTien(v.khac) });
  return (<>
    <Card>
      <MoneyField label="Giá xe niêm yết (đã có VAT)" value={v.gia} onChange={(t) => set({ gia: t })} hint={moneyHint(docTien(v.gia))} />
      <Chips label="Nơi đăng ký" value={v.kv} onChange={(x) => set({ kv: x, tb: '', bien: '' })} options={Object.entries(K.KV_XE).map(([k, x]) => [k, x.ten])} />
      <Row2>{[<NumField key="a" label="Trước bạ" value={v.tb} placeholder={String(kv.tb)} onChange={(t) => set({ tb: t })} suffix="%" />, <MoneyField key="b" label="Phí biển số" value={v.bien} placeholder={money(kv.bien).replace('đ', '')} onChange={(t) => set({ bien: t })} />]}</Row2>
      <MoneyField label="Khoản khác (phụ kiện, bảo hiểm thân vỏ…)" value={v.khac} onChange={(t) => set({ khac: t })} />
    </Card>
    <Result tool="xe" title="Giá lăn bánh ô tô (dưới 10 chỗ, cá nhân)" big={money(r.tong)} sub={`Thêm ${money(r.tong - docTien(v.gia))} so với giá xe`} rows={r.ds.map(([a, b]) => [a, money(b)]).concat([['Tổng lăn bánh', money(r.tong), true]])} />
    <Note>Số tham khảo: trước bạ ô tô lần đầu 10–12% tùy tỉnh (có thời kỳ được giảm 50% với xe lắp ráp trong nước); các khoản phí có thể đổi theo quy định mới. Hỏi đại lý để có số chính xác.</Note>
  </>);
}

function Ngay() {
  const d = new Date(); const t = `${d.getDate()}/${d.getMonth() + 1}/${d.getFullYear()}`;
  const [v, set] = useInputs('ngay', { kieu: 'giua', a: t, b: `1/1/${d.getFullYear() + 1}`, n: '100' });
  const pd = (x) => { const m = String(x).match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/); return m ? new Date(+m[3], +m[2] - 1, +m[1]) : null; };
  const A = pd(v.a), B = pd(v.b);
  const thu = (x) => ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'][x.getDay()];
  const f = (x) => `${thu(x)}, ${x.getDate()}/${x.getMonth() + 1}/${x.getFullYear()}`;
  let res = null;
  if (v.kieu === 'giua' && A && B) { const n = K.soNgay(A, B); res = <Result tool="ngay" title={`Từ ${v.a} đến ${v.b}`} big={`${num(n, 0)} ngày`} rows={[['Khoảng', `${Math.floor(Math.abs(n) / 7)} tuần ${Math.abs(n) % 7} ngày`], ['Tính cả ngày đầu', `${num(Math.abs(n) + 1, 0)} ngày`], ['Ngày bắt đầu', f(A)], ['Ngày kết thúc', f(B)]]} />; }
  if (v.kieu === 'cong' && A) { const n = Math.round(parseDec(v.n)); const r = new Date(A); r.setDate(r.getDate() + n); res = <Result tool="ngay" title={`${v.a} cộng ${n} ngày`} big={`${r.getDate()}/${r.getMonth() + 1}/${r.getFullYear()}`} sub={thu(r)} rows={[]} />; }
  return (<>
    <Card>
      <Seg value={v.kieu} onChange={(x) => set({ kieu: x })} options={[['giua', 'Số ngày giữa 2 ngày'], ['cong', 'Cộng thêm ngày']]} />
      <NumFieldText label="Ngày bắt đầu (ngày/tháng/năm)" value={v.a} onChange={(x) => set({ a: x })} />
      {v.kieu === 'giua' ? <NumFieldText label="Ngày kết thúc" value={v.b} onChange={(x) => set({ b: x })} /> : <NumFieldText label="Số ngày (số âm để lùi lại)" value={v.n} onChange={(x) => set({ n: x })} />}
    </Card>
    {res || <Note>Nhập ngày dạng 17/12/2026.</Note>}
  </>);
}
const NumFieldText = ({ label, value, onChange }) => (<View><Text style={s.label}>{label}</Text><TextInput style={s.input} value={value} onChangeText={onChange} keyboardType="numbers-and-punctuation" placeholder="17/12/2026" placeholderTextColor="#aab" /></View>);

export const TOOLS = [
  { id: 'luong', icon: '💼', ten: 'Lương Gross ⇄ Net', mo: 'Thuế TNCN, BHXH 2026', C: Luong },
  { id: 'dien', icon: '⚡', ten: 'Tiền điện', mo: 'Bậc thang 5 bậc mới', C: Dien },
  { id: 'vay', icon: '🏦', ten: 'Vay trả góp', mo: 'Mỗi tháng trả bao nhiêu', C: Vay },
  { id: 'tk', icon: '🐷', ten: 'Gửi tiết kiệm', mo: 'Lãi nhận khi đáo hạn', C: TietKiem },
  { id: 'chia', icon: '🍻', ten: 'Chia tiền nhóm', mo: 'Ai chuyển ai bao nhiêu', C: Chia },
  { id: 'vang', icon: '🪙', ten: 'Vàng', mo: 'Chỉ, lượng, gram, giá trị', C: Vang },
  { id: 'dat', icon: '🌾', ten: 'Đất đai', mo: 'm², sào, công, mẫu, ha', C: Dat },
  { id: 'xd', icon: '🧱', ten: 'Gạch & sơn', mo: 'Bao nhiêu viên, mấy thùng', C: XayDung },
  { id: 'pt', icon: '🏷️', ten: 'Phần trăm, giảm giá', mo: 'Sale 30% còn bao nhiêu', C: PhanTram },
  { id: 'xe', icon: '🚗', ten: 'Giá lăn bánh ô tô', mo: 'Trước bạ, biển số, phí', C: LanBanh },
  { id: 'bmi', icon: '⚖️', ten: 'BMI', mo: 'Cân nặng chuẩn người Việt', C: BMI },
  { id: 'ngay', icon: '📅', ten: 'Tính ngày', mo: 'Còn bao nhiêu ngày', C: Ngay },
];
