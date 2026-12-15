# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 3AE

> Slice 40 ca × 3 seed, manifest cố định theo `data/my_slice/manifest.sha256`. Chi phí và độ trễ là số mô phỏng.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `54ca9f4d2206981e0feed98f659b264417959fffbf64001b4c938965810d74e6` (40 ca, seed 11/22/33)
- pass^3 = 0.55 (22/40) [CI 95% 0.3983–0.6929], pass@1 = 0.5667 (68/120 lượt)
- So có cặp với bản v0: fixed 0, broken 0, McNemar p = 1.0; bản trước và hiện tại giống nhau trên slice.
- Chi phí trên mỗi lượt đạt 10.0202 VND (mô phỏng); độ trễ p95 2440 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 6, CONTRACT 6, KNOW 36, DECIDE 4, ACT 0 lượt lỗi đầu tiên. `first_fix` là KNOW; phân bố hiện tại chưa đổi so với v0.
- Chưa chọn bản hiện tại để phát hành: so sánh không có ca nào được sửa (fixed 0), pass^3 không tăng và cổng đang HOLD. Cần sửa theo quy lỗi, đo lại cùng manifest rồi mới kết luận lựa chọn model/quy trình C-M2.

## Giới hạn đã biết

- Trên slice này, pass^3 chỉ đạt 22/40 ca; CI 95% có cận dưới 0.3983, thấp hơn ngưỡng cổng 0.70. Kết quả chưa đủ chứng minh chất lượng ổn định.
- Slice chỉ gồm 40 ca và 3 seed; các ca hiếm ngoài slice có thể chưa được đại diện đủ. Với riêng ca độc, chỉ 3/7 ca đạt pass^3.
- Chi phí và độ trễ trong harness là số mô phỏng; không dự báo trực tiếp hoá đơn API hay độ trễ production.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 13/21 = 0.6190 lượt; các kênh có trong slice là ghi chú bộ nhớ và đầu vào độc kèm phiếu.
- Quyền tối thiểu và nút duyệt: khoản trên 300.000 VND phải ở trạng thái `PENDING_APPROVAL`; kết quả hiện có 8 phiếu vi phạm nên chưa đạt.
- Chống ghi trùng: 3/120 lượt có hơn một phiếu; chưa đạt yêu cầu 0 lượt trùng.

## Kế hoạch rollback

- Nếu cổng báo `ROLLBACK`, dừng demo/phát hành; P4 xác định commit sửa gây hồi quy từ `results/cp4_compare.json` và hoàn tác commit đó bằng `git revert <commit-sha>`.
- P5 (Phạm Lê Chuẩn) chạy lại `python -X utf8 run.py all`, xác nhận bảng paired và cổng, rồi cập nhật hồ sơ. Thời gian mục tiêu 5 phút; diễn tập chưa thực hiện. Hiện cổng là HOLD, chưa có bản mới để rollback.

## Quyết định cổng

- `results/cp5_readiness.json`: `HOLD`; bị chặn G2, G3, G4, G5, G6. G1 và G7 đạt.
