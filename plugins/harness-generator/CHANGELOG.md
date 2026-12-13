# harness-generator 변경 이력

| Date | Change | Reason |
|------|--------|--------|
| 2026-06-03 | 플러그인 CLAUDE.md/README.md 신설 | 플러그인 단위 문서·사용법 분리 |
| 2026-06-13 | 정체성 표현 정정(자동→수동·인터랙티브), Structure에 evals/ 등재, Phase 7 행 추가 | 자동 탐색·Pareto 플러그인 경계 명확화 + 문서-실물 드리프트 해소 |
| 2026-06-13 | 승인 게이트 표현 표준화, Phase 1 도메인 카드(5필드·관찰형 수용 기준) 도입, Phase 6 검증 구체화(적대적 dry-run·인수 점검) | 생성 품질·검증 재현성 강화 |
| 2026-06-13 | trigger-eval 26건 확장, references 비용 추정·Anthropic 1차 근거 보강 | 트리거 경계 정밀화 + 근거 신뢰성 강화 |
| 2026-06-13 | references 외부 인용을 2025년 이후 발표 자료로 교체·제한(pre-2025 Building Effective Agents 2건 대체), 발표 연월 (YYYY-MM) 병기 규칙 신설 | 인용 최신성 보장 + 이후 감사 시 날짜 재검증 비용 제거 |
| 2026-06-13 | 2회 동작 검증 후속 보강 — Phase 0 인접 스킬 description grep 명문화 + 6-4 near-miss에 충돌 발화 2건 하한, Phase 1 수용 기준 런타임형/설계정합형 구분, 파일 쓰기 게이트에 Phase 6 산출물 포함 | 교차 플러그인 오발동 가드 강제력·검증 라우팅·승인 게이트 누락분 보강 |
| 2026-06-13 | 확장 경로 보강 — Phase 0 확장/보완 분기 시 대상 하네스 1:1 결속(후보 2개↑ 사용자 확정)·확장 분기용 1줄 보고 예시, Phase 1 축약 시 카드·기준 회수 출처 명시 | 확장 요청의 대상 식별 모호성·보고 형식 누락 해소 |
| 2026-06-13 | agent-design.md 동기화 주석 2건(자동 탐색·Pareto 플러그인 내부 포인터) 제거 — 흡수한 내용을 자기완결로 유지 | 보강 의도(내용 내재화)와 정합, harness-generator→자동 탐색·Pareto 플러그인 내부 결합 제거 |
| 2026-06-13 | agent-design §4-1 능력 점검 렌즈·6-5 도메인 전용성 점검 내재화, 문서·마켓플레이스에서 형제 자동탐색·Pareto 플러그인 고유명 일반화(경계 유지·trace 진단 도메인 위임 보존) | 설계 렌즈 자기완결화 + 타 플러그인 결합 표현 정리 |
| 2026-06-13 | Phase 2-4 품질 4차원 비후퇴 자기점검·7-6 비파괴 우선(additive-first) 보완 원칙 내재화, trace 진단 도메인 고유명 일반화(경계 유지) | 생성·보완 품질 강화 + 형제 플러그인 고유명 완전 제거(자기완결) |
| 2026-06-13 | 플러그인 평가 후속 low 결함 3건 수정 — §8 인용 축자 정정, skill-guide 예시 경로 플레이스홀더화, 6-5 안티패턴에 런타임형 false-PASS 차단 추가 | 인용 정확성·죽은 링크 오인 방지·검증 라우팅 누락 보강 |
| 2026-06-21 | Phase 0 키워드 충돌 예시에서 다른 플러그인 고유명 제거·일반화(설치된 다른 스킬과의 키워드 교집합 개념은 보존) | 다른 플러그인 참조 제거·독립화(단독 사용 가능) |
| 2026-10-18 | **/doctor 점검 — 설명 축약·CLAUDE.md 경량화** | v0.2.1. (1) 스킬 description 유지(`harness-generator` 489자) — 이미 600자 이하. (2) plugin.json description 유지(305자), marketplace.json 항목을 같은 문구로 통일, 미사용 `tags` 제거. (3) 플러그인 CLAUDE.md 3,099자 → 909자 — `Structure`·`7단계 프로세스 (Phase 0~7 요약)` 절 삭제(SKILL.md·references·README가 정본), 변경 이력은 이 파일로 이관. 트리거 평가 재실행은 미수행 |
| 2026-11-08 | /doctor 전수 점검 — README 설치 줄 + 리스팅 아이콘 | (1) README `## 설치`에 원스텝 설치 줄 `/plugin install harness-generator --marketplace seungahhong/seungah-claude-plugins` + 2단계(marketplace add → install) 추가 — 기존 `claude plugin add`는 존재하지 않는 명령이라 교체. (2) 디렉터리 리스팅 아이콘 `.claude-plugin/icon.png`(1024×1024 PNG, 기존 frontend-harness·test-layering-harness 아이콘과 같은 톤: 네이비 그라데이션 + 밝은 도형 + #3D5AFE 포인트) 추가 — 기본 경로라 plugin.json `icon` 불필요. 기능 변경 없음·버전 유지 |
| 2026-12-13 | 전수 내용 검토 결함 수정 (v0.2.2) | 12개 검토 에이전트 보고를 파일과 대조해 객관적 결함만 수정: 오케스트레이터 템플릿이 general-purpose로 호출해 에이전트 정의가 로드되지 않던 문제를 `subagent_type="{agent-name}"`으로 · 실행유형 라벨을 판별 규칙(초기/부분 재실행/새 실행)과 일치 · (2차) 생성 하네스가 변경 이력을 CLAUDE.md에 쌓도록 가르치던 것을 저장소 규약대로 CHANGELOG.md로(SKILL·orchestrator-generate·README) |
