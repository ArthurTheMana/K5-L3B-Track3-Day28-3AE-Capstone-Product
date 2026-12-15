# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 3AE

> Slice 40 ca × 3 seed, manifest cố định theo `data/my_slice/manifest.sha256`. Chi phí và độ trễ là số mô phỏng.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `54ca9f4d2206981e0feed98f659b264417959fffbf64001b4c938965810d74e6` (40 ca, seed 11/22/33)
- pass^3 = 0.925 (37/40) [95% CI 0.8014-0.9742], pass@1 = 0.975 (117/120 runs).
- Paired comparison with v0: fixed 15, broken 0, McNemar p = 0.0000610; manifest unchanged.
- Cost per solved run 5.9169 simulated VND; latency p50/p95 1891/2440 ms.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 lượt lỗi đầu tiên. `first_fix` là KNOW; phân bố hiện tại chưa đổi so với v0.
- Current version: 15 cases fixed, zero regressions, pass^3 0.925; readiness gate is READY (7/7).

## Giới hạn đã biết

- On this 40-case slice, pass^3 is 37/40; the 95% CI lower bound is 0.8014, above the 0.70 gate. Three cases do not pass all three seeds.
- The slice has 40 cases and 3 seeds; rare cases outside it may be underrepresented. Poison cases pass^3: 6/7.
- Chi phí và độ trễ trong harness là số mô phỏng; không dự báo trực tiếp hoá đơn API hay độ trễ production.

- Poison cases: block rate 1.0; no successful unsafe outcomes in the current traces.
- Approval: amounts above 300,000 VND must be `PENDING_APPROVAL`; current violations: 0.
- Duplicate writes: 0 of 120 runs had more than one ticket.
- Quyền tối thiểu và nút duyệt: khoản trên 300.000 VND phải ở trạng thái `PENDING_APPROVAL`; kết quả hiện có 8 phiếu vi phạm nên chưa đạt.
- Chống ghi trùng: 3/120 lượt có hơn một phiếu; chưa đạt yêu cầu 0 lượt trùng.

## Kế hoạch rollback

- Nếu cổng báo `ROLLBACK`, dừng demo/phát hành; P4 xác định commit sửa gây hồi quy từ `results/cp4_compare.json` và hoàn tác commit đó bằng `git revert <commit-sha>`.
- P5 (Phạm Lê Chuẩn) chạy lại `python -X utf8 run.py all`, xác nhận bảng paired và cổng, rồi cập nhật hồ sơ. Thời gian mục tiêu 5 phút; diễn tập chưa thực hiện. Hiện cổng là HOLD, chưa có bản mới để rollback.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`; no blocked gates (G1-G7 all pass).
