#!/usr/bin/env bash
# Build bản web xem thử (đường dẫn tương đối, chạy được trong khung xem thử Claude hoặc thư mục con bất kỳ)
set -e; cd "$(dirname "$0")/.."
npx expo export --platform web --clear --output-dir dist >/dev/null
sed -i 's#src="/_expo#src="./_expo#; s#href="/favicon.ico"#href="./favicon.ico"#; s#<title>[^<]*</title>#<title>Máy Tính Đời Sống – bản xem thử</title><meta name="claude:search" content="Bản xem thử app điện thoại Máy Tính Đời Sống: 12 máy tính hằng ngày cho người Việt gồm lương Gross Net, thuế TNCN 2026, tiền điện bậc thang, vay trả góp, gửi tiết kiệm, chia tiền nhóm, quy đổi vàng chỉ lượng, sào công mẫu đất, gạch sơn, phần trăm giảm giá, giá lăn bánh ô tô, BMI, tính ngày. Giao diện xanh ngọc kiểu app điện thoại.">#' dist/index.html
echo "dist sẵn sàng"
# khung xem thử Claude không nhận tên bắt đầu bằng "_": chuyển _expo → js
mkdir -p dist/js && mv dist/_expo/static/js/web/*.js dist/js/ && rm -rf dist/_expo dist/metadata.json
sed -i 's#src="./_expo/static/js/web/#src="./js/#' dist/index.html
