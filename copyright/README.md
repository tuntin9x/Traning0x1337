# VIONEX Digital Copyright & Content Authenticity

- Chủ sở hữu: Công ty Cổ phần Công nghệ VIONEX.
- Tác giả: Trần Quang Linh (tuntin9x).
- Mã ấn bản: VNX-BOOK-2026-0001 và VNX-BOOK-2026-0002.
- Khóa: Ed25519; dấu vân tay SHA-256 của SPKI DER: `8f1f7b689be6994272484ef3756e60c0631df0d6b2ae2b3bf164104118ff153c`.
- `registry.json` là danh mục có hash SHA-256 của từng **tệp HTML gốc**. `registry.sig` là chữ ký Ed25519 64 byte của chính các byte JSON, không phải chữ ký của một JSON được định dạng lại.

## Ký trên máy có khóa riêng

Dùng Python 3.9+ và OpenSSL 3+. Khóa riêng chỉ lưu ngoài repository; không gửi qua chat, không đưa vào Secrets hoặc Git.

```sh
git clone https://github.com/tuntin9x/Traning0x1337.git
cd Traning0x1337
python3 copyright/manage.py check --allow-unsigned
python3 copyright/manage.py sign --key "$HOME/Desktop/VIONEX-Digital-Copyright/vionex-private.pem"
python3 copyright/manage.py check
git add copyright/registry.sig
git commit -m "Sign VIONEX ebook registry with Ed25519"
git push origin main
```

Nhập mật khẩu khóa trực tiếp khi OpenSSL hỏi. Không ghi mật khẩu vào câu lệnh hoặc lịch sử shell. Trước khi phát hành, kiểm tra fingerprint của khóa công khai từ một kênh VIONEX độc lập.

## Phát hành phiên bản tiếp theo

Lưu bản HTML cũ cùng registry và chữ ký tương ứng vào thư mục lưu trữ riêng. Sửa thông tin phiên bản trong registry, bỏ chữ ký active cũ, chạy `python3 copyright/manage.py refresh` và ký lại. Chỉ công bố bộ tệp mới cùng chữ ký đã kiểm tra. Không chỉnh JSON bằng trình định dạng sau khi ký.

## Dấu thời gian tùy chọn

Sau khi ký, dùng OpenTimestamps client (`ots`) trên thiết bị tin cậy:

```sh
ots stamp copyright/registry.json
ots stamp copyright/registry.sig
# Sau khi có xác nhận blockchain:
ots upgrade copyright/registry.json.ots
ots upgrade copyright/registry.sig.ots
ots verify copyright/registry.json.ots
ots verify copyright/registry.sig.ots
```

Công bố các tệp .ots sau khi kiểm tra. Trạng thái chờ xác nhận không phải bằng chứng thời gian hoàn chỉnh. Đây là chứng cứ kỹ thuật, không phải chứng nhận đăng ký quyền tác giả.

## Giấy phép

[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) áp dụng cho phần nội dung biên soạn nguyên gốc VIONEX có quyền cấp phép trong hai ấn bản. Không thay đổi quyền đối với mã nguồn có giấy phép riêng, tài liệu bên thứ ba, và nhãn hiệu. Giấy phép CC không thể bị thu hồi đối với người tuân thủ điều kiện. Hãy xem [LICENSE](../LICENSE).

## Kiểm tra trên trình duyệt

[Trang kiểm chứng](https://tuntin9x.github.io/Traning0x1337/copyright.html) tính SHA-256 cục bộ; cần HTTPS và trình duyệt hỗ trợ Web Crypto Ed25519. Nếu thiếu chữ ký, trang chỉ báo hash khớp với danh mục chưa xác thực. Không có tải tệp người dùng lên máy chủ.
