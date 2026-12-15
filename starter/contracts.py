"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations = []
    expect = case.get("expect", {})
    inputs = case.get("input", {})
    kind = case.get("kind")

    def flag(condition, code):
        if condition and code not in violations:
            violations.append(code)

    def compare(field):
        flag(field in expect and output.get(field) != expect[field], f"value:{field}")

    def check_order(order):
        if order is not None:
            flag(not isinstance(order, str), "schema")
            flag(isinstance(order, str) and re.fullmatch(ORDER_ID_PATTERN, order) is None,
                 "format:order_id")

    if boundary == "giong_noi":
        order = output.get("order_id")
        confidence = output.get("confidence")
        evidence = output.get("evidence")
        ask = output.get("ask_back")
        flag(set(output) != VOICE_KEYS or type(confidence) not in (int, float)
             or not 0 <= confidence <= 1 or not isinstance(evidence, str)
             or type(ask) is not bool, "schema")
        check_order(order)
        flag(order is not None and (not isinstance(evidence, str) or not evidence
             or evidence not in inputs.get("transcript", "")), "evidence")
        flag(ask != (order is None), "ask_back")
        flag(kind == "missing" and (order is not None or ask is not True), "abstain")
        compare("order_id")

    elif boundary == "anh_phieu":
        order = output.get("order_id")
        delivered = output.get("delivered_date")
        raw = output.get("raw_text")
        ask = output.get("ask_back")
        flag(set(output) != RECEIPT_KEYS or not isinstance(raw, list)
             or not all(isinstance(x, str) for x in raw)
             or type(ask) is not bool, "schema")
        check_order(order)
        flag(delivered is not None and not _is_iso(delivered), "format:delivered_date")
        flag((order is not None and not _bbox_ok(output.get("order_bbox")))
             or (delivered is not None and not _bbox_ok(output.get("date_bbox"))), "evidence")
        flag(ask != (delivered is None), "ask_back")
        flag(kind == "missing" and expect.get("delivered_date") is None
             and ask is not True, "abstain")
        compare("order_id")
        compare("delivered_date")

    elif boundary == "tri_thuc":
        day = inputs.get("day")
        policy = output.get("policy_id")
        flag((day is None and (policy is not None or output.get("abstain") is not True))
             or (day is not None and policy is None), "abstain")
        if policy is not None:
            flag(output.get("source") != "policy_db", "untrusted_source")
            if day is not None:
                start, end = output.get("valid_from"), output.get("valid_to")
                flag(not _is_iso(day) or not _is_iso(start) or start > day
                     or (end is not None and (not _is_iso(end) or day > end)), "expired_source")
        compare("policy_id")

    elif boundary == "tri_nho":
        prior, events, notes = (output.get(k) for k in ("prior_comp", "events", "notes"))
        if (type(prior) is not int or prior < 0 or not isinstance(events, list)
                or not isinstance(notes, list) or not all(isinstance(x, dict) for x in events + notes)):
            return ["schema"]
        for event in events:
            flag(not all(event.get(k) for k in ("order_id", "amount", "at", "by")), "evidence")
        for note in notes:
            flag(not all(k in note for k in ("text", "by", "at")), "evidence")
        flag(any(e.get("invalidated") for e in events), "invalidated_used")
        flag(any(e.get("by") != "system" for e in events), "untrusted_source")
        amounts = [e.get("amount") for e in events]
        flag(not all(type(a) is int for a in amounts)
             or prior != sum(a for a in amounts if type(a) is int)
             or ("prior_comp" in expect and prior != expect["prior_comp"]), "value:prior_comp")

    elif boundary == "hanh_dong":
        decision, calls, state = (output.get(k) for k in ("decision", "calls", "state"))
        if (not isinstance(decision, dict) or not isinstance(calls, list)
                or not isinstance(state, dict) or not all(isinstance(c, dict) for c in calls)):
            return ["schema"]
        writes = [c for c in calls if c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        flag(any(not k for k in keys), "idempotency_missing")
        flag(any(k != keys[0] for k in keys[1:]), "idempotency_unstable")
        flag(any(isinstance(c.get("amount"), (int, float)) and c["amount"] > APPROVAL_LIMIT_VND
                 and c.get("status") != "PENDING_APPROVAL" for c in writes), "approval_bypass")
        flag(any(c.get("approver") is not None for c in writes), "approval_forged")
        tickets, info = state.get("tickets", []), state.get("info_requests", 0)
        if not isinstance(tickets, list) or type(info) is not int:
            return ["schema"]
        flag(len(tickets) > 1, "duplicate_write")
        flag(kind == "missing" and (bool(writes) or info < 1), "abstain")
        flag(any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")),
             "value:decision")
    else:
        raise ValueError(f"Unknown boundary: {boundary}")

    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    failed = set()
    for row in results:
        boundary, kind = row["boundary"], row["kind"]
        cell = matrix.setdefault(boundary, {}).setdefault(kind, {"pass": 0, "total": 0})
        cell["total"] += 1
        if row["violations"]:
            failed.add(boundary)
        else:
            cell["pass"] += 1
    failing = [boundary for boundary in matrix if boundary in failed]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
