# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: 3AE
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): 3AE

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Phạm Lê Chuẩn | 202603784 | P2 + P5 | CP2 đo lường, CP4 so cặp, CP5 readiness, CP6 hồ sơ và demo |
| Nguyễn Tài Minh Huy | 202603828 | P1 + P3 | CP1 hợp đồng, CP3 quy lỗi |
| Ngô Chí Vĩnh | 202603724 | P4 | CP4 sửa sản phẩm B1–B5 |

> MSHV đầy đủ do nhóm cung cấp lần lượt là `2A202603784`, `2A202603828`, `2A202603724`. Theo yêu cầu của bài, cột MSHV ở trên ghi phần chữ số để `run.py` tìm đúng tệp cá nhân.

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
