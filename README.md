# Thuật toán Long — LONG-VN-FOLD v1.0.0

Thư viện mở chuyển chữ Việt có dấu thành không dấu. Một đặc tả, một bảng ánh xạ, nhiều SDK. Dự án: Long Ngo.

**NFC → ánh xạ 134 ký tự → kết quả**. Không AI, không API, không từ điển, không thay đổi chữ hoa/thường. Đây là chuẩn kỹ thuật của dự án, không phải tiêu chuẩn quốc tế hay tuyên bố phát minh Unicode.

## Demo
Mở [trang demo](https://xulytiengviet.github.io/thuattoanlong/) khi GitHub Pages được bật (main / root), hoặc chạy `python -m http.server 8000` tại thư mục gốc rồi mở http://localhost:8000.

## SDK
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
## Kiểm thử
`node --test tests/js.test.js`
`python tests/test_python.py`
`cargo test --manifest-path sdk/rust/Cargo.toml`
`python tools/check_mapping.py`
Bộ GOLD gồm 280 vector. Xem [đặc tả](SPEC.md), [hướng dẫn SDK](sdk/README.md), [ứng dụng](examples/README.md).
## License
MIT (mã nguồn triển khai). Unicode là chuẩn của Unicode Consortium.
