# Review của Quang — Branch trưởng nhóm Nam

- **Người review:** Quang
- **Người được review:** Nam
- **Branch:** `LuuNam`
- **Commit review:** `10b5544`
- **Ngày:** 09/12/2026

## Phạm vi đã review

Branch `LuuNam` của Nam bao gồm tích hợp script QC, hồ sơ, report, issue list và phần TODO-6 cho mặt nạ dây an toàn.

## Kết quả review TODO-6

Hàm `todo6_bai2_mat_na()` trong `src/kiem_cabin.py` đã kiểm đủ ba quy tắc cốt lõi:

1. Person có `belt=fastened` nhưng ghế không có mặt nạ dây chéo.
2. Mặt nạ dây chéo phủ cổ tay có pose `Visible`.
3. Hai mặt nạ chồng nhau trên hơn 30% diện tích của mặt nạ nhỏ hơn.

Phần mặt nạ dùng polygon COCO, pose điểm 10/11 và phép giao mask nên phù hợp với dữ liệu và guideline của bài. Hai ca mặt nạ bắt buộc trên CAB-L01 khớp đáp án. Trên CAB-B01, năm cờ có bằng chứng tại `OMS-MAT-01` đến `OMS-MAT-05`.

**Kết luận TODO-6:** Chấp nhận.

## Kiểm tra lô luyện

Kết quả chạy report trên CAB-L01:

- 36 cờ.
- Precision bắt buộc: 88,5%.
- Recall bắt buộc: 88,5%.
- Điểm script bắt buộc: 40/40.
- Hai ca mặt nạ bắt buộc khớp.

Các lỗi còn thiếu thuộc TODO-3/4 hoặc các quy tắc nâng cao, không nằm trong phần TODO-6 do Nam phụ trách.

## Kiểm tra unit test

Chạy `python -m unittest tests.test_qc` trên branch hiện tại:

- 9 test vượt.
- 4 test thất bại.
- Các test thất bại đều thuộc TODO-3/4: `todo3_dms_su_kien_vs_frame()` và `todo4_dms_ear()` đang để `pass`.

Các test này không làm hỏng phần TODO-6, nhưng branch chưa hoàn chỉnh ở phạm vi quy tắc bắt buộc toàn lab.

## Vấn đề cần sửa trước khi merge

1. **Bắt buộc:** Implement `todo3_dms_su_kien_vs_frame()` cho TODO-3.
2. **Bắt buộc:** Implement `todo4_dms_ear()` cho TODO-4.
3. Sửa lỗi encoding trên Windows trong phần in kết quả/report nếu chạy trong console CP1252.
4. Chạy lại unit test sau khi TODO-3/4 được hoàn tất.
5. Chạy lại `src/kiem_cabin.py` trên CAB-B01 để sinh `ket-qua/report_CAB-B01.csv`.
6. Đối chiếu report cuối với `ket-qua/issue_list.csv`; report hiện tại là bản tạm `report_CAB-B01_tam.csv`.

## Nhận xét tổng thể

Phần TODO-6 của Nam đạt yêu cầu và có bằng chứng đối chiếu ở lô luyện/lô B01. Tuy nhiên, nhánh chưa sẵn sàng merge tổng thể vì TODO-3/4 chưa được implement và còn các test liên quan thất bại.
