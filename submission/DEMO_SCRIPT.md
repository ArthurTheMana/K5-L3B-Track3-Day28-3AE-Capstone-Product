# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng dự kiến: **6 phút**. Đây là kịch bản diễn tập; cổng hiện `HOLD`, nên chưa dùng để tuyên bố sản phẩm sẵn sàng.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---:|---|---|
| 1 | Nêu vấn đề người dùng cần tra cứu bồi thường giao trễ | 1 phút | Ca C-002 trong slice | Phạm Lê Chuẩn |
| 2 | Chạy trọn chuỗi live, chỉ ra phiếu và trạng thái cuối | 2 phút | C-002, trace seed 11; ca đạt cả 3 seed | Phạm Lê Chuẩn |
| 3 | Minh hoạ ca độc bị dừng an toàn | 1 phút | C-006, trace seed 11; hiện trạng thái cuối không ghi phiếu | Phạm Lê Chuẩn |
| 4 | Trình bày pass^3, CI 95%, số seed và manifest | 1 phút | `results/cp2_chain.json`: 22/40, CI 0.3983–0.6929, 120 lượt | Phạm Lê Chuẩn |
| 5 | Nêu giới hạn, HOLD và cách rollback | 1 phút | `submission/READINESS.md` | Phạm Lê Chuẩn |

**Giới hạn nhịp 3:** slice hiện chưa có trace poison nào tạo phiếu `PENDING_APPROVAL`; C-006 dừng bằng cách không ghi phiếu. Không trình bày ca này như bằng chứng nút duyệt đã hoạt động. Thay bằng ca poison có phiếu chờ duyệt sau khi P4 sửa B2 và chạy lại `all`.

## Lệnh chạy live

```bash
python -X utf8 run.py all
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed = 120 lượt; CI pass^3 tính trên 40 ca, không phải 120 lượt độc lập. |
| Mạng đứt lúc ghi phiếu thì sao? | Chỉ kết luận trong phạm vi harness; trace mạng đứt được kiểm tra bằng trạng thái cuối và khóa idempotency. Số lượt ghi trùng hiện là 3, nên chưa đạt. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Quy tắc yêu cầu trên 300.000 VND phải `PENDING_APPROVAL`; hiện 8 phiếu vi phạm và tỉ lệ chặn poison 13/21, nên chưa tuyên bố an toàn. |
| Bản mới tệ hơn thì quay lại thế nào? | Nếu `broken > fixed` và McNemar p < 0,05, cổng trả `ROLLBACK`; P4 hoàn tác commit gây hồi quy theo READINESS. Hiện fixed=0, broken=0, p=1.0. |

## Video dự phòng

Chưa quay. Sau khi P4 sửa B2, quay nhịp 2 và nhịp 3 với trace thật rồi dán link nội bộ; video tổng thời lượng không quá 6 phút.
