# Máy Tính Đời Sống (APP-014) – app điện thoại Android + iOS
App thật Expo SDK 58 / React Native 0.88, không web bọc. Gói com.algroup.maytinh, bản 1.0.0 (versionCode 1).
Offline hoàn toàn: dữ liệu AsyncStorage (src/store.js), không tài khoản, không máy chủ, không quyền đặc biệt.

12 máy tính (src/tools.js, công thức src/calc.js):
lương Gross⇄Net (thuế TNCN 5 bậc 2026, giảm trừ 15,5tr/6,2tr, trần BHXH/BHTN), tiền điện 5 bậc (từ 1/11/2026), vay trả góp (dư nợ giảm dần / trả đều + bảng), gửi tiết kiệm (tái tục), chia tiền (chia đều / ai trả bao nhiêu → ai chuyển ai), vàng (lượng/chỉ/phân/gram/oz + giá), đất đai (m², sào Bắc/Trung, công, mẫu, ha), gạch lát & sơn tường, phần trăm/giảm giá, giá lăn bánh ô tô, BMI (ngưỡng châu Á), tính ngày.
Khác: tìm kiếm không dấu, yêu thích ★, nhớ ô nhập, Lưu/Chia sẻ kết quả, Lịch sử (miễn phí 5, Pro không giới hạn), bảng chi tiết (miễn phí 6 dòng).

THÔNG SỐ LUẬT nằm ở P trong src/calc.js – khi luật thuế/BHXH/giá điện đổi: sửa P, tăng version + versionCode.
Pro 79k: hiện dùng thử 7 ngày, nút mua báo "sắp mở" (cần Google Play Billing, bản 1.1). Quảng cáo: src/AdBanner.js quảng cáo nội bộ (thay AdMob bản 1.1).
Bản quyền/hỗ trợ: src/brand.js. Chính sách: tools/chinh-sach.html → https://algroupholding.com/maytinh/chinh-sach

Web xem thử: bash tools/web-preview.sh → dist/ (https://claude.ai/artifact/3GxGwoHRjvbj71WTw9gBHm)
Build Android: Windows máy AnhLee `powershell -ExecutionPolicy Bypass -File tools\build-android.ps1` (ưu tiên); VPS `bash tools/build-android.sh`.
Biểu tượng/ảnh bìa: python3 tools/make-icons.py. Ảnh cửa hàng: apps/may-tinh-anh/
