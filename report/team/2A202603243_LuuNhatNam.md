# Báo cáo cá nhân · Day 23

- MSSV: 2A202603243
- Họ và tên: Lưu Nhật Nam
- Nhóm: 4n

## Phần việc và bằng chứng

- **TODO-6.** Kiểm dây chéo bị thiếu, mặt nạ phủ cổ tay Visible và mức chồng của hai mặt nạ. Trên CAB-L01, kết quả khớp cả hai ca mặt nạ bắt buộc. Trên CAB-B01, năm cờ TODO-6 có bằng chứng tại `OMS-MAT-01` đến `OMS-MAT-05`.
- **Hồ sơ và issue.** Đối chiếu 27 cờ hồ sơ với manifest, phiếu đồng ý, chia tập và ma trận phủ. Gom issue từ các phần đã bàn giao và so từng dòng theo phần, đối tượng, vị trí và mã quy tắc. Bản nộp có 53/53 mục đã đối chiếu, gồm 12/12 cờ OMS mức cao sau khi gộp dòng cùng vị trí và mã.
- **Tích hợp và Ô 4.** Ghép TODO-1/2 của Thủy, TODO-3/4 của Quang và TODO-5/7 của Đức với TODO-6. Bản đủ 7 TODO đạt 89,7% precision và 100% recall trên CAB-L01. Report CAB-B01 có 55 dòng cờ. Ô 4 ghi Hold vì phiếu C021 đã rút đồng ý mà còn năm clip liên kết.

[Bảng issue của nhóm](../../ket-qua/issue_list.csv) · [Ô 4](group_report.md)

## Điều rút ra

Cùng một mã `thieu_mat_na` có thể cần cách sửa khác nhau. Ảnh 17 thấy rõ dây chéo S2 và cần bổ sung polygon. Ảnh 38 đã có mặt nạ dây ở S3. Trung điểm hông người #246 nằm ở S3 nhưng nhãn `seat` là S4. Ca này cần sửa `seat` rồi kiểm lại, theo `OMS-MAT-01` và `OMS-MAT-05`.

Mẫu kiểm thêm 8 ảnh ngoài cờ cũng phát hiện ảnh 36 thiếu box `person` của trẻ trong ghế S3. Khi đối chiếu, cần nhìn cả đối tượng trong ảnh và phần annotation đã xuất.
