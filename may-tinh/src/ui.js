import { useEffect, useState } from 'react';
import { Alert, Platform, Pressable, StyleSheet, Text, View, Modal, ScrollView, KeyboardAvoidingView } from 'react-native';
import { monthLabel, addMonths } from './fmt';

export const C = {
  primary: '#0b7a75', primaryDark: '#075e5a', bg: '#f3f5fa', card: '#ffffff', text: '#1c2433', sub: '#6b7487',
  line: '#e6e9f0', chi: '#e03131', thu: '#2f9e44', warn: '#f59f00', soft: '#e3f3f1',
};

export function Card({ children, style }) { return <View style={[s.card, style]}>{children}</View>; }

export function Btn({ title, onPress, kind = 'primary', style, small, disabled }) {
  const bg = kind === 'primary' ? C.primary : kind === 'danger' ? C.chi : kind === 'ghost' ? 'transparent' : C.soft;
  const fg = kind === 'primary' || kind === 'danger' ? '#fff' : C.primary;
  return (
    <Pressable disabled={disabled} onPress={onPress} style={({ pressed }) => [s.btn, small && s.btnSmall, { backgroundColor: bg, opacity: disabled ? 0.4 : pressed ? 0.75 : 1 }, style]}>
      <Text style={[s.btnText, small && { fontSize: 14 }, { color: fg }]}>{title}</Text>
    </Pressable>
  );
}

export function MonthSwitcher({ ym, setYm, light }) {
  const col = light ? '#fff' : C.text;
  return (
    <View style={s.month}>
      <Pressable hitSlop={12} onPress={() => setYm(addMonths(ym, -1))} accessibilityLabel="Tháng trước"><Text style={[s.arrow, { color: col }]}>‹</Text></Pressable>
      <Text style={[s.monthText, { color: col }]}>{monthLabel(ym)}</Text>
      <Pressable hitSlop={12} onPress={() => setYm(addMonths(ym, 1))} accessibilityLabel="Tháng sau"><Text style={[s.arrow, { color: col }]}>›</Text></Pressable>
    </View>
  );
}

// Hộp hỏi/báo tự vẽ (chạy giống nhau trên điện thoại, web và trong khung xem thử chặn alert/confirm)
let showDialog = null;
// Trên điện thoại dùng Alert gốc (hiện được cả khi đang mở bảng trượt), trên web dùng hộp tự vẽ.
export function ask(title, msg, okText, onOk, danger) {
  if (Platform.OS !== 'web') return Alert.alert(title, msg, [{ text: 'Thôi', style: 'cancel' }, { text: okText, style: danger ? 'destructive' : 'default', onPress: onOk }]);
  showDialog?.({ title, msg, okText, onOk, danger });
}
export function tell(title, msg) { if (Platform.OS !== 'web') return Alert.alert(title, msg); showDialog?.({ title, msg }); }
export function DialogHost() {
  const [d, setD] = useState(null);
  useEffect(() => { showDialog = setD; return () => { showDialog = null; }; }, []);
  if (!d) return null;
  const close = () => setD(null);
  return (
    <Modal visible transparent animationType="fade" onRequestClose={close}>
      <View style={[s.backdrop, { justifyContent: 'center', alignItems: 'center', padding: 28 }]}>
        <View style={{ backgroundColor: '#fff', borderRadius: 18, padding: 20, width: '100%', maxWidth: 380 }}>
          <Text style={{ fontSize: 17, fontWeight: '800', color: C.text }}>{d.title}</Text>
          {d.msg ? <Text style={{ color: C.sub, marginTop: 8, lineHeight: 21 }}>{d.msg}</Text> : null}
          <View style={{ flexDirection: 'row', gap: 10, marginTop: 18 }}>
            {d.onOk ? <Btn kind="soft" title="Thôi" style={{ flex: 1 }} onPress={close} /> : null}
            <Btn kind={d.danger ? 'danger' : 'primary'} title={d.okText || 'Đã hiểu'} style={{ flex: 1 }} onPress={() => { close(); d.onOk?.(); }} />
          </View>
        </View>
      </View>
    </Modal>
  );
}

export function Sheet({ visible, onClose, title, children, footer }) {
  return (
    <Modal visible={visible} animationType="slide" transparent onRequestClose={onClose}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={s.backdrop}>
        <Pressable style={{ flex: 1 }} onPress={onClose} />
        <View style={s.sheet}>
          <View style={s.sheetHead}>
            <Text style={s.sheetTitle}>{title}</Text>
            <Pressable hitSlop={12} onPress={onClose} accessibilityLabel="Đóng"><Text style={{ fontSize: 22, color: C.sub }}>✕</Text></Pressable>
          </View>
          <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingBottom: 12 }}>{children}</ScrollView>
          {footer}
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

export function Seg({ value, options, onChange }) {
  return (
    <View style={s.seg}>
      {options.map(([v, label, color]) => (
        <Pressable key={v} onPress={() => onChange(v)} style={[s.segItem, value === v && { backgroundColor: color || C.primary }]}>
          <Text style={[s.segText, value === v && { color: '#fff' }]}>{label}</Text>
        </Pressable>
      ))}
    </View>
  );
}

export function Row({ title, sub, right, onPress, icon }) {
  return (
    <Pressable onPress={onPress} disabled={!onPress} style={({ pressed }) => [s.row, pressed && { backgroundColor: '#f6f8fc' }]}>
      {icon ? <Text style={{ fontSize: 22, width: 34 }}>{icon}</Text> : null}
      <View style={{ flex: 1 }}>
        <Text style={s.rowTitle}>{title}</Text>
        {sub ? <Text style={s.rowSub}>{sub}</Text> : null}
      </View>
      {right}
    </Pressable>
  );
}

export const s = StyleSheet.create({
  card: { backgroundColor: C.card, borderRadius: 16, padding: 16, marginHorizontal: 16, marginTop: 12, shadowColor: '#1c2433', shadowOpacity: 0.05, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 1 },
  btn: { paddingVertical: 14, paddingHorizontal: 18, borderRadius: 12, alignItems: 'center' },
  btnSmall: { paddingVertical: 8, paddingHorizontal: 12, borderRadius: 10 },
  btnText: { fontSize: 16, fontWeight: '700' },
  month: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 18 },
  arrow: { fontSize: 30, fontWeight: '300', paddingHorizontal: 6, lineHeight: 34 },
  monthText: { fontSize: 17, fontWeight: '700', minWidth: 130, textAlign: 'center' },
  backdrop: { flex: 1, backgroundColor: 'rgba(15,20,35,0.45)' },
  sheet: { backgroundColor: '#fff', borderTopLeftRadius: 20, borderTopRightRadius: 20, maxHeight: '92%', paddingHorizontal: 16, paddingTop: 12, paddingBottom: 18, width: '100%', maxWidth: 560, alignSelf: 'center' },
  sheetHead: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 },
  sheetTitle: { fontSize: 18, fontWeight: '800', color: C.text },
  seg: { flexDirection: 'row', backgroundColor: '#eef1f7', borderRadius: 12, padding: 4 },
  segItem: { flex: 1, paddingVertical: 10, alignItems: 'center', borderRadius: 9 },
  segText: { fontWeight: '700', color: C.sub, fontSize: 15 },
  row: { flexDirection: 'row', alignItems: 'center', paddingVertical: 12, gap: 6, borderBottomWidth: StyleSheet.hairlineWidth, borderBottomColor: C.line },
  rowTitle: { fontSize: 15.5, color: C.text, fontWeight: '600' },
  rowSub: { fontSize: 13, color: C.sub, marginTop: 2 },
  h2: { fontSize: 16, fontWeight: '800', color: C.text, marginBottom: 8 },
  label: { fontSize: 13, color: C.sub, fontWeight: '600', marginTop: 14, marginBottom: 6 },
  input: { borderWidth: 1, borderColor: C.line, borderRadius: 12, paddingHorizontal: 14, paddingVertical: 12, fontSize: 16, color: C.text, backgroundColor: '#fafbfd' },
});
