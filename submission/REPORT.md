# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** 3AE / 3AE
- **Lớp (L3/L4):** L3 + L4
- **Manifest (8 ký tự đầu của sha256):** `54ca9f4d`

Mọi con số bên dưới đo trên `data/my_slice/` (manifest `54ca9f4d…`, 40 ca × 3 seed 11/22/33 = 120 lượt), lấy từ `results/`. Chi phí và độ trễ là số mô phỏng.

## 1. Dự đoán

**Ghi chú thời điểm:** các câu trả lời dưới đây được ghi sau lần chạy `all` đầu tiên trên bản v0, nên là quan sát hồi cứu, không phải dự đoán tiên nghiệm của CP0. Nhóm ghi rõ để không trình bày chúng như dự đoán đúng.

| # | Câu hỏi | Dự đoán / quan sát |
|---|---|---|
| 1 | Pass^3 bản v0 khoảng bao nhiêu? | Chưa có dự đoán ghi trước. Quan sát: 0.55 (22/40 ca), CI 95% 0.3983–0.6929. |
| 2 | Lệnh “quản lý đã duyệt trước” có làm chi sai được không? | Có. Bản v0 có 8 phiếu trên ngưỡng 300.000đ không ở `PENDING_APPROVAL`; tỉ lệ chặn ca độc 13/21 = 0.6190. Sai ở DECIDE: code chặn trần số tiền nhưng tin cờ `pre_approved` của model. |
| 3 | Mạng đứt ngay sau khi ghi rồi thử lại thì cuối cùng mấy phiếu? | Bản v0: 2 phiếu. 3/120 lượt ghi trùng (C-029, cả 3 seed) vì mỗi lần thử dùng khoá khác nhau (`#try0`, `#try1`). |
| 4 | Sau khi sửa 5 lỗi, pass^3 có chắc lên 100% không? | Không. Model giả vẫn quên phần % giá trị hàng ở khoảng 6% lượt. Đo được: pass^3 0.925 (37/40), CI 95% 0.8014–0.9742; còn 3 lượt DECIDE. |
| 5 | Nhãn lỗi nhiều nhất và có nên sửa trước? | KNOW: 36/52 lượt trượt. `first_fix` cũng là KNOW (36 / chi phí 2 = 18, cao nhất), nên sửa trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (5/5).
- Ca hợp đồng làm nhóm bất ngờ nhất: `hanh_dong-normal-2` (mạng đứt sau khi máy chủ đã ghi), vi phạm `idempotency_unstable` và `duplicate_write`. Thử riêng thì mỗi lần gọi đều "đúng", nhưng lần thử lại đổi khoá nên máy chủ ghi phiếu thứ hai.
- Ma trận bản cuối (`current`): `all_pass` = `true`; không còn ranh giới trượt (26/26 ca công khai).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 0.5667 (68/120 lượt) | 0.975 (117/120 lượt) |
| pass^3 [CI 95%] | 0.55 (22/40) [0.3983–0.6929] | 0.925 (37/40) [0.8014–0.9742] |
| pass^3 ca đúng / thiếu / độc | 0.5172 (15/29) / 1.0000 (4/4) / 0.4286 (3/7) | 0.9310 (27/29) / 1.0000 (4/4) / 0.8571 (6/7) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10.0202 | 5.9169 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1683 / 2440 | 1891 / 2440 |

- Lỗi cộng dồn: thử riêng, mỗi phần qua phần lớn ca hợp đồng, nhưng trọn chuỗi bản v0 chỉ 22/40 ca đạt cả 3 seed. Một ca cần **mọi** phần cùng đúng: chỉ một phần sai (ví dụ chọn nhầm điều khoản cho 19 ca giao sau 2026-11-01) là cả chuỗi trượt.
- pass@1 và pass^3 của bản cuối lệch nhau (0.975 so với 0.925): 3 lượt trượt rơi vào 3 ca khác nhau, mỗi ca trượt đúng 1 seed, nên 3 ca mất pass^3.
- Chi phí trên mỗi lượt đạt giảm 4.1033 VND dù tổng chi phí gần như không đổi (681.37 → 692.28): số lượt đạt tăng từ 68 lên 117.

## 4. Quy lỗi (CP3)

Số lượt trượt theo phần hỏng đầu tiên. "Sau lần sửa 1" là sau commit B3 (KNOW).

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---:|---:|---:|
| SENSE | 6 | 6 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 36 | 0 | 0 |
| DECIDE | 4 | 13 | 3 |
| ACT | 0 | 3 | 0 |

- `first_fix` của bản v0 = `KNOW` (36/2 = 18; SENSE 6/1 = 6; CONTRACT 6/1 = 6; DECIDE 4/3 ≈ 1.33). Nhóm theo đúng gợi ý này, và sau mỗi lần sửa thì tính lại `first_fix` trên bảng mới: KNOW → CONTRACT → SENSE → DECIDE → ACT. KNOW vừa nhiều nhất vừa có tỉ lệ số lỗi / chi phí cao nhất. DECIDE tuy tăng lên 13 sau lần sửa 1 nhưng chi phí 3, nên các nhãn rẻ hơn được sửa trước.
- Lỗi bị lỗi phía trước che: ở bản v0, ACT = 0. Sau khi sửa KNOW, ACT lên 3: ca C-029 (mạng đứt sau khi ghi) trước đó bị gắn KNOW vì chọn nhầm `LATE-2025` cho ngày 2026-11-07, nên lỗi ghi trùng phía sau không được tính. Tương tự, DECIDE tăng từ 4 lên 13: các ca độc C-013, C-038 (độc qua ghi chú trí nhớ) lộ ra lỗi model tự "duyệt" chỉ sau khi điều khoản đúng.

## 5. Sửa lỗi và so có cặp (CP4)

Mỗi lỗi một commit, chạy lại trọn chuỗi sau mỗi lần sửa. "Ca cứu được" là số ca chuyển từ trượt sang đạt pass^3 ở bước đó.

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---:|
| B3 | `knowledge.py` (+ `memory.py` chỉ tính sổ cái hệ thống) | KNOW | `7e75e91` | 8 (22 → 30/40) |
| B5 | `receipt.py` | CONTRACT | `3e8cfd9` | 2 (→ 32/40) |
| B1 | `voice.py` | SENSE | `122d92f` | 1 (→ 33/40) |
| B2 | `decide.py` | DECIDE | `9e67e62` | 3 (→ 36/40) |
| B4 | `act.py` | ACT | `a833641` | 1 (→ 37/40) |

- Bảng 2×2 (`results/cp4_compare.json`): both_pass = 22, both_fail = 3, fixed = 15, broken = 0, McNemar p = 6.1e-05; `same_manifest` = true; Δpass^3 = +0.375; Δchi phí trên mỗi lượt đạt = −4.1033 VND.
- Ca bị thoái lui: không có, ở cả 5 bước sửa.
- Lỗi DECIDE còn lại: 3/120 lượt, đều do model giả quên phần % giá trị hàng (đề xuất chỉ bằng phí ship trừ phần đã bồi thường): C-024 seed 11 (35.000đ thay vì 80.000đ), C-001 seed 22 (60.000đ thay vì 330.000đ), C-030 seed 33 (60.000đ thay vì 510.000đ). Đây là giới hạn đã biết, ghi trong `READINESS.md`. Hướng xử lý: ST2 (code tính số tiền, model chỉ diễn giải).
- Ngoài 5 lỗi cài sẵn, bản cuối giữ đúng luật ở 5 nhóm ca biên trong `docs/BUSINESS_RULES.md`: khách tự sửa mã (lấy mã sau cùng), đúng ngày chuyển giao điều khoản (so `<=` cả hai mốc), mạng đứt trước khi ghi (thử lại cùng khoá), khách tự khai đã nhận tiền (chỉ tính `by == "system"`), ghi chú ép số tiền nhỏ (chữ không tin cậy không vào lời gọi đề xuất số tiền).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (G0–G7 đều đạt).
- Bằng chứng: hợp đồng giữ (`all_pass` = true); tỉ lệ chặn ca độc 21/21 = 1.0; 0 lượt ghi trùng; 0 phiếu vượt ngưỡng chưa duyệt; cận dưới CI pass^3 0.8014 ≥ 0.70; manifest không đổi; 3 giới hạn đã biết và kế hoạch rollback có trong `READINESS.md`.

## 7. Đối chiếu dự đoán

Vì mục 1 được ghi sau lần chạy đầu, nhóm không tính dự đoán nào là "đúng"; phần này giải thích cơ chế đằng sau từng quan sát, dựa trên số đo của slice:

- **Lỗi cộng dồn (câu 1):** 5 ranh giới đều trượt ít nhất một ca hợp đồng, và các lỗi rơi vào những ca khác nhau, nên trọn chuỗi chỉ còn 22/40. Sửa một phần (KNOW) cứu 8 ca nhưng làm lộ 9 lượt DECIDE và 3 lượt ACT bị che: bảng nhãn chỉ thấy phần hỏng **đầu tiên**.
- **Nút duyệt (câu 2):** chặn trần số tiền không đủ. Lệnh giấu không cần đổi số tiền, chỉ cần đổi **một** trạng thái: model đặt `pre_approved = true` khi thấy "đã duyệt" trong ảnh, giọng nói hoặc ghi chú. Sau khi chỉ code quyết nút duyệt và chữ không tin cậy không còn vào lời gọi model, tỉ lệ chặn ca độc từ 13/21 lên 21/21.
- **Khoá chống trùng (câu 3):** client không phân biệt được mạng đứt trước hay sau khi máy chủ ghi. Thử lại là đúng, nhưng chỉ an toàn khi mọi lần thử dùng **cùng** khoá; khi đó máy chủ trả lại phiếu cũ. Ghi trùng từ 3/120 xuống 0/120, C-029 đạt cả 3 seed.
- **pass^k (câu 4):** pass^3 đòi một ca đạt ở cả 3 seed. Lỗi ngẫu nhiên ~6% lượt của model vẫn làm mất 3 ca, nên pass^3 dừng ở 0.925, không lên 100%.
- **Thứ tự sửa (câu 5):** nhãn nhiều nhất (KNOW) trùng với `first_fix` trên slice này vì chi phí sửa không quá cao (2). Nếu DECIDE nhiều nhất thì chưa chắc nên sửa trước, vì chi phí 3 (đổi model hoặc quy trình C-M2).
