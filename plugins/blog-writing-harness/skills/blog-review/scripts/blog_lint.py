#!/usr/bin/env python3
"""한국어 기술 블로그(마크다운) 결정론 센서.

세 가지를 낸다.
  1) 결함 후보(defects) — 최소 품질 18개 항목 중 기계가 볼 수 있는 것(M번호 = min-check-18.md)
  2) 문체 신호(signals) — 셀 수 있는 표면 특징의 개수와 위치(S번호 = ai-tells.md)
  3) 기준선 대조 — --baseline으로 준 필자의 예전 글과 나란히 놓은 값

내지 않는 것: "AI가 썼다"는 판정, AI 확률, 점수, 통과/실패. 신호는 사람이 볼 자리를 좁혀 줄 뿐이다.
형태소 분석기를 쓰지 않는 정규식 휴리스틱이라 오탐과 미탐이 있다. 네트워크에 접속하지 않는다.

사용법:
    python3 blog_lint.py 글.md [--json] [--baseline 예전글1.md 예전글2.md ...]
    python3 blog_lint.py --profile 예전글1.md 예전글2.md ... --json > baseline.json   # 기준선 저장
    python3 blog_lint.py 글.md --baseline baseline.json
종료 코드: 0 실행됨(결함 유무와 무관) / 2 입력 오류
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

# ── 마크다운 분해 ────────────────────────────────────────────────

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*([^\s`]*)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
TABLE_RE = re.compile(r"^\s*\|.*\|\s*$")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]*)(?:\s+\"[^\"]*\")?\)")
URL_RE = re.compile(r"https?://[^\s)>\]\"'`]+")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]")


class Doc:
    """줄 번호를 보존한 채 본문·목록·제목·코드를 나눈 문서."""

    def __init__(self, text: str):
        self.lines = text.splitlines()
        self.prose: list[tuple[int, str]] = []
        self.lists: list[tuple[int, str]] = []
        self.headings: list[tuple[int, int, str]] = []
        self.fences: list[dict] = []
        self.visible: list[tuple[int, str]] = []  # 코드 블록·주석·frontmatter를 뺀 모든 줄
        self.title: str | None = None
        self.unclosed_fence: int | None = None
        self._parse()

    def _parse(self) -> None:
        i, n = 0, len(self.lines)
        if n and self.lines[0].strip() == "---":
            for j in range(1, n):
                if self.lines[j].strip() in ("---", "..."):
                    for k in range(1, j):
                        m = re.match(r"title\s*:\s*(.+)", self.lines[k])
                        if m and m.group(1).strip().strip("\"'"):
                            self.title = m.group(1).strip().strip("\"'")
                    i = j + 1
                    break
        fence: dict | None = None
        in_comment = False
        for idx in range(i, n):
            line, no = self.lines[idx], idx + 1
            m = FENCE_RE.match(line)
            if fence:
                if m and m.group(1)[0] == fence["mark"][0] and len(m.group(1)) >= len(fence["mark"]) and not m.group(2):
                    self.fences.append(fence)
                    fence = None
                else:
                    fence["body"].append((no, line))
                continue
            if m and not in_comment:
                fence = {"line": no, "mark": m.group(1), "lang": m.group(2), "body": []}
                continue
            kept = ""
            rest = line
            while rest:
                if in_comment:
                    end = rest.find("-->")
                    if end == -1:
                        rest = ""
                    else:
                        rest, in_comment = rest[end + 3:], False
                else:
                    start = rest.find("<!--")
                    if start == -1:
                        kept, rest = kept + rest, ""
                    else:
                        kept, rest, in_comment = kept + rest[:start], rest[start + 4:], True
            if not kept.strip():
                continue
            self.visible.append((no, kept))
            h = HEADING_RE.match(kept)
            if h:
                self.headings.append((no, len(h.group(1)), h.group(2)))
                if len(h.group(1)) == 1 and h.group(2) and not self.title:
                    self.title = h.group(2)
                continue
            if TABLE_RE.match(kept) or re.match(r"^\s*([-*_]\s*){3,}$", kept):
                continue
            li = LIST_RE.match(kept)
            if li:
                self.lists.append((no, li.group(1)))
            elif not kept.lstrip().startswith(">"):
                self.prose.append((no, kept.strip()))
        if fence:
            self.unclosed_fence = fence["line"]
            self.fences.append(fence)


def strip_inline(s: str) -> str:
    """문장 분석용 — 인라인 코드·링크·URL을 한 낱말로 바꾸고 강조 표시를 지운다."""
    s = INLINE_CODE_RE.sub("코드", s)
    s = LINK_RE.sub(lambda m: "" if m.group(1) else m.group(2), s)
    s = URL_RE.sub("링크", s)
    return re.sub(r"(\*\*|__|\*|~~)", "", s)


SENT_SPLIT_RE = re.compile(r"(?<=[가-힣\)\"'”’][.!?])\s+|(?<=[.!?…])\s+(?=[가-힣A-Z\"“'])")


def sentences(doc: Doc) -> list[tuple[int, str]]:
    """(줄 번호, 문장). 이어진 본문 줄은 한 문단으로 묶고, 문장이 시작하는 줄을 붙인다."""
    out: list[tuple[int, str]] = []
    blocks: list[list[tuple[int, str]]] = []
    for no, t in doc.prose:
        if blocks and blocks[-1][-1][0] == no - 1:
            blocks[-1].append((no, t))
        else:
            blocks.append([(no, t)])
    for block in blocks:
        text, starts = "", []
        for no, t in block:
            t = strip_inline(t).strip()
            if text:
                text += " "
            starts.append((len(text), no))
            text += t
        pos = 0
        for part in SENT_SPLIT_RE.split(text):
            at = text.find(part, pos)
            pos = at + len(part)
            if len(re.findall(r"[가-힣]", part)) >= 2:
                line = max((s for s in starts if s[0] <= at), default=starts[0])[1]
                out.append((line, part.strip()))
    return out


# ── 문체 신호 ────────────────────────────────────────────────────

# 연결어미 뒤 쉼표(E11). 분석기가 없어 명사와 겹치기 쉬운 '자,'·'면,' 단독은 뺐다.
CONN_COMMA_RE = re.compile(
    r"[가-힣]*(?:하고|되고|지고|이고|있고|없고|않고|했고|됐고|으며|하며|되며|이며|면서|지만|는데|은데|인데|한데|"
    r"해서|아서|어서|여서|니까|므로|으면|하면|되면|라면|도록|거나|려고),")
FORMAL_MARKERS = ["또한", "따라서", "나아가", "더불어", "아울러", "결론적으로", "궁극적으로", "이처럼", "이와 같이",
                  "이를 통해", "뿐만 아니라", "반면", "한편", "이에 따라", "요약하자면", "종합하면", "마지막으로"]
FORMAL_RE = re.compile(r"^(" + "|".join(map(re.escape, FORMAL_MARKERS)) + r")(?=[\s,])")

# 하네스가 정한 상투구 목록(HARNESS). 실측 빈도로 검증된 목록이 아니다 — 문맥상 맞으면 둔다.
STOCK = [
    ("과장·평가어", r"혁신적인|획기적인|강력한 (?:도구|기능|무기|해결책)|게임 ?체인저|필수불가결|완벽한 (?:해결책|솔루션|조합)|새로운 지평"),
    ("빈 강조", r"시사하는 바가|주목할 만(?:한|하)|과언이 아니|중요한 역할을|핵심적인 역할|매우 중요합니다|간과해서는 안"),
    ("대조 틀", r"단순(?:한|히) [^.!?\n]{1,30}(?:이|가) 아니라|단순(?:한|히) [^.!?\n]{1,30}(?:을|를) 넘어|[^\s]+(?:뿐만|뿐) 아니라"),
    ("안내 문구", r"(?:살펴|알아|파헤쳐)보(?:겠습니다|도록 하겠습니다|려고 합니다)|지금부터 |자, (?:이제|그럼)"),
    ("맺음 틀", r"도움이 되(?:길|셨길|었으면|기를) 바랍|긴 글 읽어|마치며|마무리하며|여정(?:을|이었|은)"),
    ("번역 투", r"에 있어서|로 인해|에 의해 |을 가지고 있|를 가지고 있|가능하게 (?:합니다|해 ?줍니다|한다)|할 수 있도록 (?:해 ?줍니다|합니다)"),
]
STOCK_RE = [(k, re.compile(p)) for k, p in STOCK]

REGISTER_RE = [
    ("합니다체", re.compile(r"(?:습니다|[가-힣]니다|습니까|[가-힣]니까|십시오)$")),
    ("해요체", re.compile(r"(?:요|죠)$")),
    ("한다체", re.compile(r"(?:다|까|자|라)$")),
]


def ending(sentence: str) -> str:
    return re.sub(r"[^가-힣]+$", "", sentence)


def tail(sentence: str) -> str:
    """끝맺음 비교 단위. '습니다'는 합니다체 과거형이면 늘 겹치므로 앞 글자까지 본다(했습니다·됐습니다)."""
    e = ending(sentence)
    return e[-4:] if e.endswith("습니다") else e[-3:]


def register_of(sentence: str) -> str | None:
    e = ending(sentence)
    for name, rx in REGISTER_RE:
        if rx.search(e):
            return name
    return None


def pct(a: int, b: int) -> float | None:
    return round(100 * a / b, 1) if b else None


def per_k(n: int, chars: int) -> float | None:
    return round(1000 * n / chars, 2) if chars else None


CONCRETE_PATTERNS = {
    "숫자": re.compile(r"\d+(?:[.,]\d+)*"),
    "인라인 코드": INLINE_CODE_RE,
    "링크": re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)|https?://"),
    "로마자 이름": re.compile(r"(?<![A-Za-z])[A-Z][A-Za-z0-9.+#-]{1,}"),
}
FIRST_PERSON_RE = re.compile(r"(?<![가-힣])(?:저는|제가|저희|우리는|우리가|우리 팀|나는|내가|필자는)")


def concrete_count(text: str) -> int:
    """겹치는 표현을 두 번 세지 않도록 코드 → 링크 → 이름 → 숫자 순으로 지워 가며 센다."""
    n = 0
    for key in ("인라인 코드", "링크", "로마자 이름", "숫자"):
        text, k = CONCRETE_PATTERNS[key].subn(" ", text)
        n += k
    return n


def metrics(doc: Doc) -> tuple[dict, dict]:
    sents = sentences(doc)
    lengths = [len(s.split()) for _, s in sents]
    raw_prose = "\n".join(t for _, t in doc.prose)
    raw_all = "\n".join(t for _, t in doc.prose + doc.lists)
    chars = len(re.sub(r"\s", "", strip_inline(raw_all)))
    where: dict[str, list] = {}

    comma = [(no, s) for no, s in sents if "," in s]
    conn = [(no, m.group(0)) for no, s in sents for m in CONN_COMMA_RE.finditer(s)]
    where["S2 연결어미 뒤 쉼표"] = conn

    tails = [(no, tail(s)) for no, s in sents]
    runs, i = [], 0
    while i < len(tails):
        j = i
        while j + 1 < len(tails) and tails[j + 1][1] == tails[i][1]:
            j += 1
        if j - i + 1 >= 3:
            runs.append((tails[i][0], f"'{tails[i][1]}' {j - i + 1}문장 연속"))
        i = j + 1
    where["S3 같은 끝맺음 연속"] = runs

    formal = [(no, m.group(1)) for no, s in sents if (m := FORMAL_RE.match(s))]
    where["S4 격식 접속 표현으로 시작"] = formal

    stock = []
    for no, t in doc.prose + doc.lists:
        clean = strip_inline(t)
        for kind, rx in STOCK_RE:
            stock += [(no, f"{kind}: {m.group(0).strip()}") for m in rx.finditer(clean)]
    where["S5 상투구"] = sorted(stock)

    bold = [(no, m.group(0)) for no, t in doc.prose + doc.lists for m in re.finditer(r"\*\*[^*\n]+\*\*", t)]
    label_items = [(no, t[:40]) for no, t in doc.lists if re.match(r"(\*\*[^*]+\*\*\s*[:：]|\*\*[^*]+[:：]\*\*|\*\*[^*]+\*\*\s+[—–-]\s)", t)]
    dashes = [(no, "—") for no, t in doc.prose + doc.lists for _ in re.finditer("—", t)]
    emoji = [(no, t[:30]) for no, t in [(a, c) for a, _, c in doc.headings] + doc.lists if EMOJI_RE.match(t.strip())]
    colon = [(no, t[-20:]) for no, t in doc.prose if re.search(r"(?:다|요)\s*[:：]$", t)]
    where["S6 굵은 라벨 목록"] = label_items
    where["S6 줄표"] = dashes
    where["S6 이모지로 시작하는 제목·목록"] = emoji
    where["S6 서술어 뒤 콜론"] = colon

    # 구체 정보가 하나도 없는 절: 본문 150자 이상인데 숫자·코드·링크·고유 이름이 없다.
    heads = [(no, title) for no, _, title in doc.headings] or [(1, "(제목 없음)")]
    if doc.prose and doc.prose[0][0] < heads[0][0]:
        heads = [(0, "(도입)")] + heads
    empty = []
    for k, (no, title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(doc.lines) + 1
        body = "\n".join(t for n2, t in doc.prose + doc.lists if no <= n2 < end)
        has_fence = any(no <= f["line"] < end for f in doc.fences)
        if len(re.sub(r"\s", "", body)) >= 150 and not has_fence and concrete_count(body) == 0:
            empty.append((max(no, 1), title))
    where["S7 구체 정보가 없는 절"] = empty

    regs = [(no, r) for no, s in sents if (r := register_of(s))]
    counts = {name: sum(1 for _, r in regs if r == name) for name, _ in REGISTER_RE}
    main = max(counts, key=counts.get) if regs else None
    where["S8 주된 문체와 다른 문장"] = [(no, r) for no, r in regs if r != main] if main else []

    grams: dict[str, list[int]] = {}
    for no, s in sents:
        w = re.sub(r"[^\w가-힣 ]", "", s).split()
        for a in range(len(w) - 3):
            grams.setdefault(" ".join(w[a:a + 4]), []).append(no)
    where["S9 되풀이한 네 어절"] = [(v[0], f"'{g}' {len(v)}회") for g, v in grams.items() if len(v) >= 2]

    values = {
        "문장 수": len(sents),
        "본문 글자 수": chars,
        "S1 문장 길이 평균(어절)": round(statistics.mean(lengths), 1) if lengths else None,
        "S1 문장 길이 표준편차": round(statistics.stdev(lengths), 1) if len(lengths) > 1 else None,
        "S1 짧은 문장 비율(5어절 이하, %)": pct(sum(x <= 5 for x in lengths), len(lengths)),
        "S1 긴 문장 비율(20어절 이상, %)": pct(sum(x >= 20 for x in lengths), len(lengths)),
        "S2 쉼표가 든 문장(%)": pct(len(comma), len(sents)),
        "S2 연결어미 뒤 쉼표(문장 100개당)": pct(len(conn), len(sents)),
        "S3 끝맺음 종류 비율(%)": pct(len({t for _, t in tails}), len(tails)),
        "S4 격식 접속 표현(문장 100개당)": pct(len(formal), len(sents)),
        "S5 상투구(1,000자당)": per_k(len(stock), chars),
        "S6 굵은 글씨(1,000자당)": per_k(len(bold), chars),
        "S6 목록 줄 비율(%)": pct(len(doc.lists), len(doc.lists) + len(doc.prose)),
        "S6 줄표(1,000자당)": per_k(len(dashes), chars),
        "S7 구체 정보(1,000자당)": per_k(concrete_count(raw_all), chars),
        "S7 1인칭(1,000자당)": per_k(len(FIRST_PERSON_RE.findall(raw_prose)), chars),
    }
    return values, {k: v for k, v in where.items() if v}


# ── 최소 품질 항목 중 기계가 볼 수 있는 것 ──────────────────────

SECRET_RE = [
    ("AWS 액세스 키", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("GitHub 토큰", r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b"),
    ("Slack 토큰", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("API 키(sk-)", r"\bsk-[A-Za-z0-9_-]{20,}"),
    ("개인 키", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
    ("접속 문자열", r"\b[a-z][a-z0-9+]*://[^\s:/@]+:[^\s:/@]+@[^\s/]+"),
    ("Bearer 헤더", r"\bBearer\s+[A-Za-z0-9._~+/-]{16,}=*"),
    ("비밀값 대입", r"(?i)\b[\w-]*(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b[\"']?\s*[:=]\s*[\"']?([^\s\"',;]{8,})"),
]
SECRET_RE = [(k, re.compile(p)) for k, p in SECRET_RE]
DUMMY_RE = re.compile(r"(?i)your|xxx|example|sample|dummy|placeholder|changeme|redacted|\*{3,}|<[^>]+>|\$\{?|process\.env|os\.environ|getenv|import\.meta|:password@|:pass@|:pw@")
INTERNAL_RE = [
    ("사설 IP", re.compile(r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(?![\d.])")),
    ("내부 호스트", re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:internal|corp|intra|local|lan)\b(?!\.)")),
    ("사용자 홈 경로", re.compile(r"(?:/Users/|/home/|C:\\Users\\)(?!(?:user|username|you|me|runner|app|node|ubuntu)\b)[\w.-]+")),
    ("이메일", re.compile(r"\b[\w.+-]+@(?!example\.)[\w-]+(?:\.[\w-]+)+\b")),
    ("전화번호", re.compile(r"(?<!\d)01[016789]-?\d{3,4}-?\d{4}(?!\d)")),
]
DOUBLE_PASSIVE_RE = re.compile(r"[가-힣]*(?:(?:되어|보여|쓰여|잊혀|나뉘어|놓여|불리워|닫혀)[지진졌질집져]|만들어지게 [되된됩])[가-힣]*")
REDUNDANT_RE = re.compile(r"미리 예(?:약|방|측|습)|다시 (?:재시작|재실행|재시도|재배포|재검토|복구)|약 \d[\d,.]*\s?[가-힣%]* ?(?:정도|가량|쯤)|과반수 이상|가장 최(?:신|초|고|적|대|소|선)|서로 상호|각 [가-힣]+마다|매 [가-힣]+마다|기간 동안|남은 여생|돌이켜 회고|새로운 신(?:기능|기술|규)|먼저 선행|직접 체험해 본 경험")
UNFINISHED_RE = re.compile(r"\b(?:FIXME|TBD)\b|\bTODO\s*[:：(]|^\s*TODO\s*$|(?:작성|수정) 중(?=\s*(?:$|[)\]]))|내용 추가(?: 예정| 필요|(?=\s*(?:$|[)\]])))|여기 수정|\((?:이미지|사진|그림|캡처|링크)\s*(?:첨부|추가|삽입)\)|\[확인 필요\]|(?i:lorem ipsum)|(?<![A-Za-z])OOO(?![A-Za-z])|○○○", re.M)
DANGLING_RE = re.compile(r"(?:으로|에서|하여|그리고|하지만|그러나|또는|및|때문에|위해|대해)$")
CLAIM_RE = re.compile(r"(?:조사|연구|통계|보고서|설문|논문|발표)에 (?:따르면|의하면)|(?:업계|전문가들은|많은 기업)[^.!?]{0,40}\d+\s?%")


def mask(s: str) -> str:
    return s[:4] + "…(가림)"


def slugify(title: str) -> str:
    t = re.sub(r"[`*_~]", "", LINK_RE.sub(lambda m: m.group(2), title)).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s가-힣-]", "", t))


def defects(doc: Doc, path: Path | None) -> list[dict]:
    out: list[dict] = []

    def add(item: int, grade: str, line: int, what: str) -> None:
        out.append({"item": f"M{item}", "grade": grade, "line": line, "what": what})

    if not doc.title:
        add(3, "P0", 1, "제목이 없다(H1과 frontmatter title 모두 없음)")
    body_chars = sum(len(t) for _, t in doc.prose)
    if body_chars > 1500 and len(doc.headings) <= 1:
        add(4, "P1", 1, f"본문이 {body_chars}자인데 소제목이 없다")

    code_lines = [x for f in doc.fences for x in f["body"]]
    for no, t in doc.visible + code_lines:
        for kind, rx in SECRET_RE:
            for m in rx.finditer(t):
                if kind != "개인 키" and DUMMY_RE.search(m.group(0)):
                    continue
                add(17, "P0", no, f"{kind}로 보이는 값: {mask(m.group(1) if m.lastindex else m.group(0))}")
        for kind, rx in INTERNAL_RE:
            for m in rx.finditer(t):
                if kind == "이메일" and "://" in t[:m.start()].split(" ")[-1]:
                    continue
                add(5, "P1", no, f"{kind}로 보이는 값: {mask(m.group(0))} — 공개해도 되는지 확인")

    for no, t in doc.prose + doc.lists:
        clean = strip_inline(t)
        for m in DOUBLE_PASSIVE_RE.finditer(clean):
            add(8, "P1", no, f"이중 피동: {m.group(0)}")
        for m in REDUNDANT_RE.finditer(clean):
            add(9, "P1", no, f"겹말: {m.group(0)}")
        if CLAIM_RE.search(clean) and not LINK_RE.search(t) and not URL_RE.search(t) and "출처" not in t and not re.search(r"\[\^", t):
            add(14, "P0", no, "외부 자료를 인용한 문장으로 보이는데 같은 줄에 출처가 없다 — 자체 자료면 제외")

    prev = 0
    for no, level, title in doc.headings:
        if prev and level > prev + 1:
            add(10, "P2", no, f"제목 단계가 H{prev}에서 H{level}로 건너뛴다")
        prev = level
    if sum(1 for _, level, _ in doc.headings if level == 1) > 1:
        add(10, "P2", next(no for no, lv, _ in doc.headings if lv == 1), "H1이 둘 이상이다")
    if doc.unclosed_fence:
        add(11, "P1", doc.unclosed_fence, "코드 블록이 닫히지 않았다")
    for f in doc.fences:
        if not f["lang"] and f["line"] != doc.unclosed_fence:
            add(11, "P2", f["line"], "코드 블록에 언어 표기가 없다")

    anchors, seen = set(), {}
    for _, _, title in doc.headings:
        s = slugify(title)
        anchors.add(s if s not in seen else f"{s}-{seen[s]}")
        seen[s] = seen.get(s, 0) + 1
    for no, t in doc.visible:
        t2 = INLINE_CODE_RE.sub("", t)
        for m in LINK_RE.finditer(t2):
            bang, label, href = m.groups()
            if not href:
                add(18, "P0", no, "빈 이미지 링크" if bang else "빈 링크")
            elif href.startswith("#"):
                if href[1:].lower() not in anchors and not re.search(r"%[0-9A-Fa-f]{2}", href):
                    add(12, "P1", no, f"문서 안에 없는 절로 연결: {href}")
            elif re.match(r"https?:/?[^/]|https?://$|htp|http;", href):
                add(12, "P1", no, f"링크 형식 오류: {href}")
            elif path and not re.match(r"[a-z][a-z0-9+.-]*:|/|\{", href, re.I):
                target = re.split(r"[?#]", href)[0]
                if target and not (path.parent / target).exists():
                    add(12, "P1", no, f"{'이미지' if bang else '파일'}를 찾을 수 없음: {href}")
        for m in UNFINISHED_RE.finditer(t2):
            add(18, "P0", no, f"작성 중 흔적: {m.group(0).strip()}")
    prose_lines = {no for no, _ in doc.prose}
    for no, t in doc.prose:
        if no + 1 not in prose_lines and DANGLING_RE.search(strip_inline(t)):
            add(18, "P0", no, f"끊긴 문장: …{strip_inline(t)[-20:]}")
    return sorted(out, key=lambda d: (d["grade"], int(d["item"][1:]), d["line"]))


# ── 출력 ─────────────────────────────────────────────────────────

def load(p: str) -> tuple[Doc, Path]:
    path = Path(p)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"입력 오류: {p}: {e}", file=sys.stderr)
        raise SystemExit(2)
    if not text.strip():
        print(f"입력 오류: {p}: 빈 파일", file=sys.stderr)
        raise SystemExit(2)
    return Doc(text), path


def profile(paths: list[str]) -> dict:
    """글마다 잰 값의 최소·중앙·최대. 글을 이어 붙이지 않는다(긴 글 하나가 기준선을 지배하지 않게)."""
    rows = [metrics(load(p)[0])[0] for p in paths]
    out = {}
    for key in rows[0]:
        vals = [r[key] for r in rows if r[key] is not None]
        if vals:
            out[key] = {"최소": min(vals), "중앙": round(statistics.median(vals), 2), "최대": max(vals)}
    return {"글 수": len(rows), "값": out}


def baseline_of(paths: list[str]) -> dict:
    """예전 글 목록 또는 --profile --json으로 저장해 둔 기준선 파일 하나."""
    if len(paths) == 1 and paths[0].endswith(".json"):
        try:
            data = json.loads(Path(paths[0]).read_text(encoding="utf-8"))
            if isinstance(data["값"], dict) and isinstance(data["글 수"], int):
                return data
            raise KeyError("값")
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"입력 오류: 기준선 {paths[0]}: {e}", file=sys.stderr)
            raise SystemExit(2)
    return profile(paths)


def main() -> int:
    ap = argparse.ArgumentParser(description="한국어 기술 블로그 결정론 센서(점수·AI 판정 없음)")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--baseline", nargs="+", default=[], help="필자가 직접 쓴 예전 글들, 또는 저장해 둔 기준선 .json 하나")
    ap.add_argument("--profile", nargs="+", default=[], help="기준선만 계산")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.profile:
        p = profile(a.profile)
        if a.json:
            print(json.dumps(p, ensure_ascii=False, indent=2))
        else:
            print(f"# 필자 기준선 (글 {p['글 수']}편)\n\n| 항목 | 최소 | 중앙 | 최대 |\n|---|---|---|---|")
            for k, v in p["값"].items():
                print(f"| {k} | {v['최소']} | {v['중앙']} | {v['최대']} |")
        return 0
    if not a.file:
        ap.print_usage(sys.stderr)
        return 2

    doc, path = load(a.file)
    values, where = metrics(doc)
    found = defects(doc, path)
    base = baseline_of(a.baseline) if a.baseline else None
    result = {"파일": str(path), "결함 후보": found, "문체 값": values, "기준선": base,
              "문체 위치": {k: [{"line": n, "what": w} for n, w in v] for k, v in where.items()}}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"# 센서 결과 — {path.name}\n")
    print("점수와 AI 판정은 없다. 아래는 사람이 볼 후보이고, 후보가 없다는 것은 문제가 없다는 뜻이 아니다.\n")
    print(f"## 최소 품질 결함 후보 {len(found)}건\n")
    for d in found:
        print(f"- {d['grade']} {d['item']} · {d['line']}행 · {d['what']}")
    print("\n## 문체 값\n")
    if base:
        print(f"필자 기준선은 글 {base['글 수']}편의 최소~최대다. 범위 밖이면 '다름'으로만 표시한다.\n")
        print("| 항목 | 이 글 | 필자 범위 | |\n|---|---|---|---|")
        for k, v in values.items():
            b = base["값"].get(k)
            if b is None or v is None:
                print(f"| {k} | {v} | – | |")
                continue
            flag = "" if k in ("문장 수", "본문 글자 수") or b["최소"] <= v <= b["최대"] else "다름"
            print(f"| {k} | {v} | {b['최소']}~{b['최대']} | {flag} |")
    else:
        print("필자 기준선이 없어 많고 적음을 말할 수 없다. 개수와 위치만 본다.\n")
        print("| 항목 | 이 글 |\n|---|---|")
        for k, v in values.items():
            print(f"| {k} | {v} |")
    print("\n## 문체 신호 위치\n")
    for k, v in where.items():
        shown = " / ".join(f"{n}행 {w}" for n, w in v[:12])
        more = f" 외 {len(v) - 12}건" if len(v) > 12 else ""
        print(f"- **{k}** {len(v)}건: {shown}{more}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
