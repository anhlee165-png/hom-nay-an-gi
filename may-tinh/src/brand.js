// Dòng bản quyền + hỗ trợ dùng chung (luật AL Group 16/12/2026). Sửa ở đây, không gõ rải rác.
import { Text, Linking } from 'react-native';

export const BRAND = {
  app: 'Máy Tính Đời Sống',
  code: 'APP-014',
  version: '1.0.0',
  copyright: '© 2026 AL Group · algroupholding.com',
  supportEmail: 'hotro.algroupholding@gmail.com',
  support: 'Liên hệ hỗ trợ: hotro.algroupholding@gmail.com',
  web: 'https://algroupholding.com',
  policy: 'https://algroupholding.com/maytinh/chinh-sach',
  proPrice: '79.000đ',
};

export function BrandLine({ color = '#7a8599', style }) {
  return (
    <Text style={[{ color, fontSize: 12, textAlign: 'center', marginTop: 18, marginBottom: 8, lineHeight: 18 }, style]}>
      <Text onPress={() => Linking.openURL(BRAND.web)}>{BRAND.copyright}</Text>{'\n'}
      <Text onPress={() => Linking.openURL('mailto:' + BRAND.supportEmail)}>{BRAND.support}</Text>
    </Text>
  );
}
