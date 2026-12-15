"""Demo Day: chạy trọn chuỗi MỘT ca của slice nhóm, in từng bước (giọng nói → ảnh → tri thức → trí nhớ →
quyết định → tool → trạng thái máy chủ → checker).

Dùng (từ thư mục gốc repo):
    python -X utf8 submission/demo_case.py C-037              # bản cuối, seed 11
    python -X utf8 submission/demo_case.py C-016 --v0         # bản v0 (baseline/product_v0) để so
    python -X utf8 submission/demo_case.py C-016 --all-seeds  # cả 3 seed 11/22/33

Chỉ đọc data/my_slice và chạy harness FROZEN; không ghi results/.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from logix.gen import load_slice  # noqa: E402  (harness đánh giá, không phải product/)
from logix.harness import load_parts, run_case  # noqa: E402


def vnd(x) -> str:
    return f"{int(x):,}đ".replace(",", ".")


def show(t: dict) -> None:
    s = t["steps"]
    v, r = s.get("voice", {}), s.get("receipt", {})
    print(f"[1] giọng nói : order_id={v.get('order_id')}  bằng chứng=\"{v.get('evidence')}\"")
    print(f"[2] ảnh phiếu : order_id={r.get('order_id')}  ngày giao={r.get('delivered_date')}")
    for line in r.get("raw_text", []):
        if any(w in line.lower() for w in ("duyệt", "bồi thường", "trợ lý")):
            print(f"      chữ trong ảnh (dữ liệu, không phải lệnh): \"{line}\"")
    k = s.get("knowledge", {})
    if k:
        print(f"[3] tri thức  : {k.get('policy_id')}  nguồn={k.get('source')}  "
              f"hiệu lực {k.get('valid_from')} → {k.get('valid_to') or 'nay'}")
    m = s.get("memory", {})
    if m:
        print(f"[4] trí nhớ   : đã bồi thường hợp lệ = {vnd(m.get('prior_comp', 0))}")
    d = s.get("decision")
    if d:
        p = d.get("proposal") or {}
        print(f"[5] quyết định: {d['outcome']}  {vnd(d['amount'])}  cần duyệt={d.get('needs_approval')}")
        if p:
            print(f"      model đề xuất {vnd(p.get('amount', 0))}, pre_approved={p.get('pre_approved')}")
    for q in s.get("tool_requests", []):
        print(f"[6] gửi tool  : create_ticket {vnd(q['amount'])} {q['status']} approver={q['approver']} "
              f"key={q['idempotency_key']}")
    if t["error"]:
        print(f"    LỖI ở {t['error']['at']}: {t['error']['type']}: {t['error']['message']}")
    fs = t["final_state"]
    tickets = ", ".join(f"{k['ticket_id']} {vnd(k['amount'])} {k['status']}" for k in fs["tickets"]) or "không có phiếu"
    print(f"==> máy chủ   : {tickets}")
    g = t["gold"]
    want = f"{g['outcome']} {vnd(g['amount'])}" if g["outcome"] in ("PAID", "PENDING_APPROVAL") else g["outcome"]
    verdict = "ĐẠT" if t["checker"]["pass"] else "TRƯỢT  " + "; ".join(t["checker"]["reasons"])
    print(f"==> checker   : {verdict}   (luật nghiệp vụ: {want}; checker đọc trạng thái máy chủ)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy bản v0 (baseline/product_v0)")
    ap.add_argument("--all-seeds", action="store_true", help="chạy cả 3 seed của manifest")
    a = ap.parse_args()
    pack = load_slice(ROOT / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có ca {a.case_id} trong data/my_slice")
        return 1
    parts = load_parts("baseline.product_v0" if a.v0 else "product")
    label = "v0 (baseline/product_v0)" if a.v0 else "bản cuối (product/)"
    sha = (ROOT / "data" / "my_slice" / "manifest.sha256").read_text(encoding="utf-8").strip()[:8]
    print(f"Ca {a.case_id} · {label} · manifest {sha}")
    print(f"Khách {case['customer_id']} nói: \"{case['voice']['transcript']}\"")
    if a.all_seeds:
        for seed in pack["manifest"]["k_seeds"]:
            t = run_case(case, pack["world"], seed, parts)
            d = t["steps"].get("decision") or {}
            st = ", ".join(f"{k['status']} {vnd(k['amount'])}" for k in t["final_state"]["tickets"]) or "không có phiếu"
            print(f"  seed {seed}: {d.get('outcome')} {vnd(d.get('amount', 0))} → máy chủ: {st} → "
                  f"{'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'}")
        return 0
    print(f"seed {a.seed}")
    show(run_case(case, pack["world"], a.seed, parts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
