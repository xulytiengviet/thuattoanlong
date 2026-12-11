# Hai chiều trong Thuật toán Long v1.1
- FOLD: NFC + 134 mapping, O(n) mapping, mất thông tin dấu.
- RESTORE: từ điển ứng viên, Bigram/Viterbi, kiểm tra FOLD(y)=FOLD(x), bảo vệ nội dung đã có dấu. Mức tin cậy là heuristic; chưa huấn luyện mô hình mới. Không phải phép nghịch đảo.
- REV: encode(s)=(FOLD(s), patches), decode(encode(s))=NFC(s). Offset Unicode scalar, patch chỉ chứa ký tự đã đổi. SHA-256 kiểm tra toàn vẹn, không xác thực; không phải nén hay mã hóa bảo mật. Gói JSON có thể lớn hơn gốc.
- Hướng nghiên cứu: Vcorplus, KiFa, masked neural decoding, delta-varint, Base27 và residual với predictor được đóng băng. Chưa triển khai các hướng này.
- Demo và SDK kế thừa chukhongdau tại 77e2ee5ea854ddf8f4e709155d73ea5aa10907c7. Không thay đổi chuẩn LONG-VN-FOLD 1.0.
