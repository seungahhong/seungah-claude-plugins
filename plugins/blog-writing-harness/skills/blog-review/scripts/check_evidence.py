#!/usr/bin/env python3
"""근거 앵커·문구 검사 — 문서가 인용하는 E·X번호가 evidence.md에 있는지, 이 하네스가 금지한 주장을 스스로 하지 않는지 본다.

정규식 휴리스틱이라 통과가 위반 없음의 증명은 아니다.
사용법: python3 check_evidence.py [플러그인 루트]
종료 코드: 0 통과 / 1 실패
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

GRADES = ("[3표]", "[대조]", "[추출]", "[초록]", "[실무]", "[원자료]")
BANNED = [
    ("효과 약속(X6)", r"\d+\s*%[^\n]{0,10}(?:좋아집|향상됩|개선됩|자연스러워집)"),
    ("AI 판정·점수", r"AI\s*(?:확률|점수)\s*[:=]?\s*\d|자연스러움 점수\s*[:=]?\s*\d"),
    ("탐지기 통과 약속(X7)", r"탐지기(?:를|에)\s*(?:통과합니다|걸리지 않습니다|안 걸립니다)"),
]
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
    ev_path = root / "skills/blog-review/references/evidence.md"
    if not ev_path.is_file():
        print(f"FAIL: evidence.md가 없다 ({ev_path})")
        return 1
    ev = ev_path.read_text(encoding="utf-8")
    entries = re.findall(r"^\*\*(E\d+) `(\[[^\]]+\])`", ev, re.M)
    heads = re.findall(r"^\*\*(E\d+)\b", ev, re.M)
    es, xs = {e for e, _ in entries}, set(re.findall(r"^\| (X\d+) \|", ev, re.M))
    fails = [f"evidence.md: {h}에 확인 수준 표시가 없다" for h in heads if h not in es]
    fails += [f"evidence.md: {e}의 확인 수준 {g}은 정의되지 않았다" for e, g in entries if g not in GRADES]
    fails += [f"evidence.md: {h}가 중복됐다" for h in {h for h in heads if heads.count(h) > 1}]
    if not es or not xs:
        fails.append("evidence.md: E번호나 X번호를 읽지 못했다")

    n = 0
    for p in sorted(root.rglob("*.md")) + sorted(root.glob(".claude-plugin/*.json")) + sorted(root.glob("evals/*.json")):
        text, rel, n = p.read_text(encoding="utf-8"), p.relative_to(root), n + 1
        for a, b in re.findall(r"(?<![A-Za-z0-9])(E\d+)~(E\d+)", text):
            lo, hi = int(a[1:]), int(b[1:])
            fails += [f"{rel}: 정의되지 않은 {a}~{b}의 E{i}" for i in range(lo, hi + 1) if f"E{i}" not in es]
        for kind, known in (("E", es), ("X", xs)):
            for c in sorted(set(re.findall(rf"(?<![A-Za-z0-9]){kind}\d+(?![A-Za-z0-9])", text))):
                if c not in known:
                    fails.append(f"{rel}: 정의되지 않은 번호 {c}")
        for label, rx in BANNED:
            fails += [f"{rel}:{text[:m.start()].count(chr(10)) + 1}: {label} — {m.group(0)!r}" for m in re.finditer(rx, text)]
        if p.suffix == ".md":
            body = re.sub(r"```.*?```", "", text, flags=re.S)
            fails += [f"{rel}: 깨진 상대 링크 {h}" for h in LINK_RE.findall(body)
                      if not re.match(r"[a-z]+:", h) and not (p.parent / h).exists()]

    print(f"문서 {n}개 · E {len(es)}개 · X {len(xs)}개")
    for f in fails:
        print("  -", f)
    print("FAIL" if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
