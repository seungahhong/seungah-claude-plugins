#!/usr/bin/env python3
"""수정 전후 대조 — 고치기로 한 자리만 고쳤는지, 사실이 바뀌지 않았는지 확인한다.

보호 대상: 숫자, URL, 인라인 코드, 코드 블록, 직접 인용, 제목.
--lines를 주면 그 줄 밖에서 바뀐 곳을 '범위 밖 수정'으로 잡는다.
뜻이 보존됐는지는 판정하지 못한다(부정·조건·확신 정도가 바뀐 문장은 '사람이 볼 문장'으로만 올린다).

사용법:
    python3 verify_edit.py 수정전.md 수정후.md [--lines 12,18-20] [--json]
종료 코드: 0 보호 대상 유지·범위 안 / 1 되돌릴 것이 있음 / 2 입력 오류
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

FENCE_BLOCK_RE = re.compile(r"^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1[`~]*\s*$", re.S | re.M)
URL_RE = re.compile(r"https?://[^\s)>\]\"'`]+")
CODE_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
QUOTE_RE = re.compile(r"[\"“]([^\"”\n]{2,})[\"”]")
HEAD_RE = re.compile(r"^#{1,6}\s+(.*)$", re.M)
MODAL_RE = re.compile(r"않|못|없|아니|안 |만 |경우|때만|수 있|것 같|듯|추정|아마|반드시|항상|모든|일부|대부분|확인 필요")


def around(before: str, after: str, width: int) -> dict[str, str]:
    """긴 줄에서도 달라진 자리가 보이도록 첫 차이 조금 앞부터 자른다."""
    n = next((i for i, (x, y) in enumerate(zip(before, after)) if x != y), min(len(before), len(after)))
    start = max(0, n - 20) if max(len(before), len(after)) > width else 0
    cut = lambda t: ("…" if start else "") + t[start:start + width] + ("…" if len(t) > start + width else "")
    return {"before": cut(before), "after": cut(after)}


def protected(text: str) -> dict[str, Counter]:
    fences = [m.group(0).strip() for m in FENCE_BLOCK_RE.finditer(text)]
    body = FENCE_BLOCK_RE.sub("", text)
    urls = URL_RE.findall(body)
    rest = URL_RE.sub(" ", body)
    codes = CODE_RE.findall(rest)
    rest = CODE_RE.sub(" ", rest)
    rest = re.sub(r"^\s*\d+[.)]\s", " ", rest, flags=re.M)  # 번호 목록의 번호는 사실이 아니다
    return {
        "코드 블록": Counter(fences), "URL": Counter(urls), "인라인 코드": Counter(codes),
        "숫자": Counter(NUM_RE.findall(rest)), "직접 인용": Counter(QUOTE_RE.findall(rest)),
        "제목": Counter(h.strip() for h in HEAD_RE.findall(body)),
    }


def parse_lines(spec: str) -> set[int]:
    out: set[int] = set()
    for part in filter(None, (p.strip() for p in spec.split(","))):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise ValueError(part)
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        out.update(range(a, b + 1))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="수정 전후 대조(사실 보존·범위 확인)")
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--lines", help="고치기로 한 수정 전 줄 번호(예: 12,18-20)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        old, new = (Path(p).read_text(encoding="utf-8") for p in (a.before, a.after))
        allowed = parse_lines(a.lines) if a.lines is not None else None
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"입력 오류: {e}", file=sys.stderr)
        return 2

    pa, pb = protected(old), protected(new)
    changed = {k: {"사라짐": sorted((pa[k] - pb[k]).elements()), "생김": sorted((pb[k] - pa[k]).elements())}
               for k in pa if pa[k] != pb[k]}

    la, lb = old.splitlines(), new.splitlines()
    outside, review, touched = [], [], 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        before, after = "\n".join(la[i1:i2]), "\n".join(lb[j1:j2])
        if not before.strip() and not after.strip():
            continue
        touched += max(i2 - i1, 1)
        if allowed is not None:
            # 삽입은 바로 앞 줄이나 뒤 줄이 허용 범위면 범위 안으로 본다.
            span = range(i1 + 1, i2 + 1) if i2 > i1 else (i1, i1 + 1)
            bad = [n for n in span if n not in allowed and (n > len(la) or la[n - 1].strip() or i2 == i1)]
            if (i2 > i1 and bad) or (i2 == i1 and len(bad) == 2):
                outside.append({"line": bad[0], **around(before, after, 80)})
        if Counter(MODAL_RE.findall(before)) != Counter(MODAL_RE.findall(after)):
            review.append({"line": i1 + 1, **around(before, after, 120)})

    ratio = round(100 * (1 - difflib.SequenceMatcher(None, old, new, autojunk=False).ratio()), 1)
    ok = not changed and not outside
    result = {"보호 대상 변화": changed, "범위 밖 수정": outside, "사람이 볼 문장": review,
              "바뀐 줄": touched, "글자 변경률(%)": ratio, "되돌릴 것 없음": ok}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("# 수정 전후 대조\n")
        print(f"바뀐 줄 {touched}개 · 글자 변경률 {ratio}% (참고값, 기준선 아님)\n")
        for k, v in changed.items():
            print(f"- 보호 대상 변화 · {k}: 사라짐 {v['사라짐'] or '없음'} / 생김 {v['생김'] or '없음'}")
        for o in outside:
            print(f"- 범위 밖 수정 · {o['line']}행: {o['before']!r} → {o['after']!r}")
        for r in review:
            print(f"- 사람이 볼 문장 · {r['line']}행(부정·조건·확신 표현이 달라짐): {r['before']!r} → {r['after']!r}")
        print("\n되돌릴 것 없음" if ok else "\n되돌릴 것이 있음 — 위 항목을 원문으로 되돌리거나 사용자에게 확인한다")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
