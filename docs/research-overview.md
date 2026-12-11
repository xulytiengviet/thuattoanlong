# Tổng quan nghiên cứu: Thuật toán Long và hai thập kỷ xử lý dấu tiếng Việt (2005–2025)

Long Ngo · LONG SDK v1.2.0 · 11/12/2026 · Tổng thuật chọn lọc, chưa phản biện.

## Luận điểm
Thuật toán Long hợp nhất ba hợp đồng FOLD, RESTORE và REV vào một hệ thống có đặc tả và kiểm thử dùng chung. Đây là đóng góp tích hợp, không phải tuyên bố phát minh Unicode, bảng ánh xạ, giải mã ràng buộc, side information hoặc predictive coding.

## Lịch sử
| Giai đoạn | Hướng | Công trình | Bằng chứng | Nguồn |
|---|---|---|---|---|
| 2005–2009 | Từ điển, luật và học chuỗi | VietEditor (2005), VietPad (tiền đề 2002), viAccent và phân loại chuỗi có ràng buộc (2008), quy hoạch động (2009). | 60–85% của VietPad được thuật lại năm 2013; viAccent 94,3% trên báo chí theo tổng quan 2017. | [1, 2, 4] |
| 2010–2015 | Đặc trưng, CRF/SVM và SMT | Nguyen & Ock (2010), Luu & Yamamoto (2012), Pham–Tran–Nguyen (2013): chuyển từ đặc trưng ký tự/âm tiết sang mô hình dịch theo cụm. | 94,7% được báo cáo riêng cho AdaBoost/C4.5 và SVM; SMT 2013 đã dùng bảng bỏ dấu và n-gram. | [1, 3, 4] |
| 2016–2019 | Neural và corpus song song | Pham–Pham–Le-Hong (2017), Náplava (2018), Nga và cộng sự (2019): NMT, mạng hồi quy và đánh giá dữ liệu. | 2017: khoảng 180.000 cặp câu; SMT 97,32%, NMT 96,15% trên cùng nghiên cứu; NMT suy luận nhanh khoảng 2 lần. | [4, 5, 6] |
| 2020–2025 | Transformer và tiền huấn luyện | Mô hình GRU/LSTM/Transformer cho dữ liệu mạng xã hội; ViT5 (2022) là nền tảng text-to-text, nghiên cứu IEEE Access 2023 ứng dụng Transformer vào phục hồi dấu. | Tiến bộ về ngữ cảnh; điểm số phụ thuộc corpus và metric. Không coi ViT5 gốc là benchmark phục hồi dấu. | [7, 8, 9] |
| 2026 | LONG SDK — tổng hợp kỹ thuật | FOLD + RESTORE + REV, một hợp đồng Unicode và kiểm tra chéo; thư viện đa nền tảng. | 280 vector FOLD, 280 vector REV; CI gói JS/Python v1.2 thành công. Không so sánh trực tiếp với accuracy NLP. | [10, 11, 12] |

Không so sánh accuracy giữa corpus khác nhau. 180.000 cặp câu đã được báo cáo năm 2017; chưa xác minh bộ độc lập năm 2024. Các số 71,25%, 4,47%, 4,24, 23,38% chưa xác minh được nguồn/mẫu số. Không đưa số liệu Nôm 2026 vào lịch sử 2005–2025.

## Công thức
### 01 · Phép chiếu xác định

F(s) = ⊕ c ∈ NFC(s)  M(c)

M(c) trả về chữ cơ sở nếu c nằm trong bảng, ngược lại giữ c. 134 ánh xạ không đồng nhất = 2 × (17 + 11 + 5 + 17 + 11 + 5 + 1). Duyệt ánh xạ O(n), chi phí NFC riêng; NFC có thể đổi biểu diễn ngoài bảng.

### 02 · Lớp tương đương

A(x) = { y ∈ NFC(Σ*) : F(y) = x }

ma, má, mà, mả, mã, mạ cùng thuộc A(ma). Nếu |A(x)| > 1 thì không tồn tại phép nghịch đảo duy nhất. Với X = F(Y), H(Y|X) > 0 khi phân bố có va chạm với xác suất dương.

### 03 · Suy luận có ràng buộc

ŷ = arg max y ∈ A(x)  P θ (y | x)

Bài toán lý tưởng cho x thuộc ảnh của F; triển khai dùng Bigram/Viterbi, ứng viên từ điển và kiểm tra kết quả, không tối ưu toàn bộ A(x). Với đầu vào hỗn hợp, kiểm tra F(ŷ)=F(input). Ràng buộc có tiền lệ trong nghiên cứu 2008.

### 04 · Khả nghịch có điều kiện

E(s) = (F(s), R(s));   D(E(s)) = NFC(s)

R(s) là danh sách (i,cᵢ) của các vị trí đã đổi trong NFC(s), tính theo Unicode scalar. Tại mỗi i, thay chữ cơ sở bằng ký tự gốc cᵢ; vị trí khác giữ nguyên. Do đó ghép lại đúng NFC(s). SHA-256 kiểm tra lỗi gói, không xác thực người gửi.

### 05 · Giới hạn thông tin

H(Y | X) = H(Y) − H(X)

Do X=F(Y) là hàm xác định (giả sử entropy hữu hạn), phần thông tin mất chính là entropy có điều kiện. Với k lựa chọn đồng khả năng cần log₂ k bit trung bình theo giới hạn entropy; mã cố định cần ⌈log₂ k⌉ bit. Với sáu biến thể ma: 3 bit cố định hoặc 2 trit.

### 06 · Hướng residual (chưa triển khai)

R θ (s) = Δ(NFC(s), G θ (F(s)))

Chỉ lưu sai khác so với predictor xác định Gθ; giải mã bằng cùng model/version và bản vá. Đây là hướng mã hóa dự đoán, cần kiểm thử độ nén; không phải chức năng v1.2.

## Khác biệt
| Bài toán | Tiền lệ | LONG SDK | Giới hạn |
|---|---|---|---|
| Bỏ dấu / tìm kiếm | NFC/NFD, bảng ánh xạ đã phổ biến; SMT 2013 cũng dùng bảng. | Đặc tả NFC + 134 ánh xạ không đồng nhất, phân biệt hoa/thường; bảng JSON, kiểm thử liên nền tảng. | Chuẩn hóa triển khai, không phải phát minh Unicode/LUT. |
| Khôi phục dấu | Từ điển, CRF, SVM, SMT, NMT, Transformer đã giải bài toán chọn ứng viên. | RESTORE kế thừa Underthesea Bigram/Viterbi, kiểm tra FOLD(y)=FOLD(x), bảo vệ span, từ ngoài từ điển và cảnh báo mơ hồ. | Ràng buộc đã có từ 2008; bổ sung verifier ở cấp API, không tuyên bố SOTA. |
| Khôi phục chính xác | Mô hình đoán dấu tối ưu xác suất; không thể đảo duy nhất ánh xạ nhiều-một. | REV lưu vị trí scalar và ký tự gốc bị đổi, giải mã kèm kiểm tra SHA-256. | Đảm bảo NFC round-trip với gói hợp lệ; không phải phục hồi từ chuỗi trần. |
| Tích hợp | Các công trình và công cụ có pipeline, corpus, mã nguồn riêng. | Một SDK cho ba hợp đồng, browser/Node/Python, CLI, GOLD và native fold. | Khả năng tái sử dụng và kiểm thử được; chưa có benchmark đối chứng thống nhất toàn ngành. |
| Tối ưu thông tin | Predictive coding, mã entropy, side information là kỹ thuật đã biết. | Định hướng residual có chọn lọc và chỉ số biến thể tối đa 3 trit. | Chưa triển khai nén residual/trit, chưa chứng minh giảm byte hoặc tính mới. |

## Bằng chứng
134 ánh xạ, 280 vector FOLD và 280 vector REV. CI conformance và SDK packaging của d5eccad thành công; không phải benchmark phục hồi dấu tự nhiên. Underthesea model 956688 byte gzip, 13563 unigram, 224993 bigram; không phải mô hình tự huấn luyện mới. Cần benchmark chung CER, SER, exact match, invariant, p50/p95, RSS, tổng kích thước, kiểm thử ngoại miền, codec đối chứng; chưa có chứng minh nén tốt hơn hay độ chính xác SOTA.

## Tài liệu tham khảo
1. [Pham, L.-N., Tran, V.-H. & Nguyen, V.-V. (2013). Vietnamese Text Accent Restoration with Statistical Machine Translation. PACLIC 27, 423–429.](https://aclanthology.org/Y13-1044/)
2. [Truyen, T., Phung, D. & Venkatesh, S. (2008). Constrained Sequence Classification for Lexical Disambiguation. PRICAI, 430–441.](https://research.monash.edu/en/publications/constrained-sequence-classification-for-lexical-disambiguation/)
3. [Luu, T. A. & Yamamoto, K. (2012). A Pointwise Approach for Vietnamese Diacritics Restoration. IALP.](https://doi.org/10.1109/IALP.2012.18)
4. [Pham, T.-H., Pham, X.-K. & Le-Hong, P. (2017). On the Use of Machine Translation-Based Approaches for Vietnamese Diacritic Restoration. IALP.](https://arxiv.org/abs/1709.07104)
5. [Náplava et al. (2018). Diacritics Restoration Using Neural Networks. LREC.](https://aclanthology.org/L18-1247/)
6. [Nga, C. H., Thinh, N. K., Chang, P.-C. & Wang, J.-C. (2019). Deep Learning Based Vietnamese Diacritics Restoration. IEEE ISM.](https://doi.org/10.1109/ISM46123.2019.00074)
7. [Diacritics generation and application in hate speech detection on Vietnamese social networks (2021/2022). Knowledge-Based Systems.](https://www.sciencedirect.com/science/article/pii/S0950705121007668)
8. [Phan et al. (2022). ViT5: Pretrained Text-to-Text Transformer for Vietnamese Language Generation. NAACL-SRW.](https://aclanthology.org/2022.naacl-srw.18/)
9. [A Transformer-Based Educational Virtual Assistant Using Diacriticized Latin Script (2023). IEEE Access.](https://ieeexplore.ieee.org/document/10225737/)
10. [Unicode Consortium. UAX #15: Unicode Normalization Forms.](https://www.unicode.org/reports/tr15/)
11. [UndertheseaNLP. Mô hình thống kê và nguồn gốc triển khai LONG-RESTORE.](../sdk/restore/SOURCES.md)
12. [LONG SDK. Bộ kiểm thử CI và đóng gói v1.2 (11/12/2026).](https://github.com/xulytiengviet/thuattoanlong/actions/runs/48750077583)
