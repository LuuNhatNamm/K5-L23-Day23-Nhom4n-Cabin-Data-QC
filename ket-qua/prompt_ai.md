# Prompt AI — kiểm tra EAR lệch nhãn (TODO-4)

## Prompt đã dùng

```text
Hãy đề xuất phần kiểm tra TODO-4 trong src/kiem_cabin.py cho dữ liệu DMS giả lập của lab.
Không đọc hoặc yêu cầu ảnh/video; chỉ dùng schema và giá trị EAR giả lập dưới đây.

1. Dữ liệu vào
- L["frames"]: rows theo clip, mỗi row có clip, frame, eye.
- L["diem"]: các landmark theo (clip, frame); dùng diem_dung_duoc(L, clip, frame).
- Đã có ear_mat(diem, "mattrai"/"matphai"), runs(), gop_frame() và flag().
- ear_mat trả None nếu thiếu điểm cần thiết.

2. Quy tắc
- Tính riêng mỗi mắt và từng clip.
- Mức mắt mở là median EAR tại các frame eye=open, bỏ qua EAR=None.
- Ngưỡng của mỗi mắt = 45% mức mắt mở của chính clip đó.
- Chỉ xét frame eye=open có EAR dưới ngưỡng; cờ mỗi đoạn liên tục từ 5 frame trở lên.
- Kiểm độ dài từng mắt riêng trước khi gộp hai đoạn trùng nhau để không tạo cờ trùng.
- Không dùng ngưỡng EAR cố định cho mọi clip; không suy ra mắt nhắm chỉ từ một frame.

3. Kết quả ra
- Dùng flag() để thêm một dòng cho mỗi đoạn được xác nhận:
  phan=dms, doi_tuong=<clip>, vi_tri=<start-end>,
  quy_tac=ear_vs_nhan, muc=cao, bai="DMS × Bài 3",
  chi_tiet=nêu mắt nào thấp EAR.

4. Ràng buộc
- Chỉ dùng thư viện chuẩn; tái sử dụng helper có sẵn; không đọc file ảnh/video.
- Chỉ sửa TODO-4, giữ nguyên chữ ký hàm và các checker khác.
- Trình bày giả định, cách xử lý EAR thiếu và một đoạn code tích hợp ngắn (tối đa 15 dòng logic).
```

## Bộ ca thử tổng hợp

Các giá trị dưới đây là EAR giả lập; frame đánh số 0–15. Với mỗi clip, EAR nền được đưa vào các frame mắt mở không nằm trong đoạn bất thường. Không dùng dữ liệu khuôn mặt thật.

### 5 ca sai — mỗi ca phải có đúng 1 cờ

| Ca | Mốc mở | Đoạn bất thường | Kỳ vọng |
|---|---:|---|---|
| S1 · mat trai | 0.30 | mattrai = 0.10 ở frame 5–9, eye=open | 1 cờ `5-9` |
| S2 · mat phai | 0.30 | matphai = 0.10 ở frame 6–11, eye=open | 1 cờ `6-11` |
| S3 · hai mắt cùng lúc | 0.32 | cả hai mắt = 0.10 ở frame 5–9, eye=open | 1 cờ `5-9`, không nhân đôi |
| S4 · clip nền EAR thấp | 0.20 | mattrai = 0.08 ở frame 7–12, eye=open | 1 cờ `7-12` |
| S5 · sát đầu clip | 0.30 | mattrai = 0.10 ở frame 0–4, eye=open | 1 cờ `0-4` |

Ngưỡng lần lượt là 0.135, 0.135, 0.144, 0.09 và 0.135; các đoạn bất thường đều thấp hơn ngưỡng đủ 5 frame.

### 5 ca đúng — mỗi ca phải có 0 cờ

| Ca | Dữ liệu | Lý do không cờ |
|---|---|---|
| Đ1 · mắt mở ổn định | Hai mắt luôn 0.30, eye=open | Không có đoạn EAR thấp |
| Đ2 · mức nền thấp | Mốc 0.20, mattrai = 0.10 ở frame 5–9 | 0.10 không thấp hơn ngưỡng 0.09 |
| Đ3 · đoạn ngắn | Mốc 0.30, mattrai = 0.10 ở frame 5–8 | Chỉ 4 frame, dưới mức tối thiểu 5 |
| Đ4 · mắt đã được gán nhắm | Mốc mở 0.30; EAR = 0.10 ở frame 5–10 nhưng eye=closed | Quy tắc chỉ kiểm các frame eye=open |
| Đ5 · hai đoạn ngắn khác mắt | mattrai thấp frame 5–7, matphai thấp frame 8–10; mốc 0.30 | Mỗi mắt chỉ có 3 frame liên tục; không cộng chéo hai mắt |

## Kết quả chạy

Đã chạy 10 ca trên `todo4_dms_ear()` bằng EAR giả lập và landmark giả, không đưa ảnh/video vào AI:

- 5 ca sai → **5 cờ**: `bad_left 5-9`, `bad_right 6-11`, `bad_both 5-9`, `bad_low_baseline 7-12`, `bad_clip_start 0-4`.
- 5 ca đúng → **0 cờ**.

Khi rà soát phần tích hợp, cần giữ hai điểm: lấy median theo từng clip/từng mắt; chỉ gộp các khoảng sau khi từng mắt đã tự đạt ngưỡng 5 frame. Bộ 10 ca đạt yêu cầu, không phát hiện lỗi cần sửa thêm.

Prompt giới hạn đoạn code đề xuất ở 15 dòng logic; phần triển khai trong repo dài hơn để dễ đọc và xử lý EAR thiếu, frame bị khuyết cùng việc gộp khoảng hai mắt mà không tạo cờ giả. Không nén code chỉ để đạt số dòng.
