// Máy Tính Đời Sống – bộ máy tính hằng ngày cho người Việt, chạy hoàn toàn trên máy (offline). AL Group 2026.
import { useEffect, useState } from 'react';
import { ActivityIndicator, BackHandler, Linking, Platform, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { StoreProvider, useStore, TRIAL_DAYS, FREE_HISTORY } from './src/store';
import { C, s, Card, Sheet, Btn, Row, tell, ask, DialogHost } from './src/ui';
import { BRAND, BrandLine } from './src/brand';
import { TOOLS } from './src/tools';
import { P } from './src/calc';
import { money } from './src/fmt';
import AdBanner from './src/AdBanner';

const TABS = [['home', '🧮', 'Máy tính'], ['ls', '🕘', 'Lịch sử'], ['cd', '⚙️', 'Cài đặt']];

export default function App() {
  return (<SafeAreaProvider><StoreProvider><Main /></StoreProvider></SafeAreaProvider>);
}

function Main() {
  const st = useStore();
  const ins = useSafeAreaInsets();
  const [tab, setTab] = useState('home');
  const [tool, setTool] = useState(null);
  const [pro, setPro] = useState(false);
  useEffect(() => {
    const h = BackHandler.addEventListener('hardwareBackPress', () => { if (tool) { setTool(null); return true; } return false; });
    return () => h.remove();
  }, [tool]);
  if (!st) return <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: C.bg }}><ActivityIndicator color={C.primary} /></View>;
  const onPro = () => setPro(true);
  const T = tool && TOOLS.find((t) => t.id === tool);
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <StatusBar style="light" />
      <View style={{ flex: 1, width: '100%', maxWidth: 640, alignSelf: 'center' }}>
        {T ? (
          <View style={{ flex: 1 }}>
            <View style={{ backgroundColor: C.primary, paddingTop: ins.top + 8, paddingBottom: 12, paddingHorizontal: 12, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
              <Pressable hitSlop={12} onPress={() => setTool(null)} accessibilityLabel="Quay lại" style={{ paddingHorizontal: 6 }}><Text style={{ color: '#fff', fontSize: 30, lineHeight: 32 }}>‹</Text></Pressable>
              <Text style={{ color: '#fff', fontSize: 19, fontWeight: '800', flex: 1 }} numberOfLines={1}>{T.icon} {T.ten}</Text>
              <Pressable hitSlop={10} onPress={() => st.toggleFav(T.id)} accessibilityLabel="Yêu thích"><Text style={{ fontSize: 22, color: '#fff' }}>{st.data.fav.includes(T.id) ? '★' : '☆'}</Text></Pressable>
            </View>
            <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingBottom: 30 }}>
              <T.C onPro={onPro} />
              <AdBanner onPro={onPro} />
              <BrandLine />
            </ScrollView>
          </View>
        ) : tab === 'home' ? <Home top={ins.top} open={setTool} onPro={onPro} />
          : tab === 'ls' ? <LichSu top={ins.top} open={setTool} onPro={onPro} />
          : <CaiDat top={ins.top} onPro={onPro} />}
      </View>
      {!T && (
        <View style={{ flexDirection: 'row', backgroundColor: '#fff', borderTopWidth: 1, borderTopColor: C.line, paddingBottom: ins.bottom, height: 62 + ins.bottom }}>
          {TABS.map(([k, icon, label]) => (
            <Pressable key={k} onPress={() => setTab(k)} style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }} accessibilityRole="tab" accessibilityState={{ selected: tab === k }}>
              <Text style={{ fontSize: 21, opacity: tab === k ? 1 : 0.45 }}>{icon}</Text>
              <Text style={{ fontSize: 12, marginTop: 2, fontWeight: tab === k ? '800' : '500', color: tab === k ? C.primary : C.sub }}>{label}</Text>
            </Pressable>
          ))}
        </View>
      )}
      <ProSheet visible={pro} onClose={() => setPro(false)} />
      <DialogHost />
    </View>
  );
}

function Header({ top, title, sub }) {
  return (
    <View style={{ backgroundColor: C.primary, paddingTop: top + 14, paddingBottom: 18, paddingHorizontal: 20, borderBottomLeftRadius: 22, borderBottomRightRadius: 22 }}>
      <Text style={{ color: '#fff', fontSize: 23, fontWeight: '800' }}>{title}</Text>
      {sub ? <Text style={{ color: '#cdeeea', marginTop: 3 }}>{sub}</Text> : null}
    </View>
  );
}

function Tile({ t, onPress, fav }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => ({ width: '48%', backgroundColor: '#fff', borderRadius: 16, padding: 14, marginBottom: 12, opacity: pressed ? 0.8 : 1, shadowColor: '#1c2433', shadowOpacity: 0.05, shadowRadius: 6, shadowOffset: { width: 0, height: 2 }, elevation: 1 })}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
        <Text style={{ fontSize: 30 }}>{t.icon}</Text>
        {fav ? <Text style={{ color: '#f59f00', fontSize: 16 }}>★</Text> : null}
      </View>
      <Text style={{ fontWeight: '800', color: C.text, marginTop: 6, fontSize: 15 }}>{t.ten}</Text>
      <Text style={{ color: C.sub, fontSize: 12.5, marginTop: 2 }}>{t.mo}</Text>
    </Pressable>
  );
}

const bo = (x) => x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
function Home({ top, open, onPro }) {
  const st = useStore();
  const [q, setQ] = useState('');
  const fav = st.data.fav;
  const list = q ? TOOLS.filter((t) => bo(t.ten + ' ' + t.mo).includes(bo(q))) : [...TOOLS.filter((t) => fav.includes(t.id)), ...TOOLS.filter((t) => !fav.includes(t.id))];
  return (
    <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingBottom: 24 }}>
      <Header top={top} title="Máy Tính Đời Sống" sub="12 máy tính cho việc hằng ngày · không cần mạng" />
      <TextInput value={q} onChangeText={setQ} placeholder="🔍  Tìm: lương, điện, vàng, sào…" placeholderTextColor="#99a" style={[s.input, { marginHorizontal: 16, marginTop: 14, backgroundColor: '#fff' }]} />
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', paddingHorizontal: 16, marginTop: 12 }}>
        {list.map((t) => <Tile key={t.id} t={t} fav={fav.includes(t.id)} onPress={() => open(t.id)} />)}
      </View>
      {!list.length ? <Text style={{ textAlign: 'center', color: C.sub }}>Chưa có máy tính này. Góp ý cho tụi mình qua email nhé!</Text> : null}
      <AdBanner onPro={onPro} />
      <BrandLine />
    </ScrollView>
  );
}

function LichSu({ top, open, onPro }) {
  const st = useStore();
  const h = st.data.history;
  const d = (t) => { const x = new Date(t); return `${x.getDate()}/${x.getMonth() + 1} ${String(x.getHours()).padStart(2, '0')}:${String(x.getMinutes()).padStart(2, '0')}`; };
  return (
    <ScrollView contentContainerStyle={{ paddingBottom: 24 }}>
      <Header top={top} title="Lịch sử" sub={st.isPro ? 'Kết quả bạn đã lưu' : `Bản miễn phí giữ ${FREE_HISTORY} kết quả gần nhất`} />
      {!h.length ? <Card><Text style={{ color: C.sub, textAlign: 'center' }}>Chưa có kết quả nào. Bấm “💾 Lưu” dưới kết quả để giữ lại xem sau.</Text></Card> : (
        <Card>
          {h.map((x) => {
            const t = TOOLS.find((y) => y.id === x.tool);
            return <Row key={x.id} icon={t?.icon} title={`${x.title}: ${x.big}`} sub={`${d(x.at)}${x.summary ? ' · ' + x.summary : ''}`} onPress={() => t && open(t.id)}
              right={<Pressable hitSlop={10} onPress={() => st.delHistory(x.id)}><Text style={{ color: C.sub, fontSize: 16 }}>✕</Text></Pressable>} />;
          })}
          <Btn kind="ghost" small title="Xoá tất cả" onPress={() => ask('Xoá lịch sử?', 'Xoá mọi kết quả đã lưu.', 'Xoá', () => st.delHistory(), true)} style={{ marginTop: 8 }} />
        </Card>
      )}
      {!st.isPro ? <Card><Btn title="Lưu không giới hạn với Pro" onPress={onPro} /></Card> : null}
    </ScrollView>
  );
}

function CaiDat({ top, onPro }) {
  const st = useStore();
  const s0 = st.data.settings;
  const proText = s0.pro ? 'Đã mua' : s0.trialUntil > Date.now() ? `Đang dùng thử, còn ${Math.ceil((s0.trialUntil - Date.now()) / 864e5)} ngày` : 'Bỏ quảng cáo, lưu không giới hạn, bảng chi tiết đầy đủ';
  return (
    <ScrollView contentContainerStyle={{ paddingBottom: 24 }}>
      <Header top={top} title="Cài đặt" />
      <Card>
        <Row icon="⭐" title={`${BRAND.app} Pro`} sub={proText} onPress={onPro} right={<Text style={{ color: C.primary, fontWeight: '800' }}>{BRAND.proPrice}</Text>} />
        <Row icon="📜" title="Thông số luật đang dùng" sub={`Cập nhật ${P.capNhat}`} onPress={() => tell('Thông số đang dùng', `• Giảm trừ bản thân ${money(P.giamTruBanThan)}, người phụ thuộc ${money(P.giamTruNPT)}/tháng\n• Thuế TNCN 5 bậc: 5%, 10%, 20%, 30%, 35%\n• Lương cơ sở ${money(P.luongCoSo)}, lương tối thiểu vùng I ${money(P.luongVung[1])}\n• Giá điện bậc 1–5: ${P.bacDien.map((b) => b[1]).join(', ')} đ/kWh (chưa VAT)\n\nKhi luật đổi, app sẽ được cập nhật trên cửa hàng.`)} />
        <Row icon="✉️" title="Góp ý, báo lỗi" sub={BRAND.supportEmail} onPress={() => Linking.openURL(`mailto:${BRAND.supportEmail}?subject=${encodeURIComponent('Góp ý Máy Tính Đời Sống')}`)} />
        <Row icon="🔒" title="Chính sách quyền riêng tư" sub="Không thu thập dữ liệu, mọi thứ nằm trên máy bạn" onPress={() => Linking.openURL(BRAND.policy)} />
        <Row icon="🗑️" title="Xoá dữ liệu trong app" sub="Ô nhập đã nhớ, yêu thích, lịch sử" onPress={() => ask('Xoá dữ liệu?', 'Đưa app về như mới cài. Không hoàn tác được.', 'Xoá', () => st.resetAll(), true)} />
      </Card>
      <Card>
        <Text style={s.h2}>Giới thiệu</Text>
        <Text style={{ color: C.sub, lineHeight: 21 }}>{BRAND.app} {BRAND.version} gom 12 máy tính hay dùng của người Việt: lương Gross–Net, tiền điện, vay trả góp, gửi tiết kiệm, chia tiền nhóm, vàng, đất đai, gạch sơn, phần trăm, giá lăn bánh, BMI, tính ngày. Chạy không cần mạng, không cần tài khoản. Kết quả để tham khảo.</Text>
        <BrandLine />
      </Card>
    </ScrollView>
  );
}

function ProSheet({ visible, onClose }) {
  const st = useStore();
  const s0 = st.data.settings;
  const items = [['🚫', 'Không quảng cáo', 'Màn hình gọn, tính nhanh hơn'], ['🕘', 'Lưu lịch sử không giới hạn', `Bản miễn phí giữ ${FREE_HISTORY} kết quả`], ['📋', 'Bảng chi tiết đầy đủ', 'Lịch trả nợ từng tháng, tiết kiệm từng kỳ'], ['❤️', 'Ủng hộ nhóm làm app Việt', 'Cập nhật khi luật thuế, giá điện đổi']];
  return (
    <Sheet visible={visible} onClose={onClose} title={`${BRAND.app} Pro`}>
      <Text style={{ fontSize: 30, fontWeight: '800', color: C.primary, textAlign: 'center', marginTop: 4 }}>{BRAND.proPrice}</Text>
      <Text style={{ textAlign: 'center', color: C.sub }}>Mua một lần · dùng mãi · không gia hạn</Text>
      {items.map(([i, t, d]) => (
        <View key={t} style={{ flexDirection: 'row', alignItems: 'center', marginTop: 14 }}>
          <Text style={{ fontSize: 24, width: 40 }}>{i}</Text>
          <View style={{ flex: 1 }}><Text style={{ fontWeight: '700', color: C.text }}>{t}</Text><Text style={{ color: C.sub, fontSize: 13 }}>{d}</Text></View>
        </View>
      ))}
      {s0.pro ? <Text style={{ textAlign: 'center', marginTop: 18, fontWeight: '700', color: C.thu }}>Bạn đã có Pro. Cảm ơn bạn!</Text> : (
        <View style={{ marginTop: 18, gap: 10 }}>
          <Btn title={`Mua Pro ${BRAND.proPrice}`} onPress={() => tell('Sắp mở bán', `Mua Pro qua ${Platform.OS === 'ios' ? 'App Store' : 'Google Play'} sẽ mở ở bản cập nhật tới.${s0.trialUsed ? '' : ` Trong lúc chờ, bạn dùng thử Pro ${TRIAL_DAYS} ngày miễn phí nhé.`}`)} />
          {!s0.trialUsed ? <Btn kind="soft" title={`Dùng thử ${TRIAL_DAYS} ngày miễn phí`} onPress={() => { st.startTrial(); onClose(); tell('Đã bật Pro dùng thử', `Bạn dùng mọi tính năng Pro trong ${TRIAL_DAYS} ngày.`); }} /> : null}
        </View>
      )}
      <BrandLine />
    </Sheet>
  );
}
