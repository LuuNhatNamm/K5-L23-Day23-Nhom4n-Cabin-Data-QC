# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Nhóm 4n · Nam phụ trách tổng hợp · 09/12/2026
Bản tích hợp TODO-1/2, TODO-5/7 và TODO-6. Kết quả hiện tại đối chiếu theo `report_CAB-B01_tam.csv`. Cập nhật sau khi có TODO-3/4.

## 1. Máy quét gì

| Phần | Đầu vào của lô | Số dòng cờ | Mức cao |
|---|---|---:|---:|
| Hồ sơ | 354 dòng manifest, 56 phiếu, 354 dòng chia tập và 15 ô phủ. Kiểm danh tính, phiếu, split và ma trận | 27 | 24 |
| DMS | 8 clip, 2.880 frame và 11 sự kiện. Kiểm thời lượng, khoảng sự kiện và cấu trúc landmark Bài 3 | 7 | 7 |
| OMS | 40 ảnh, 264 annotation. Kiểm box cơ bản, mặt nạ dây và pose Bài 4 | 13 | 13 |
| **Tổng** | | **47** | **44** |

CAB-L01 bắt đúng **23/26 lỗi bắt buộc**, precision **88,5%** và recall **88,5%**. Hai ca mặt nạ bắt buộc đều khớp. Grader ghi hai cờ thiếu mặt nạ dư trong lô luyện do mâu thuẫn về ghế hoặc vùng ngực bị che. Ba lỗi bắt buộc còn lọt trên lô luyện nằm ở nhóm sự kiện và EAR của TODO-3/4.

## 2. Phần đã đối chiếu

- [Issue list](../../ket-qua/issue_list.csv) có **45 mục** khớp khóa `phan, doi_tuong, vi_tri, quy_tac` của bản tích hợp. Gộp hai cặp có cùng khóa và cùng hướng sửa: đảo mắt/lông mày ở cùng đoạn DMS và đảo vai/hông ở cùng người OMS.
- Hồ sơ có 26 cờ cần xử lý và 1 cờ hợp lệ (`HOSO-01`, ghi chú GPS đã tắt). DMS có 6 issue được đối chiếu qua bảng sự kiện/landmark hoặc bằng chứng Đức bàn giao. OMS có đủ **12/12 cờ mức cao theo khóa**, gồm 5 cờ mặt nạ, 4 cờ pose và 3 cờ box cơ bản. Trong 45 mục có 44 mục cần xử lý và 1 mục hợp lệ. Tỉ lệ xác nhận cờ theo khóa là **44/45 (97,8%)** trên bản chạy này.
- Lấy ngẫu nhiên 8/28 ảnh OMS ngoài cờ (seed 23, mã 1, 4, 13, 16, 18, 27, 36, 39), kiểm lớp và ghế của box, tình trạng dây nhìn thấy và hiện diện pose. Phát hiện 1 ảnh có lỗi lọt, **1/8 (12,5%)**, khoảng Wilson 95% xấp xỉ **2,2–47,1%**. Ngoại suy thô khoảng 4/28 ảnh OMS ngoài cờ có ít nhất một lỗi trong các mục vừa kiểm. Mẫu hiện tại chỉ gồm OMS.
- Ca ngoài cờ trên ảnh **36**, ghế **S3**, vùng x=916–1004, y=176–330. Annotation #237 là `child_seat`, ảnh còn thấy trẻ bên trong và thiếu box `person`. Giao người gán nhãn OMS bổ sung `person`, cùng seat S3, `age=child` và `can_review=true`. Ghi riêng ca này vì report máy hiện tại chưa gắn cờ ảnh 36.

## 3. Rủi ro đã biết

- Ba ô khẩu trang × đêm IR, nắng gắt và hầm còn thiếu clip thật (`HOSO-25` đến `HOSO-27`). Ô nắng gắt có 0/10.
- Cờ thiếu mặt nạ cần xem ngực và ghế. Ảnh 33 cần chỉnh belt vì bị che, còn ảnh 38 cần sửa seat theo hông (`OMS-MAT-04`, `OMS-MAT-05`).
- Khi tích hợp TODO-3/4, tái tạo report, so lại issue hiện tại, xác nhận các cờ mới và cập nhật Ô 4 để số liệu khớp commit nộp.

## 4. Quyết định lô

**Hold sơ bộ.** Phiếu C021 đã rút đồng ý nhưng còn năm clip liên kết (`HOSO-05`, `HOSO-06`, `HOSO-10`, `HOSO-12`, `HOSO-19`). Ngoài ra còn phiếu thiếu, sai người hoặc chưa hợp lệ và lỗi chia tập (`HOSO-04`, `HOSO-08`, `HOSO-11`, `HOSO-18`, `HOSO-21` đến `HOSO-24`). Trước khi xét Release, xử lý các mục hồ sơ chặn, trả lại các ca OMS cần sửa, chạy lại script tích hợp và kiểm chứng các mục đã xử lý.

## 5. Kiểm chéo

| Phần | Người làm | Người kiểm chéo | Bằng chứng và trạng thái |
|---|---|---|---|
| TODO-1/2 · Hồ sơ | Thủy | Nam | **Đã xác nhận kiểm chéo ngày 09/12/2026.** Nam duyệt kết quả đối chiếu do Codex thực hiện trên commit `df2b2df` (phần Thủy từ `101897f`). CAB-L01 khớp 9/9 lỗi thuộc TODO-1/2, 0 cờ nhầm. CAB-B01 đối chiếu đủ 24 cờ TODO-1/2, bằng chứng `HOSO-04`–`HOSO-27`. |
| TODO-6 · Mặt nạ | Nam | Quang | Hai ca Bài 2 trên CAB-L01 đã khớp đáp án. Năm cờ CAB-B01 có bằng chứng ở `OMS-MAT-01`–`OMS-MAT-05`. Chờ Quang kiểm chéo trên nhánh LuuNam. |
| TODO-5/7 · Landmark và pose | Đức | Thủy | Đã tích hợp phần Đức và đối chiếu 8 issue Đức bàn giao với bản chạy tạm. Chờ Thủy kiểm chéo. |
| TODO-3/4 · Sự kiện và EAR | Quang | Đức | Chờ Quang bàn giao code và bằng chứng để Đức kiểm chéo. |

Khi xác nhận, người kiểm chéo ghi mã commit đã xem, mã issue đã đối chiếu và kết luận. Các kết quả trên phản ánh lần chạy hiện tại.
