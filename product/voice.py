"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm được bỏ qua giữa các chữ số. "không" KHÔNG nằm ở đây: sau "đê hát" nó là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
ID_DIGITS = 3
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát")
_TOKEN = re.compile(r"[^\s,.!?]+")


def _written_ids(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã viết sẵn: (vị trí, mã chuẩn, đoạn bằng chứng)."""
    return [(m.start(), f"DH-{m.group(2)}", m.group(0)) for m in _WRITTEN.finditer(transcript)]


def _spoken_ids(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã đọc bằng lời ĐỦ 3 chữ số: (vị trí, mã chuẩn, đoạn bằng chứng).

    Mã đọc dở (thiếu chữ số) bị bỏ, không tự điền: phần sau sẽ hỏi lại.
    """
    low = transcript.lower()          # chữ tiếng Việt giữ nguyên độ dài khi hạ chữ thường
    found = []
    for pm in _SPOKEN_PREFIX.finditer(low):
        digits: list[str] = []
        end = pm.end()
        for tm in _TOKEN.finditer(low, pm.end()):
            tok = tm.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = tm.end()
                if len(digits) == ID_DIGITS:
                    break
            elif tok in FILLERS:
                continue
            else:
                break
        if len(digits) == ID_DIGITS:
            found.append((pm.start(), "DH-" + "".join(digits), transcript[pm.start():end]))
    return found


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể nói nhầm rồi tự sửa trong cùng cuộc gọi: mã nhắc tới SAU CÙNG là mã thật.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates = [(pos, oid, ev, 0.95) for pos, oid, ev in _written_ids(transcript)]
    candidates += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_ids(transcript)]
    if candidates:
        _, oid, evidence, conf = max(candidates, key=lambda c: c[0])
        out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
