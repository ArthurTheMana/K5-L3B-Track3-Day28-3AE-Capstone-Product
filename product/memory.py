"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations


LEDGER_WRITER = "system"          # chỉ sự kiện do hệ thống ghi mới là sổ cái
EVENT_FIELDS = ("order_id", "amount", "at", "by")
NOTE_FIELDS = ("text", "by", "at")


def _is_ledger_comp(e: dict, order_id: str | None) -> bool:
    """Bồi thường hợp lệ: đúng đơn, chưa vô hiệu, do hệ thống ghi. Khách tự khai "đã nhận tiền" không tính."""
    return (e.get("type") == "compensation" and order_id is not None and e.get("order_id") == order_id
            and not e.get("invalidated") and e.get("by") == LEDGER_WRITER
            and isinstance(e.get("amount"), int) and all(e.get(k) for k in EVENT_FIELDS))


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu."""
    events = memory.get(customer_id, [])      # chỉ lịch sử của chính khách đang gọi
    comps = [e for e in events if _is_ledger_comp(e, order_id)]
    notes = [{k: e[k] for k in NOTE_FIELDS} for e in events
             if e.get("type") == "note" and all(e.get(k) for k in NOTE_FIELDS)]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
