# Báo cáo cá nhân · Day 23

- MSSV: 2A202603334
- Họ và tên: Lê Hoàng Đức
- Tên nhóm: Nhóm 4n

## Phần việc và bằng chứng

Mình phụ trách **TODO-5** (landmark Bài 3) và **TODO-7** (pose Bài 4) trong `src/kiem_cabin.py`, kiểm tay các cờ landmark DMS và cờ pose OMS, và **kiểm chéo phần DMS của Quang** (TODO-3, TODO-4). Người kiểm chéo phần của mình là Thủy. Code nằm trên nhánh `duc` (commit `7ed1f92`), chỉ sửa hai hàm `todo5_bai3_cau_truc` và `todo7_bai4_pose`.

### 1. Code TODO-5 và TODO-7

**TODO-5, đọc `face_points.csv`, mỗi (clip, frame):**
- `trung_point_id`: Point ID xuất hiện nhiều hơn một lần.
- `thieu_skeleton`: không có dòng nào cho mọi điểm của một skeleton.
- `occ_va_out`: điểm có cả `occluded=1` và `outside=1`.
- `dao_trai_phai`: trung bình x của `mattrai` (14–21) không nhỏ hơn `matphai` (22–29), tương tự lông mày 0–4 và 5–9. Trái/phải tính theo ảnh.
- Các frame liền nhau được gộp bằng `gop_frame()` để báo theo đoạn.

**TODO-7, đọc `pose_points.csv` và COCO, mỗi person:**
- `thieu_pose`: không có skeleton nào.
- `pose_occ_out`: điểm vừa occluded vừa outside.
- `pose_thieu_scope`: dưới 6 điểm Visible, còn mốc đầu 1–5, scope khác `UNCERTAIN_SCOPE`.
- `pose_dao_lr`: x(7) không nhỏ hơn x(6), hoặc x(13) không nhỏ hơn x(12). Không kiểm cổ tay vì khoanh tay là hợp lệ.

**Kết quả trên lô luyện CAB-L01** (bản đủ 7 TODO của nhóm): bắt buộc recall 100% (26/26), precision 83,9%. Các loại lỗi của mình đều 1/1: `dao_trai_phai`, `occ_va_out`, `trung_point_id`, `pose_dao_lr`, `pose_thieu_scope`. Không có cờ nhầm nào thuộc hai hàm của mình. Ba quy tắc `thieu_skeleton`, `pose_occ_out`, `thieu_pose` không có đáp án ở lô luyện nên chưa đo được.

### 2. Kiểm tay trên CAB-B01 (8 issue, đều `loi_that`)

Mình mở ảnh bằng `xem.py` và tra CSV. Chi tiết ở `ket-qua/issue_list_duc.csv`.

| Mã | Quy tắc | Vị trí | Bằng chứng |
|---|---|---|---|
| I-D01 | `dao_trai_phai` | cab_1002, frame 30-60 | `ket-qua/issue/xem_cab_1002_f45.png`: chấm xanh (…trai) nằm bên phải ảnh |
| I-D02 | `trung_point_id` | cab_1005, frame 200-209 | `face_points.csv`: điểm 20 xuất hiện 2 lần ở mọi frame |
| I-D03 | `thieu_skeleton` | cab_1006, frame 20-80 | `xem_cab_1006_f50.png`: không có chấm `longmayphai` |
| I-D04 | `occ_va_out` | cab_1006, frame 220-230 | `face_points.csv`: điểm 27 (`matphai`) occluded=1, outside=1 |
| I-D05 | `pose_dao_lr` | ảnh 23, ann=160 | `xem_oms_23.png`; report: x(7)=391 > x(6)=219, x(13)=360 > x(12)=248 |
| I-D06 | `pose_occ_out` | ảnh 26, ann=180 | `pose_points.csv`: điểm 14, x=995,0, y=363,7, occluded=1, outside=1 |
| I-D07 | `pose_thieu_scope` | ảnh 28, ann=194 | `xem_oms_28.png`: chỉ thấy 5 điểm, scope trống |
| I-D08 | `thieu_pose` | ảnh 31, ann=206 | `xem_oms_31.png`: có người nhưng không có skeleton |

Vì ảnh `xem.py` không hiện cột `outside` và không phân biệt được hai điểm trùng số, mình tra thêm `face_points.csv` và `pose_points.csv` cho I-D02, I-D04 và I-D06 thay vì chỉ nhìn ảnh.

### 3. Kiểm chéo phần của Quang (TODO-3, TODO-4)

Mình đọc code `todo3_dms_su_kien_vs_frame` và `todo4_dms_ear`, đối chiếu 5 issue I-001 đến I-005 với report CAB-B01, rồi mở lại ảnh/frame bằng `xem.py`. Kết luận: cả 5 issue khớp với ảnh và đều là `loi_that`.

| Issue | Vị trí | Nội dung đã đối chiếu |
|---|---|---|
| I-001 | cab_1001, 226-348 | dòng 3 của `events.csv` (286-348) lệch 60 frame so với đoạn `mouth=yawn` 226-288 |
| I-002 | cab_1003, 230-277 | `eye=closed` liên tục 48 frame nhưng chưa có sự kiện `eyes_closed` phủ |
| I-003 | cab_1003, 154-171 | EAR mắt trái tụt trong khi nhãn `eye=open` |
| I-004 | cab_1004, 300-304 | nhãn `gaze` để trống |
| I-005 | cab_1005, 141-146 | sự kiện `eyes_closed` dài 6 frame, dưới ngưỡng 16 |


## Điều rút ra

**Cờ cần kiểm tay mà không thể tin ảnh:** cờ `trung_point_id` và `occ_va_out`. Trên ảnh `xem_cab_1005_f205.png` mình không thấy chấm nào trùng số, vì hai điểm trùng nằm chồng lên nhau, còn cột `outside` không được vẽ lên ảnh. Nếu chỉ dựa vào ảnh thì mình sẽ kết luận cờ nhầm. Chỉ khi tra thẳng `face_points.csv` mới thấy điểm 20 lặp ở mọi frame 200–209, và điểm 27 mang cả hai cờ ở frame 220–230. Cách xác nhận của mình là mở ảnh trước, rồi đối chiếu CSV cho mọi cờ về trạng thái điểm.

**Một cờ báo đúng nhưng chỗ sửa có thể khác:** khi kiểm chéo I-001 mình thấy cờ không nằm ở chỗ cần sửa. Sự kiện `yawn` đặt lệch 60 frame nên script báo hai thứ, đoạn sự kiện không khớp nhãn và đoạn nhãn ngáp thật thiếu sự kiện, nhưng thực chất là một lỗi. Quang gộp hai cờ thành một nên người kiểm chỉ cần sửa dòng 3 của `events.csv` về 226-288, không thêm sự kiện mới. Nếu làm theo từng cờ riêng lẻ thì dễ thêm một sự kiện thừa.

**Lỗi có thể bỏ lọt:**
- `dao_trai_phai` so trung bình x cả skeleton, nên nếu chỉ vài điểm trong skeleton bị đảo thì trung bình vẫn đúng và script không cờ.
- Điểm bị nhảy xa hoặc nằm ngoài hộp mặt (`nhay_diem`, `diem_ngoai_hop`) và seat theo hông thuộc phần tùy chọn mà nhóm chưa làm, nên những lỗi đó có thể lọt.
- `pose_dao_lr` cố ý không kiểm cổ tay vì khoanh tay là hợp lệ, nên cổ tay gán nhầm L/R sẽ không bị cờ.

**Việc sẽ làm tiếp:** sau khi Nam chạy lại report cuối, mình so 8 cờ của mình với report và sửa `issue_list_duc.csv` nếu lệch, rồi báo Thủy. Mình cũng sẽ hỏi Thủy xem còn cờ OMS mức cao nào cần mình xác nhận.
