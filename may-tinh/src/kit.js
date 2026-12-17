// Khối giao diện dùng chung cho các máy tính
import { Pressable, Share, Text, TextInput, View, ScrollView } from 'react-native';
import { C, s, Card, tell } from './ui';
import { fmtTyping, chuTien, money } from './fmt';
import { useStore, FREE_HISTORY } from './store';

export function MoneyField({ label, value, onChange, hint, suffix = 'đ', placeholder = '0' }) {
  return (
    <View>
      <Text style={s.label}>{label}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <TextInput style={[s.input, { flex: 1, minWidth: 0, fontSize: 18, fontWeight: '700' }]} keyboardType="number-pad" inputMode="numeric"
          value={value} onChangeText={(t) => onChange(fmtTyping(t))} placeholder={placeholder} placeholderTextColor="#aab" />
        <Text style={{ marginLeft: 8, color: C.sub, fontWeight: '700', minWidth: 18 }}>{suffix}</Text>
      </View>
      {hint ? <Text style={{ color: C.sub, fontSize: 12.5, marginTop: 4 }}>{hint}</Text> : null}
    </View>
  );
}
export const moneyHint = (n) => (n >= 1000 ? '≈ ' + chuTien(n) : null);

export function NumField({ label, value, onChange, suffix, style, placeholder = '0' }) {
  return (
    <View style={style}>
      <Text style={s.label}>{label}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <TextInput style={[s.input, { flex: 1, minWidth: 0 }]} keyboardType="decimal-pad" inputMode="decimal" value={String(value ?? '')}
          onChangeText={(t) => onChange(t.replace(/[^\d.,]/g, ''))} placeholder={placeholder} placeholderTextColor="#aab" />
        {suffix ? <Text style={{ marginLeft: 8, color: C.sub, fontWeight: '600' }}>{suffix}</Text> : null}
      </View>
    </View>
  );
}
export const Row2 = ({ children }) => <View style={{ flexDirection: 'row', gap: 10 }}>{children.map((c, i) => <View key={i} style={{ flex: 1, minWidth: 0 }}>{c}</View>)}</View>;

export function Chips({ label, value, options, onChange }) {
  return (
    <View>
      {label ? <Text style={s.label}>{label}</Text> : null}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {options.map(([v, t]) => (
          <Pressable key={String(v)} onPress={() => onChange(v)} style={{ paddingVertical: 8, paddingHorizontal: 12, borderRadius: 20, borderWidth: 1, borderColor: value === v ? C.primary : C.line, backgroundColor: value === v ? C.primary : '#fff' }}>
            <Text style={{ color: value === v ? '#fff' : C.text, fontWeight: '600', fontSize: 14 }}>{t}</Text>
          </Pressable>
        ))}
      </View>
    </View>
  );
}

// Thẻ kết quả: số to + các dòng chi tiết + nút Lưu / Chia sẻ
export function Result({ title, big, bigColor, sub, rows = [], tool, summary, children }) {
  const st = useStore();
  const text = `${title}: ${big}${sub ? ` (${sub})` : ''}\n${rows.filter((r) => r).map(([a, b]) => `• ${a}: ${b}`).join('\n')}\n— Tính bằng app Máy Tính Đời Sống (AL Group)`;
  const save = () => {
    st.addHistory({ tool, title, big, summary: summary || rows.filter(Boolean).slice(0, 3).map(([a, b]) => `${a}: ${b}`).join(' · ') });
    tell('Đã lưu', st.isPro ? 'Xem lại ở tab Lịch sử.' : `Xem lại ở tab Lịch sử. Bản miễn phí giữ ${FREE_HISTORY} kết quả gần nhất, Pro giữ không giới hạn.`);
  };
  return (
    <Card style={{ borderWidth: 1.5, borderColor: C.primary + '55' }}>
      <Text style={{ color: C.sub, fontWeight: '700' }}>{title}</Text>
      <Text style={{ fontSize: 30, fontWeight: '800', color: bigColor || C.primary, marginTop: 2 }} selectable>{big}</Text>
      {sub ? <Text style={{ color: C.sub }}>{sub}</Text> : null}
      <View style={{ marginTop: 8 }}>
        {rows.filter(Boolean).map(([a, b, bold], i) => (
          <View key={i} style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
            <Text style={{ color: C.sub, flex: 1, paddingRight: 8 }}>{a}</Text>
            <Text style={{ color: C.text, fontWeight: bold ? '800' : '600' }}>{b}</Text>
          </View>
        ))}
      </View>
      {children}
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 12 }}>
        <Pressable onPress={save} style={btn}><Text style={btnT}>💾 Lưu</Text></Pressable>
        <Pressable onPress={() => Share.share({ message: text }).catch(() => {})} style={btn}><Text style={btnT}>📤 Chia sẻ</Text></Pressable>
      </View>
    </Card>
  );
}
const btn = { flex: 1, backgroundColor: C.soft, paddingVertical: 11, borderRadius: 10, alignItems: 'center' };
const btnT = { color: C.primary, fontWeight: '700' };

// Bảng chi tiết (trả góp, tiết kiệm). Bản miễn phí xem 6 dòng đầu.
export function Table({ head, rows, onPro, freeRows = 6 }) {
  const st = useStore();
  const shown = st.isPro ? rows : rows.slice(0, freeRows);
  return (
    <Card>
      <ScrollView horizontal>
        <View>
          <View style={{ flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: C.line, paddingBottom: 6 }}>
            {head.map((h, i) => <Text key={i} style={{ width: i ? 104 : 44, fontWeight: '800', color: C.sub, fontSize: 12.5, textAlign: i ? 'right' : 'left' }}>{h}</Text>)}
          </View>
          {shown.map((r, k) => (
            <View key={k} style={{ flexDirection: 'row', paddingVertical: 5 }}>
              {r.map((c, i) => <Text key={i} style={{ width: i ? 104 : 44, color: C.text, fontSize: 13, textAlign: i ? 'right' : 'left' }}>{c}</Text>)}
            </View>
          ))}
        </View>
      </ScrollView>
      {rows.length > shown.length ? (
        <Pressable onPress={onPro} style={{ marginTop: 8, padding: 10, borderRadius: 10, backgroundColor: '#fff7e6' }}>
          <Text style={{ color: '#a86400', fontWeight: '700', textAlign: 'center' }}>🔒 Còn {rows.length - shown.length} dòng nữa · Mở bằng Pro</Text>
        </Pressable>
      ) : null}
    </Card>
  );
}

export const Note = ({ children }) => <Text style={{ color: C.sub, fontSize: 12.5, marginHorizontal: 20, marginTop: 10, lineHeight: 18 }}>{children}</Text>;
export { money };
