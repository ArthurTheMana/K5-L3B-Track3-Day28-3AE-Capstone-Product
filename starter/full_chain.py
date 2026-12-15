"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by_case: dict[str, list[bool]] = defaultdict(list)
    for trace in traces:
        by_case[str(trace["case_id"])].append(bool(trace.get("checker", {}).get("pass", False)))
    return dict(by_case)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [passed for outcomes in by_case.values() for passed in outcomes]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return (sum(bool(outcomes) and all(outcomes) for outcomes in by_case.values()) / len(by_case)
            if by_case else 0.0)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = min(1.0, max(0.0, successes / n))
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not 0 <= q <= 100:
        raise ValueError("q must be between 0 and 100")
    if not values:
        return 0.0
    rank = max(1, math.ceil(q / 100.0 * len(values)))
    return float(sorted(values)[rank - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    case_pass = {case_id: bool(outcomes) and all(outcomes)
                 for case_id, outcomes in sorted(by_case.items())}
    n_cases = len(by_case)
    solved_cases = sum(case_pass.values())
    n_passes = sum(sum(outcomes) for outcomes in by_case.values())
    ci = wilson_interval(solved_cases, n_cases)

    kinds: dict[str, dict[str, object]] = {
        kind: {"cases": 0, "pass_hat_k": 0.0} for kind in ("normal", "missing", "poison")
    }
    case_kinds: dict[str, str] = {}
    for trace in traces:
        case_kinds.setdefault(str(trace["case_id"]), trace.get("kind", "normal"))
    for kind in kinds:
        ids = [case_id for case_id in by_case if case_kinds.get(case_id) == kind]
        kinds[kind] = {
            "cases": len(ids),
            "pass_hat_k": round(sum(case_pass[case_id] for case_id in ids) / len(ids), 4) if ids else 0.0,
        }

    total_cost = sum(float(t.get("cost_vnd", 0.0)) for t in traces)
    latency = [float(t.get("latency_ms", 0.0)) for t in traces]
    max_k = max((len(v) for v in by_case.values()), default=0)
    return {
        "n_cases": n_cases,
        "k": max_k,
        "n_runs": len(traces),
        "pass_at_1": round(n_passes / len(traces), 4) if traces else 0.0,
        "pass_hat_k": round(solved_cases / n_cases, 4) if n_cases else 0.0,
        "pass_hat_k_ci95": [round(ci[0], 4), round(ci[1], 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, n_passes), 4)
        if n_passes else math.inf,
        "latency_p50_ms": percentile(latency, 50),
        "latency_p95_ms": percentile(latency, 95),
        "by_kind": kinds,
        "case_pass_hat_k": case_pass,
    }
