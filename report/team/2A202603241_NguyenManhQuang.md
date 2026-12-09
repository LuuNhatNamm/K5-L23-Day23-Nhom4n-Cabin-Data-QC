# Báo cáo cá nhân Day 23 — Nguyễn Mạnh Quang

- **MSSV:** 2A202603241
- **Phần được phân công:** TODO-3, TODO-4 (DMS, đối chiếu sự kiện và EAR); viết prompt AI cho một quy tắc; kiểm tra mẫu cờ DMS checkpoint.

## Công việc đã thực hiện

### TODO-3 — Đối chiếu sự kiện với nhãn frame

Hoàn thiện `todo3_dms_su_kien_vs_frame()` trong [src/kiem_cabin.py](../../src/kiem_cabin.py):

- So sự kiện `eyes_closed`, `yawn`, `phone` với nhãn frame tương ứng; phát hiện sự kiện lệch nhãn và đoạn nhãn đủ dài nhưng thiếu sự kiện.
- Báo nhãn frame ngoài tập giá trị và hai sự kiện cùng loại chồng nhau.
- Tránh tạo cờ trùng cho sự kiện ngắn/đảo chiều vốn đã được checker cơ bản phát hiện; gộp cờ sự kiện lệch và đoạn nhãn liên quan thành một issue.

### TODO-4 — Kiểm tra EAR

Hoàn thiện `todo4_dms_ear()` trong [src/kiem_cabin.py](../../src/kiem_cabin.py):

- Tính EAR riêng cho từng mắt và clip; lấy median của các frame `eye=open` làm mức mở riêng.
- Chỉ cờ đoạn ít nhất 5 frame liên tiếp có `eye=open` và EAR dưới 45% mức mở.
- Kiểm độ dài theo từng mắt trước khi gộp các khoảng trùng để tránh cờ lặp.

### Kiểm tra checkpoint DMS

Dùng `xem.py` xem frame và biểu đồ cho năm cờ, ghi tọa độ, quyết định và việc cần làm vào [ket-qua/issue_list.csv](../../ket-qua/issue_list.csv):

| Issue | Cờ đã xem | Kết luận và hướng xử lý |
|---|---|---|
| I-001 | CAB-1001, frame 226–348 | `mouth=yawn` ở 226–288 nhưng event hiện là 286–348; kiểm clip rồi sửa khoảng event. |
| I-002 | CAB-1003, frame 230–277 | Có đoạn `eye=closed` nhưng thiếu event; xác nhận clip rồi bổ sung. |
| I-003 | CAB-1003, frame 154–171 | EAR mắt trái thấp bất thường trong khi nhãn `eye=open`; ưu tiên kiểm landmark vùng lóa, chưa tự đổi nhãn mắt. |
| I-004 | CAB-1004, frame 300–304 | `gaze` rỗng; cần xem clip để gán giá trị hợp lệ, không suy đoán từ cờ. |
| I-005 | CAB-1005, frame 141–146 | Event `eyes_closed` dài 6 frame, dưới ngưỡng 16; xác nhận clip rồi bỏ event nếu chỉ là chớp mắt ngắn. |

### Prompt AI

Soạn prompt TODO-4 theo bốn phần dữ liệu vào, quy tắc, định dạng đầu ra và ràng buộc; thử bằng EAR/landmark giả lập, không gửi ảnh hoặc video. Kết quả ghi trong [ket-qua/prompt_ai.md](../../ket-qua/prompt_ai.md): 5 ca sai tạo đúng 5 cờ, 5 ca hợp lệ tạo 0 cờ.

## Kiểm thử và kết quả

- `python -m unittest discover -s tests`: **13 tests passed**.
- `python -m py_compile src\kiem_cabin.py tests\test_qc.py`: thành công.
- `git diff --check`: thành công.
- Trên CAB-L01, TODO-3/4 khớp các lỗi DMS tương ứng trong đáp án; clip đeo kính không bị cờ EAR nhầm.
- Grader tổng lô luyện hiện ở **precision 33.3%, recall 42.3% (11/26 lỗi bắt buộc)**. Chưa đạt mục tiêu ≥70% / ≥80%; các TODO khác và cờ nhầm của checker cơ bản vẫn cần được nhóm hoàn thiện.

## Việc còn lại

- Xem lại toàn đoạn clip trước khi sửa nguồn nhãn/event, nhất là vùng landmark mắt trái CAB-1003 và giá trị gaze CAB-1004.
- Bàn giao phần DMS kèm kết quả grader; issue list hiện có năm mẫu checkpoint, chưa phải danh sách issue tổng tối thiểu 20 cờ của cả nhóm.
