# Kiểm chéo Day 23 · TODO-5 và TODO-7

- Người thực hiện: Lê Hoàng Đức
- Người kiểm chéo: Trần Hữu Thủy
- Phiên bản kiểm: `origin/duc`, commit `f90a73f`

## Kết quả chạy lại

Tôi chạy riêng hai hàm của Đức và đối chiếu cờ CAB-L01 với đáp án bằng hàm khớp của grader. **Khớp 5/5 lỗi riêng biệt** thuộc hai TODO. Script sinh 7 cờ vì mắt và lông mày được báo riêng trong cùng đoạn đảo trái/phải, còn vai và hông được báo riêng trên cùng annotation.

| Phần | Vị trí khớp đáp án trên CAB-L01 |
| --- | --- |
| TODO-5 · Landmark | `cab_9002` frame 160–190 đảo trái/phải; `cab_9003` frame 40–49 trùng ID và frame 300–310 có điểm vừa Occluded vừa Outside |
| TODO-7 · Pose | Ảnh 10, `ann=54` đảo vai và hông; ảnh 12, `ann=69` có 5 điểm Visible nhưng thiếu `UNCERTAIN_SCOPE` |

## Đối chiếu danh sách issue CAB-B01

Tôi đối chiếu theo phần, đối tượng, vị trí và mã quy tắc. **Cả 8 issue Đức bàn giao đều có cờ tương ứng.** Hai issue `I-D01` và `I-D05` mỗi issue gom hai cờ cùng vị trí và mã quy tắc.

| Issue | Vị trí | Cờ đối chiếu |
| --- | --- | --- |
| I-D01 | `cab_1002`, 30–60 | Đảo trái/phải mắt và lông mày |
| I-D02 | `cab_1005`, 200–209 | Trùng ID điểm |
| I-D03 | `cab_1006`, 20–80 | Thiếu cả nhóm điểm lông mày phải |
| I-D04 | `cab_1006`, 220–230 | Điểm vừa Occluded vừa Outside |
| I-D05 | Ảnh 23, `ann=160` | Đảo trái/phải ở vai và hông |
| I-D06 | Ảnh 26, `ann=180` | Điểm pose vừa Occluded vừa Outside |
| I-D07 | Ảnh 28, `ann=194` | 5 điểm Visible, thiếu `UNCERTAIN_SCOPE` |
| I-D08 | Ảnh 31, `ann=206` | Thiếu pose |

## Kết luận

Xác nhận kết quả chạy lại và sự khớp giữa cờ máy với 8 issue bàn giao. Phạm vi review gồm code, đáp án CAB-L01 và đối chiếu CSV CAB-B01. Việc xác nhận trực quan từng ảnh hoặc frame nằm ngoài lần kiểm này.
