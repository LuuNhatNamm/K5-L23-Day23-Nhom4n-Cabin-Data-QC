# Nhờ trợ lý AI viết một quy tắc kiểm — phần của Đức (TODO-5 và TODO-7)

Hai quy tắc: **Quy tắc 1** `dao_trai_phai` (Bài 3, trái/phải theo ảnh) và **Quy tắc 2** `pose_dao_lr` (Bài 4, L/R theo ảnh).

## Quy tắc 1 · `dao_trai_phai` (TODO-5)

### Prompt (4 phần)

1. **Dữ liệu vào**: `dms/face_points.csv`, cột `clip`, `frame`, `point_id`, `x`, `y`, `occluded`, `outside`. Mỗi (clip, frame) có tối đa 50 dòng, point_id 0–49. Toạ độ tính bằng pixel, x tăng từ trái sang phải của ảnh.
2. **Quy tắc** (chép từ guideline Bài 3, trái/phải tính **theo ảnh**): `mattrai` là point_id 14–21 và phải nằm bên trái ảnh, `matphai` là 22–29. `longmaytrai` là 0–4 và `longmayphai` là 5–9. Cờ khi trung bình x của skeleton "trái" không nhỏ hơn trung bình x của skeleton "phải", tính trên các điểm có toạ độ. Mắt và lông mày xét riêng.
3. **Kết quả ra**: gọi `flag("dms", clip, "start-end", "dao_trai_phai", "cao", "Bài 3", chi_tiet)`. Các frame liền nhau được gộp thành đoạn bằng `gop_frame()`.
4. **Ràng buộc**: chỉ thư viện chuẩn (`statistics`, `collections`), không đọc ảnh hoặc video, thêm vào hàm `todo5_bai3_cau_truc` cùng các quy tắc `trung_point_id`, `thieu_skeleton`, `occ_va_out`.

Không dán ảnh mặt hay video vào trợ lý AI. Chỉ dùng tên cột và toạ độ tự tạo.

### Thử trước khi tin

Dữ liệu thử là các clip tự tạo (mỗi clip 120 frame, 50 điểm, toạ độ giả lập), chạy bằng `todo5_bai3_cau_truc` thật.

| Bộ | Ca | Mô tả | Kết quả |
|---|---|---|---|
| SAI | S1 | mắt trái/phải đảo frame 30–60 | cờ `30-60` |
| SAI | S2 | lông mày đảo frame 10–20 | cờ `10-20` |
| SAI | S3 | mắt đảo đúng 1 frame (frame 5) | cờ `5-5` |
| SAI | S4 | mắt đảo frame 100–110 | cờ `100-110` |
| SAI | S5 | lông mày đảo frame 0–4 | cờ `0-4` |
| ĐÚNG | D1 | mọi điểm đúng bên | 0 cờ |
| ĐÚNG | D2 | điểm 14, 15 `occluded=1` nhưng vẫn đúng bên | 0 cờ |
| ĐÚNG | D3 | thiếu điểm 16, 17 của `mattrai` (còn 6/8 điểm) | 0 cờ |
| ĐÚNG | D4 | thiếu điểm 0, 1 của `longmaytrai` (còn 3/5 điểm) | 0 cờ |
| ĐÚNG | D5 | vừa có điểm occluded vừa thiếu điểm 30, 31 của `moingoai` | 0 cờ |

Kết quả: **bộ SAI ra 5/5 cờ, bộ ĐÚNG ra 0 cờ.** Trên lô luyện thật CAB-L01, loại lỗi này trúng 1/1 và không có cờ nhầm thuộc hàm này; trên lô chấm CAB-B01 cờ ra ở `cab_1002` frame 30–60 và mình đã xác nhận bằng ảnh (I-D01).

**Chỗ phải sửa code AI viết:** không phải sửa logic sau khi chạy hai bộ thử. Điểm cần lưu ý khi dùng là chỉ xét các điểm có toạ độ (`x` khác rỗng) nên một skeleton thiếu vài điểm vẫn được so trung bình, còn skeleton thiếu hẳn đã có quy tắc `thieu_skeleton` riêng.

## Quy tắc 2 · `pose_dao_lr` (TODO-7)

### Prompt (4 phần)

1. **Dữ liệu vào**: `oms/pose_points.csv` cột `image_id`, `person_ann_id`, `point` (1–17), `x`, `y`, `occluded`, `outside`, `scope`, nối với COCO `instances_default.json` qua `person_ann_id`.
2. **Quy tắc** (chép từ guideline Bài 4): L = bên trái ảnh = số lẻ, R = bên phải ảnh = số chẵn. Vai: x(7) phải nhỏ hơn x(6). Hông: x(13) phải nhỏ hơn x(12). **Không kiểm cổ tay** (10, 11) vì khoanh tay là hợp lệ. Bỏ qua điểm không có toạ độ hoặc `outside=1`.
3. **Kết quả ra**: `flag("oms", image_id, "ann=<id>", "pose_dao_lr", "cao", "Bài 4", chi_tiet)`.
4. **Ràng buộc**: chỉ thư viện chuẩn, không đọc ảnh, thêm vào hàm `todo7_bai4_pose` cùng các quy tắc `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`.

### Thử trước khi tin

| Bộ | Ca | Mô tả | Kết quả |
|---|---|---|---|
| SAI | P1 | vai đảo (x7 > x6) | `pose_dao_lr` |
| SAI | P2 | hông đảo (x13 > x12) | `pose_dao_lr` |
| SAI | P3 | person không có skeleton | `thieu_pose` |
| SAI | P4 | điểm 14 vừa occluded vừa outside | `pose_occ_out` |
| SAI | P5 | chỉ 5 điểm Visible (1–5), scope trống | `pose_thieu_scope` |
| ĐÚNG | Q1 | skeleton đầy đủ, đúng bên | 0 cờ |
| ĐÚNG | Q2 | khoanh tay (cổ tay 10, 11 bắt chéo) | 0 cờ |
| ĐÚNG | Q3 | 5 điểm Visible, scope `UNCERTAIN_SCOPE` | 0 cờ |
| ĐÚNG | Q4 | skeleton đầy đủ, scope `FULL` | 0 cờ |
| ĐÚNG | Q5 | ít điểm Visible nhưng không còn mốc đầu 1–5 | 0 cờ |

Kết quả: **bộ SAI ra 5/5 cờ (đúng loại lỗi từng ca), bộ ĐÚNG ra 0 cờ.** Ca Q2 là ca dễ nhầm nhất vì cổ tay L nằm bên phải cổ tay R; vì quy tắc không kiểm cổ tay nên không ra cờ. Trên CAB-L01, `pose_dao_lr` và `pose_thieu_scope` trúng 1/1; trên CAB-B01, `pose_dao_lr` ra ở ảnh 23 (`ann=160`) và mình xác nhận bằng ảnh (I-D05).

**Chỗ phải sửa code AI viết:** không phải sửa logic sau khi chạy hai bộ thử.

Script thử: `src/kiem_thu_todo5_7.py` (chạy `python src/kiem_thu_todo5_7.py`).
