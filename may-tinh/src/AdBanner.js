// Ô quảng cáo bản miễn phí (Pro không hiện). Hiện là quảng cáo nội bộ giới thiệu app AL Group.
// Khi có mã đơn vị AdMob của sếp: thay thân bằng BannerAd (react-native-google-mobile-ads), giữ chỗ đặt.
import { Linking, Pressable, Text, View } from 'react-native';
import { useStore } from './store';
import { C } from './ui';

const HOUSE = [
  { t: 'Sổ Chi Tiêu', d: 'Ghi thu chi 10 giây, báo cáo tháng', url: 'https://algroupholding.com/sochitieu/' },
  { t: 'Lịch Âm & Nhắc Giỗ', d: 'Xem ngày âm, nhắc giỗ cả họ', url: 'https://algroupholding.com/licham/' },
  { t: 'Gia Phả Việt', d: 'Lập cây gia phả cho cả dòng họ', url: 'https://algroupholding.com/giapha/' },
  { t: 'Máy Tính Đời Sống Pro', d: 'Bỏ quảng cáo, lưu không giới hạn', pro: true },
];

export default function AdBanner({ onPro }) {
  const st = useStore();
  if (!st || st.isPro) return null;
  const ad = HOUSE[new Date().getDate() % HOUSE.length];
  return (
    <Pressable onPress={() => (ad.pro ? onPro?.() : Linking.openURL(ad.url))} style={{ marginHorizontal: 16, marginTop: 12, borderRadius: 12, borderWidth: 1, borderColor: C.line, backgroundColor: '#fffdf5', padding: 10, flexDirection: 'row', alignItems: 'center', gap: 10 }}>
      <Text style={{ fontSize: 10, color: '#b08800', borderWidth: 1, borderColor: '#e9d38a', borderRadius: 4, paddingHorizontal: 4 }}>QC</Text>
      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: '700', color: C.text }}>{ad.t}</Text>
        <Text style={{ fontSize: 12.5, color: C.sub }}>{ad.d}</Text>
      </View>
      <Text style={{ color: C.primary, fontWeight: '700' }}>Xem ›</Text>
    </Pressable>
  );
}
