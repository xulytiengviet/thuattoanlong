# Thuật toán Long — Developer SDK v1.2.0

Thư viện mở chuyển chữ Việt có dấu thành không dấu. Một đặc tả, một bảng ánh xạ, nhiều SDK. Dự án: Long Ngo.

**NFC → ánh xạ 134 ký tự → kết quả**. Không AI, không API, không từ điển, không thay đổi chữ hoa/thường. Đây là chuẩn kỹ thuật của dự án, không phải tiêu chuẩn quốc tế hay tuyên bố phát minh Unicode.

## Tổng quan nghiên cứu
[Bài tổng thuật 2005–2025 và đóng góp LONG SDK 2026](docs/research-overview.md) · [Trang nghiên cứu](https://xulytiengviet.github.io/thuattoanlong/#tong-quan). Phân biệt tiền lệ học thuật, đóng góp tích hợp, chứng minh khả nghịch NFC và hướng nghiên cứu chưa triển khai.

## Demo v1.1 — hai chiều
- Có dấu → không dấu: LONG-VN-FOLD 1.0, giữ nguyên hợp đồng.
- Không dấu → có dấu: LONG-RESTORE, Underthesea Bigram/Viterbi chạy cục bộ, chỉ suy luận, không bảo đảm đúng nguyên bản.
- LONG-REV-1: mã hóa/giải mã JSON có sidecar và SHA-256; phục hồi NFC chính xác, không khôi phục từng byte trước NFC.
- JS: `sdk/js/reversible.js`; Python: `longfold.reversible`; bộ phục hồi trình duyệt: `sdk/restore/adapter.js`.

## Demo
Mở [trang demo](https://xulytiengviet.github.io/thuattoanlong/) khi GitHub Pages được bật (main / root), hoặc chạy `python -m http.server 8000` tại thư mục gốc rồi mở http://localhost:8000.

## SDK v1.2
[Hướng dẫn Dev / Developer API](docs/sdk.md) · [npm](sdk/js/README.md) · [Python](sdk/python/README.md).

Node 22+ và Python 3.9+ hỗ trợ fold, restore, pack/unpack, CLI và mô hình cục bộ đóng gói. Các port còn lại hỗ trợ fold. Thuật toán LONG-VN-FOLD 1.0.0 và LONG-REV-1 không đổi.

| Ngôn ngữ | Đường dẫn | Cách dùng |
|---|---|---|
| JavaScript / TypeScript | sdk/js | import { fold } from './sdk/js/index.js' |
| Python | sdk/python | pip install ./sdk/python; from longfold import fold |
| Rust | sdk/rust | cargo test --manifest-path sdk/rust/Cargo.toml |
| C / C++ / FFI | sdk/c | Rust cdylib + longfold.h |
| C# | sdk/csharp | LongFold.Fold(text) |
| Java | sdk/java | LongFold.fold(text) |
| Kotlin | sdk/kotlin | fold(text) |
| Go | sdk/go | go test -mod=mod ./... (trong sdk/go) |
| PHP | sdk/php | long_fold($text), ext-intl |
| Ruby | sdk/ruby | LongFold.fold(text) |
| R | sdk/r | long_fold(text), stringi |
| Swift | sdk/swift | longFold(text) |

Chưa xuất bản lên registry. Các SDK có mã nguồn; cần xác nhận CI trên từng runtime trước khi dùng production.
## Ứng dụng
Chạy CLI: `node examples/cli.mjs "Đất nước Việt Nam"`. Tìm kiếm không dấu: `node examples/search.mjs "dai hoc"`.
Tìm kiếm không dấu, lập chỉ mục, đối sánh tên, bộ gõ, ETL, NLP và khóa tìm kiếm phụ cho CVNSS4.0. Luôn lưu bản gốc. Không dùng kết quả làm khóa định danh duy nhất hoặc dữ liệu đầu vào thay thế CVNSS4.0.
## Tối ưu mô hình với Kaggle
[Pipeline huấn luyện và benchmark](training/README.md) cho Vietnamese Diacritics Dataset (ngwkhai). Tải bằng KaggleHub, xác nhận giấy phép, kiểm kê schema, LONG-FOLD, chia nhóm tránh trùng, huấn luyện bigram, đối chứng baseline. Chưa tải/huấn luyện dataset thật; mô hình mặc định giữ nguyên.

## LONG-NEURAL (thực nghiệm)
[Transformer hybrid kế thừa ý tưởng Nguyen Thai Duong (MIT)](training/TRANSFORMER.md): phân loại dấu theo ký tự, giới hạn ứng viên, Bigram fallback. Không tải trọng số gốc; chưa huấn luyện corpus thật.

## Kiểm thử
`node --test tests/js.test.js`
`python tests/test_python.py`
`cargo test --manifest-path sdk/rust/Cargo.toml`
`python tools/check_mapping.py`
Bộ GOLD gồm 280 vector. Xem [đặc tả](SPEC.md), [hướng dẫn SDK](sdk/README.md), [ứng dụng](examples/README.md).
## License
MIT (LONG-VN-FOLD). Các mô-đun kế thừa LONG-REV và Underthesea theo Apache-2.0; xem `sdk/restore/LICENSE`, `sdk/restore/SOURCES.md` và các notice. Unicode là chuẩn của Unicode Consortium.
