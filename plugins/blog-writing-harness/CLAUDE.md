# blog-writing-harness

기술 블로그를 **글쓴이의 재료와 문체로 쓰고, 공개 전에 검수하는** 하네스.

> **한 문장 원칙** — AI스러움은 나중에 지우는 것이 아니라, 글쓴이의 재료와 말투로 시작해서 덜 생기게 하는 것이다.

사용자용 개요는 [README.md](README.md), 쓰는 흐름의 정본은 [blog-write](skills/blog-write/SKILL.md), 검수 흐름의 정본은 [blog-review](skills/blog-review/SKILL.md), 근거 정본은 [evidence.md](skills/blog-review/references/evidence.md)다.

## Conventions

- 5개 에이전트 전부 `model: "opus"`로 spawn한다. 쓰는 쪽(`draft-writer`), 찾는 쪽(`style-critic`·`quality-gatekeeper`), 고치는 쪽(`span-editor`)을 합치지 않는다.
- **지어내지 않는다.** 글쓴이가 주지 않은 사실·수치·일화·감정은 `[확인 필요]`로 남긴다.
- AI 작성 판정, AI 확률, 점수를 만들지 않는다. 탐지기 우회를 목표로 삼지 않는다.
- 직접 쓰기는 권고다. AI 초안을 고른 사용자를 막지 않는다.
- 고른 줄만 고치고 `verify_edit.py`로 대조한다. 기본은 한 바퀴다.
- 수치와 주장은 `evidence.md`의 E번호를 단다. 새 근거에는 확인 수준(`[3표]`/`[대조]`/`[추출]`/`[초록]`/`[실무]`/`[원자료]`)을 적는다. 인용 금지는 X번호로 관리한다.
- 우아콘 발표(E35)는 세션 설명에 있는 것만 인용한다. 본문을 확인하면 E35와 X10을 함께 고친다.
- `min-check-18.md`의 항목·등급은 원본을 따른다. 원본이 바뀌면 판을 확인해 옮기고 `THIRD_PARTY_NOTICES.md`를 유지한다.
- 센서에 규칙을 더할 때는 걸리는 예와 **걸리면 안 되는 예**를 `test_scripts.py`에 함께 넣는다. 임계값은 넣지 않는다(필자 기준선과 견준다).
- 문서를 고쳤으면 `scripts/check_evidence.py`, 스크립트를 고쳤으면 `scripts/test_scripts.py`를 돌린다.
- 다른 플러그인을 이름으로 참조하거나 의존하지 않는다. 커밋과 발행은 하지 않는다.

## Change History

변경 이력은 [CHANGELOG.md](CHANGELOG.md)에 있다. 변경 시 그 표 맨 아래에 행을 추가한다.
