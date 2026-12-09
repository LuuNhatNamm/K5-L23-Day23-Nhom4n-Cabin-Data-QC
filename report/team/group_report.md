# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Nhóm 4n · Nam phụ trách tổng hợp · 09/12/2026

Bản tích hợp đủ TODO-1 đến TODO-7. Phần hồ sơ lấy từ nhánh `thuy` (`101897f`), sự kiện và EAR từ nhánh `quang` (`94d6948`), landmark và pose từ nhánh `duc` (`7ed1f92`), và mặt nạ dây an toàn từ nhánh `LuuNam` (`df2b2df`). Đã sinh lại report từ script tích hợp và đối chiếu khớp từng byte với [report CAB-B01](../../ket-qua/report_CAB-B01.csv).

## 1. Máy quét gì

| Phần | Đầu vào và quy tắc | Số dòng cờ | Mức cao |
|---|---|---:|---:|
| Hồ sơ | 354 dòng manifest, 56 phiếu, 354 dòng chia tập và 15 ô phủ. Kiểm danh tính, phiếu, chia tập và ma trận phủ | 27 | 24 |
| DMS | 8 clip, 2.880 frame và 11 sự kiện. Kiểm giá trị nhãn, sự kiện, EAR và cấu trúc landmark | 15 | 15 |
| OMS | 40 ảnh, 264 annotation. Kiểm box, mặt nạ dây và pose | 13 | 13 |
| **Tổng** |   | **55** | **52** |

CAB-L01 khớp **26/26 lỗi bắt buộc**, precision **89,7%**, recall **100%** và điểm script **40/40 trên lô luyện**. Cả **8/8 test** trong repo đều đạt. Số liệu dùng báo cáo này là số đo từ bản tích hợp. Các báo cáo cá nhân có thể ghi kết quả thử ở thời điểm bàn giao trên nhánh riêng.

## 2. Kiểm tay và đối chiếu issue

- [Issue list](../../ket-qua/issue_list.csv) khớp **53/53 khóa cờ** theo `phan, doi_tuong, vi_tri, quy_tac`. Hai cặp dòng có cùng khóa được gộp trong issue list: đảo mắt/lông mày ở cùng đoạn DMS và đảo vai/hông ở cùng person OMS.
- Có 27 mục hồ sơ, 14 mục DMS và 12 mục OMS. Trong 53 mục đã đối chiếu, **52 mục cần xử lý và 1 cờ hợp lệ** (`HOSO-01`, ghi chú GPS đã tắt). Tỷ lệ cờ xác nhận cần xử lý theo khóa là **52/53 (98,1%)**. Đã kiểm đủ **12/12 cờ OMS mức cao theo khóa**.
- Bốn cờ DMS bổ sung dẫn đến hai việc sửa. Ở `cab_1004`, đổi `eye=open` thành `closed` ở frame 92–109 và giữ sự kiện nhắm mắt (`I-006`, `I-007`). Ở `cab_1007`, giữ sự kiện 150–185 và bỏ dòng trùng 156–194 (`I-008`, `I-009`). Hai cờ trong mỗi cặp cùng dẫn về một lần sửa. Bằng chứng kèm theo ở [frame 100](../../ket-qua/issue/xem_cab_1004_f100.png) và [frame 194](../../ket-qua/issue/xem_cab_1007_f194.png).
- Cột `nguoi_xu_ly` ghi đầu mối của nhóm. Thủy nhận các mục phiếu, chia tập và ma trận phủ (24). Nam nhận danh tính, box OMS và mặt nạ (11). Quang nhận sự kiện, nhãn DMS và EAR (10). Đức nhận landmark và pose (8).

## 3. Mẫu ngoài cờ và rủi ro còn lại

- Lấy ngẫu nhiên **8/28 ảnh OMS ngoài cờ** (seed 23, ảnh 1, 4, 13, 16, 18, 27, 36, 39). Rà lớp và ghế của box, tình trạng dây nhìn thấy và pose. Phát hiện **1/8 ảnh có lỗi (12,5%)**, khoảng Wilson 95% xấp xỉ **2,2–47,1%**. Ngoại suy thô cho 28 ảnh OMS ngoài cờ là khoảng 4 ảnh có ít nhất một lỗi trong các mục vừa kiểm. Mẫu này chỉ phủ OMS.
- **Ảnh 36, ghế S3:** annotation #237 có `child_seat`, ảnh còn thấy trẻ ở vùng x=916–1004, y=176–330 và thiếu box `person`. Đề xuất bổ sung `person` với seat S3, `age=child`, `can_review=true`. Ca này ghi riêng ở đây để theo dõi lỗi lọt ngoài cờ.
- Ba ô khẩu trang × đêm IR, nắng gắt và hầm còn thiếu clip thật (`HOSO-25` đến `HOSO-27`). Ô nắng gắt có 0/10. Với cờ thiếu mặt nạ, cần kiểm phần ngực nhìn thấy và seat từ hông trước khi chọn cách sửa (`OMS-MAT-04`, `OMS-MAT-05`).

## 4. Quyết định lô

**Hold.** Phiếu C021 đã rút đồng ý nhưng còn năm clip liên kết (`HOSO-05`, `HOSO-06`, `HOSO-10`, `HOSO-12`, `HOSO-19`). Cần xử lý thêm clip thiếu phiếu, sai người, phiếu chưa hợp lệ và lỗi chia tập (`HOSO-04`, `HOSO-08`, `HOSO-11`, `HOSO-18`, `HOSO-21` đến `HOSO-24`).

Thủy làm đầu mối xử lý hồ sơ và chia tập, phối hợp với nhóm phụ trách nguồn dữ liệu. Nam tổng hợp bằng chứng và kiểm lại các mục chặn. Chuyển các issue DMS/OMS đã xác nhận cho đầu mối tương ứng để chỉnh nhãn và tái kiểm. Khi xem xét Release, chạy lại QC trên phiên bản đã xử lý và đối chiếu từng issue. Bộ dữ liệu gốc CAB-B01 được dùng làm đầu vào cho báo cáo này.

## 5. Kiểm chéo

| Phần | Người làm | Người kiểm chéo | Kết luận và bằng chứng |
|---|---|---|---|
| TODO-1/2 · Hồ sơ | Thủy | Nam | **Nam thực hiện phần xác nhận kiểm chéo ngày 09/12/2026.** Kiểm trên commit `df2b2df`, phần Thủy từ `101897f`. CAB-L01 khớp 9/9 lỗi, 0 cờ nhầm. CAB-B01 đối chiếu đủ 24 cờ theo `HOSO-04`–`HOSO-27`. |
| TODO-3/4 · Sự kiện và EAR | Quang | Đức | Đức đối chiếu 5 issue Quang bàn giao và xác nhận cả 5 là lỗi thật. Bốn issue dùng mã `I-001`–`I-004`, ca Quang ghi `I-005` được gộp vào `DMS-BASE-02`. [Báo cáo của Đức](2A202603334_LeHoangDuc.md) |
| TODO-5/7 · Landmark và pose | Đức | Thủy | Thủy xác nhận kết quả chạy lại trên nhánh `duc`, commit `f90a73f`. CAB-L01 khớp 5/5 lỗi thuộc hai TODO. CAB-B01 khớp cờ máy với 8/8 issue `I-D01`–`I-D08`. Phạm vi gồm rà code, khớp đáp án lô luyện và đối chiếu CSV lô chấm. [Review của Thủy](review_thuy.md) |
| TODO-6 · Mặt nạ | Nam | Quang | Quang chấp nhận TODO-6 trên `LuuNam` commit `10b5544`. Hai ca mặt nạ bắt buộc trên CAB-L01 khớp đáp án. Năm cờ CAB-B01 có bằng chứng ở `OMS-MAT-01`–`OMS-MAT-05`. [Review của Quang](review_quang.md) |
