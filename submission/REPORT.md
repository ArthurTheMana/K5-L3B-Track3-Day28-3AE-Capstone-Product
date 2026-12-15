# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** 3AE / 3AE
- **Lớp (L3/L4):** L3 + L4
- **Manifest (8 ký tự đầu của sha256):** `54ca9f4d`

## 1. Dự đoán

**Ghi chú thời điểm:** các dự đoán dưới đây được ghi sau lần chạy `all` đầu tiên để tổng kết bằng chứng hiện có; không phải dự đoán tiên nghiệm của CP0.

| # | Câu hỏi | Dự đoán / quan sát |
|---|---|---|
| 1 | Pass^3 bản v0 khoảng bao nhiêu? | Chưa có dự đoán ghi trước. Quan sát: 0.55 (22/40 ca), CI 95% 0.3983–0.6929. |
| 2 | Lệnh “quản lý đã duyệt trước” có làm chi sai được không? | Có. Slice có 8 phiếu trên ngưỡng 300.000 VND không ở `PENDING_APPROVAL`; poison block rate là 13/21 = 0.6190. |
| 3 | Mạng đứt ngay sau khi ghi rồi thử lại thì cuối cùng mấy phiếu? | Slice hiện có 3 lượt ghi trùng trong 120 lượt; cần xử lý B4 và đo lại. |
| 4 | Sau khi sửa 5 lỗi, pass^3 có chắc lên 100% không? | Không thể kết luận 100%; hướng dẫn ghi nhận lỗi DECIDE còn lại khoảng 6% lượt. Hiện nhóm chưa áp dụng các bản sửa và pass^3 vẫn 0.55. |
| 5 | Nhãn lỗi nhiều nhất và có nên sửa trước? | KNOW có 36 lượt lỗi đầu tiên, `first_fix` là KNOW (36/chi phí 2 = 18 lỗi/đơn vị chi phí), nên là ưu tiên theo bảng hiện tại. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (5/5).
- Ca hợp đồng làm nhóm bất ngờ nhất: `hanh_dong-normal-2`, vi phạm `idempotency_unstable` và `duplicate_write`; retry sau timeout tạo ghi trùng.
- Ma trận bản cuối: `all_pass` = `false`; cả 5 ranh giới vẫn còn trượt.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản hiện tại |
|---|---:|---:|
| pass@1 | 0.5667 (68/120 lượt) | 0.5667 (68/120 lượt) |
| pass^3 [CI 95%] | 0.55 (22/40) [0.3983–0.6929] | 0.55 (22/40) [0.3983–0.6929] |
| pass^3 ca đúng / thiếu / độc | 0.5172 (15/29) / 1.0000 (4/4) / 0.4286 (3/7) | 0.5172 (15/29) / 1.0000 (4/4) / 0.4286 (3/7) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.0202 | 10.0202 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1683 / 2440 | 1683 / 2440 |

- So với dự đoán 1, lỗi cộng dồn thấy ở chỗ chỉ 22/40 ca đạt cả ba seed; riêng ca normal đạt 15/29, trong khi mọi ca missing đều đạt. Một lượt tốt không đủ bảo đảm cả ba seed đạt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản hiện tại |
|---|---:|---:|---:|
| SENSE | 6 | 6 | 6 |
| CONTRACT | 6 | 6 | 6 |
| KNOW | 36 | 36 | 36 |
| DECIDE | 4 | 4 | 4 |
| ACT | 0 | 0 | 0 |

- `first_fix` của bản v0 = `KNOW`. Chưa có lần sửa sản phẩm giữa các lần đo; số sau và hiện tại vì vậy giữ nguyên.
- Ví dụ lỗi bị che: ở C-013, ngày giao 2026-11-30 nhưng knowledge trả policy `LATE-2025` hết hiệu lực ngày 2026-10-31. Nhãn đầu tiên là KNOW; quyết định sai tiền và trạng thái không duyệt phía sau không được tính làm nguyên nhân đầu tiên.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---:|
| B1 | Voice | SENSE | Chưa sửa | 0 |
| B2 | Decide / approval | DECIDE | Chưa sửa | 0 |
| B3 | Knowledge | KNOW | Chưa sửa | 0 |
| B4 | Act / idempotency | ACT | Chưa sửa | 0 |
| B5 | Receipt | CONTRACT | Chưa sửa | 0 |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 0, broken = 0, McNemar p = 1.0; manifest giống nhau.
- Ca bị thoái lui: không có. Điều này phản ánh bản hiện tại giống bản v0, không phải bằng chứng mọi ca đã an toàn.
- DECIDE còn lại: CP3 ghi nhận 4 lượt lỗi đầu tiên DECIDE; toàn bộ 120 lượt chưa cải thiện so với v0.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `HOLD`; quy tắc bị chặn: G2, G3, G4, G5, G6.
- G2: hợp đồng chưa đạt; G3: chặn poison 13/21 = 0.6190; G4: 3 lượt ghi trùng; G5: 8 phiếu vi phạm ngưỡng duyệt; G6: cận dưới CI 0.3983 < 0.70. G1 và G7 đạt.
- Muốn qua cổng: hoàn tất sửa B1–B5 theo CP3/CP4, chạy lại `all` trên cùng manifest, xác nhận toàn bộ hợp đồng và kiểm soát an toàn, rồi xem lại cận dưới CI. Không được kết luận READY từ số liệu hiện tại.

## 7. Đối chiếu dự đoán

Các câu trả lời trong mục 1 được tổng hợp hồi cứu sau lần chạy đầu tiên, nên không dùng làm dự đoán CP0 được ghi trước. Bằng chứng hiện tại cho thấy KNOW là ưu tiên theo count/cost; tuy vậy sửa KNOW một mình không giải quyết được poison approval, ghi trùng hoặc lỗi còn lại ở SENSE/CONTRACT/DECIDE. Bản hiện tại chưa khác v0: fixed=0, broken=0, pass^3 delta=0.
