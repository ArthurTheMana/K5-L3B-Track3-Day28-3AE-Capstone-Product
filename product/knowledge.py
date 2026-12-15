"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date

TRUSTED_SOURCE = "policy_db"


def _iso(day) -> str | None:
    """Chỉ nhận ngày ISO hợp lệ: so mốc bằng chuỗi chỉ đúng khi cả hai phía cùng dạng YYYY-MM-DD."""
    try:
        return date.fromisoformat(day).isoformat() if isinstance(day, str) and len(day) == 10 else None
    except ValueError:
        return None


def in_force(policy: dict, day: str) -> bool:
    """Có hiệu lực ở ngày `day`: cần CẢ HAI mốc, tính cả ngày đầu và ngày cuối (B3)."""
    return policy["valid_from"] <= day and (policy.get("valid_to") is None or day <= policy["valid_to"])


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    iso = _iso(day)
    if iso is None:
        return {"policy_id": None, "abstain": True, "reason": f"ngày giao không đúng dạng ISO: {day!r}"}
    for p in policies:
        if p.get("source") != TRUSTED_SOURCE:
            continue
        if in_force(p, iso):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
