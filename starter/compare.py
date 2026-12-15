"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    result = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for case_id in before.keys() & after.keys():
        b, a = bool(before[case_id]), bool(after[case_id])
        if b and a:
            result["both_pass"] += 1
        elif not b and not a:
            result["both_fail"] += 1
        elif not b and a:
            result["fixed"] += 1
        else:
            result["broken"] += 1
    return result


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    discordant = fixed + broken
    if discordant <= 0:
        return 1.0
    tail = sum(comb(discordant, i) for i in range(min(fixed, broken) + 1)) / (2 ** discordant)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    norm = lambda value: str(value).strip()
    frozen = norm(frozen_sha)
    return bool(frozen) and norm(sha_before) == frozen and norm(sha_after) == frozen


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    before_cases = before.get("case_pass_hat_k", {})
    after_cases = after.get("case_pass_hat_k", {})
    paired = paired_table(before_cases, after_cases)
    regressed = sorted(case_id for case_id in before_cases.keys() & after_cases.keys()
                       if before_cases[case_id] and not after_cases[case_id])
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6),
        "delta_pass_hat_k": round(float(after.get("pass_hat_k", 0.0)) -
                                   float(before.get("pass_hat_k", 0.0)), 4),
        "delta_cost_per_solved_vnd": round(float(after.get("cost_per_solved_vnd", 0.0)) -
                                           float(before.get("cost_per_solved_vnd", 0.0)), 4),
        "regressed_cases": regressed,
    }
