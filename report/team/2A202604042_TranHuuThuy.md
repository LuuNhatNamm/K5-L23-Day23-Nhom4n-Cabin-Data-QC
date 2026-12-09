# Báo cáo cá nhân · Day 23

- MSSV: 2A202604042
- Họ và tên: Trần Hữu Thủy
- Tên nhóm: Nhom4n

## Phần việc và bằng chứng

- **TODO-1:** Tôi viết quy tắc kiểm phiếu đồng ý cho dữ liệu thật, gồm mã phiếu, người đứng tên, sáu mục đồng ý, người tick và trạng thái rút đồng ý. Tôi thay lời gọi checker thiếu phiếu cũ trong `main()`.
- **TODO-2:** Tôi viết quy tắc phát hiện dữ liệu mô phỏng trong tập test, người xuất hiện ở cả train và test, và ô phụ kiện × ánh sáng thiếu clip thật.
- **Kết quả và bàn giao:** Code nằm ở commit `101897f` trên nhánh `thuy`. Grader CAB-L01 khớp **3/3 lỗi TODO-1** và **6/6 lỗi TODO-2**. Tôi đưa [danh sách 17 cờ hồ sơ](../../ket-qua/co_ho_so_CAB-L01.csv) lên nhánh `thuy` ở commit `0ea5afa` để Nam kiểm tay.
- **Kiểm chéo TODO-6:** Tôi đối chiếu code của Nam ở commit `10b5544`. Hai ca Bài 2 trên CAB-L01 khớp đáp án. Trong phép thử với mức chồng 20%, 30% và 40%, chỉ mức 40% tạo cờ. Năm cờ TODO-6 trên CAB-B01 khớp với các issue `OMS-MAT-01` đến `OMS-MAT-05` trong báo cáo tạm.

## Điều rút ra

Một phiếu có thể liên quan đến nhiều file. Trong CAB-L01, sáu file cùng dùng phiếu `C012` đã rút đồng ý. Script ghi một cờ cho mỗi file để người xử lý biết cần rà soát những file nào. Grader tính đây là một lỗi phiếu trong đáp án. Khi kiểm tay, tôi tra `consent_id` của từng file trong `manifest.csv`, rồi đối chiếu cột `trang_thai` của phiếu trong `phieu_dong_y.csv`.
