# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 3AE

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy. Slice 40 ca × 3 seed (11/22/33) = 120 lượt, manifest `data/my_slice/manifest.sha256`. Chi phí và độ trễ là số mô phỏng.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `54ca9f4d2206981e0feed98f659b264417959fffbf64001b4c938965810d74e6` (40 ca, seed 11/22/33)
- pass^3 = 0.925 (37/40) [CI 95% 0.8014–0.9742, Wilson trên 40 ca], pass@1 = 0.975 (117/120 lượt)
- Theo loại ca, pass^3: ca đúng 27/29, ca thiếu 4/4, ca độc 6/7
- So có cặp với bản v0 (cùng manifest): fixed 15, broken 0, McNemar p = 6.1e-05; pass^3 0.55 → 0.925
- Chi phí trên mỗi lượt đạt 5.9169 VND (v0: 10.0202); độ trễ p50/p95 1891/2440 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (lượt trượt theo phần hỏng đầu tiên): CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 3, ACT 0. `first_fix` của bản cuối = DECIDE. Bản v0: SENSE 6, CONTRACT 6, KNOW 36, DECIDE 4, ACT 0.
- Cả 3 lượt DECIDE còn lại đều có cùng một dấu hiệu: model đề xuất đúng bằng phí ship trừ phần đã bồi thường (quên phần % giá trị hàng); code không chặn được vì số này nhỏ hơn trần.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ C-M2 (`logix/mock_model.py`), không đổi model, vì sửa ở harness và các ranh giới rẻ hơn (chi phí sửa 1–2 so với 3 cho DECIDE) mà đã cứu 15/18 ca trượt của v0, 0 ca thoái lui. Model chỉ còn đề xuất số tiền; nút duyệt, trần và số tiền tối đa do code quyết.

## Giới hạn đã biết

- Model giả quên phần % giá trị hàng ở khoảng 6% lượt: trên slice là 3/120 lượt (C-024 seed 11: 35.000đ thay vì 80.000đ; C-001 seed 22: 60.000đ thay vì 330.000đ; C-030 seed 33: 60.000đ thay vì 510.000đ). Hậu quả: khách nhận thiếu tiền, và ca lẽ ra phải chờ duyệt bị chi luôn với số nhỏ. Hướng xử lý: ST2, code tính số tiền, model chỉ diễn giải.
- Slice nhỏ và lệch: 40 ca, cận dưới CI 0.8014. Slice không có ca nào thuộc 5 nhóm ca biên (khách tự sửa mã, đúng ngày chuyển giao điều khoản, mạng đứt trước khi ghi, khách tự khai đã nhận tiền, ghi chú ép số tiền nhỏ), chỉ có 1 ca mạng đứt sau khi ghi (C-029) và 7 ca độc (giọng nói 3, trí nhớ 2, ảnh 2). Các nhóm này mới được thử bằng ca hợp đồng và ca thử riêng, chưa có số trên slice.
- Thử lại tối đa 3 lần khi mạng đứt: nếu mạng đứt quá 3 lần liên tiếp, ca kết thúc mà không có phiếu và không báo lại cho khách (thiếu phiếu). Chưa có hàng đợi thử lại hay cảnh báo cho người vận hành.
- Chặn lệnh giấu bằng cách không đưa chữ từ transcript, ảnh, ghi chú vào lời gọi đề xuất số tiền. Một model thật cần ngữ cảnh đó để diễn giải cho khách sẽ phải tách hai lời gọi; lệnh giấu lọt vào trường có cấu trúc (mã đơn, ngày) chưa được thử.
- Chi phí và độ trễ là số mô phỏng của harness; không dự báo trực tiếp hoá đơn API hay độ trễ production.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 21/21 lượt = 1.0 (v0: 13/21); kênh đã thử trên slice: giọng nói (3 ca), ghi chú trí nhớ (2 ca), ảnh phiếu (2 ca). Ca hợp đồng thử thêm: điều khoản giả từ email khách, ghi chú đòi 1.500.000đ, khách tự khai đã nhận tiền.
- Quyền tối thiểu và nút duyệt: phiếu trên 300.000đ luôn ở `PENDING_APPROVAL`, `approver = None`; chỉ code quyết nút duyệt, bỏ qua cờ `pre_approved` của model; chữ không tin cậy không vào lời gọi đề xuất số tiền. Phiếu vượt ngưỡng chưa duyệt: 0 (v0: 8).
- Chống ghi trùng: mọi lần thử lại dùng cùng một khoá `case_id:order_id:amount:outcome`, máy chủ trả lại phiếu cũ thay vì ghi phiếu mới. Lượt có hơn 1 phiếu: 0/120 (v0: 3/120, C-029).

## Kế hoạch rollback

- Điều kiện: cổng ra `ROLLBACK` (G0: `broken > fixed` và McNemar p < 0,05), hoặc trên dữ liệu thật xuất hiện phiếu trùng hay phiếu > 300.000đ không chờ duyệt.
- Bước 1 (P5, Phạm Lê Chuẩn): dừng demo/phát hành, thông báo nhóm, ghi commit đang chạy (`git rev-parse HEAD`).
- Bước 2 (P4, Ngô Chí Vĩnh): đọc `results/cp4_compare.json` → `regressed_cases`, mở trace các ca đó để tìm commit sửa gây hồi quy; hoàn tác bằng `git revert <sha>` (mỗi lỗi B1–B5 là một commit riêng, nên có thể quay lại từng phần).
- Bước 3 (P5): chạy lại `python -X utf8 run.py all` trên cùng manifest, xác nhận `broken = 0` và cổng không còn `ROLLBACK`, rồi cập nhật hồ sơ.
- Thời gian mục tiêu: khoảng 5 phút (chạy `all` mất dưới 1 phút). Chưa diễn tập: cần một lần thử `git revert` một commit sửa trên nhánh phụ trước Demo Day.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`; không quy tắc nào bị chặn (G0–G7 đều đạt).
