# llm-guardrails-harness

LLM/에이전트 애플리케이션의 안전을 모델의 자기 정렬이나 시스템 프롬프트에 대한 신뢰가 아니라, 모델 바깥을 감싸는
**외부·인라인 제어 평면(external control plane)** 으로 *요청 시점에* 강제하는 도메인 무관 멀티 에이전트 런타임
가드레일 하네스.
핵심 메시지는 **"안전은 모델을 믿는 게 아니라 모델 주위에 별도의 정책 계층을 두고 요청 시점에 입력·출력·검색·행동을
검사·거부·재작성하는 것이다 — prompt injection은 LLM의 근본 설계를 악용하므로 정렬·지시만으로는 닫히지 않고,
가드레일 자체도 공격 가능한 LLM이라 단일 레일은 충분치 않다"** 이다.
근거: **OWASP Top 10 for LLM Applications 2025 · NVIDIA NeMo Guardrails(input/dialog/output/retrieval/execution 5 rail
types) · Llama Guard(arXiv:2312.06674) · SoK: Evaluating Jailbreak Guardrails(arXiv:2506.10597)**, v0.2.0부터 LY 기술블로그
외부 가드레일 사례 · LlamaFirewall · The Attacker Moves Second(arXiv:2510.09023) · ToolGuards · OWASP Agentic Top 10 2026.

사용자용 개요·사용법은 [README.md](README.md), Phase 흐름·게이트·에이전트 팀의 정본은 [SKILL.md](skills/llm-guardrails-harness/SKILL.md), 방법론·근거는 [references/](skills/llm-guardrails-harness/references/)다.

## Conventions

- **외부 강제 우선(시스템 프롬프트 신뢰 금지)**: 안전은 모델 바깥을 감싸는 별도 제어 평면이다. "절대 유출하지 마" 같은 지시는 강제 경계가 아니다(prompt injection은 정렬·지시로 닫히지 않음).
- **전체 레일 taxonomy 커버**: input·dialog·output·retrieval·execution 레일이 요청 라이프사이클의 서로 다른 지점을 지킨다. 레일은 pass/block뿐 아니라 *재작성/마스킹*도 한다.
- **fail-closed 기본값**: 레일 오류·타임아웃·분류기 불확실 시 통과가 아니라 *차단·강등*한다. 부하·공격 트래픽이 가장 높을 때 fail-open 금지.
- **가드레일 자체가 공격 가능한 LLM**: 단일 분류기/레일을 은탄환으로 두지 않고 input/output/retrieval/execution + 사람 승인으로 다층화한다.
- **excessive agency 최소 권한 + 사람 게이트(LLM06)**: tool마다 스코프를 좁히고 인자/결과를 검증하며 비가역·파괴적 행동은 사람 승인. raw LLM 출력이 고폭발 반경 행동을 직접 트리거하지 않게 한다(LLM05→LLM06).
- **검색/도구 반환 콘텐츠 불신(LLM08)**: retrieval 레일이 청크를 필터/검증해 indirect prompt injection과 벡터/임베딩 약점 악용을 막는다.
- **safety-utility 트레이드오프 명시**: ASR(놓친 공격)과 FPR(과차단)을 *둘 다* 측정한다. 과차단은 사용자가 레일을 우회·비활성화하게 만든다.
- **런타임·인라인·관측**: 레일은 라이브 요청 경로에서 텔레메트리와 함께 실행된다 — 이는 오프라인 판정과 다르다. 고정 벤치마크 정확도가 아니라 미지 공격 일반화를 평가한다.
- **계단식·서비스 맥락 레일**: 결정론 → 경량 분류기 → LLM 순으로 애매한 것만 상향(상향 실패는 fail-closed). 토픽 컨트롤은 서비스 정의+예시, PII는 형식+문맥. 판정 로그에 정책 버전·가드레일 모델 버전을 남긴다.
- **grounding 3상태**: 검색 유사도는 근거가 아니다. PASS/보류/FAIL로 내고 보류는 통과가 아니라 정책상 강등이다.
- **적응형 공격자 기준 평가·결정론 행동 가드**: 고정 공격 문자열의 "ASR≈0"을 근거로 쓰지 않는다(문자 주입·대리 모델 전이 포함, 공격+정상 데이터로 FP/FN 채굴). 고영향 tool은 호출 직전 코드 가드·피해 반경 상한으로 강제하고 생략형 위반은 잔여 위험으로 적는다.
- **정직성·falsifiability**: 세션·블로그 사례는 전이 가능한 코어(레일 taxonomy·OWASP 매핑·외부강제 원칙·기법 패턴)만 일반화하고 특정 사내 구현·수치(LY 토픽 73%·grounding 소표본 등)는 귀속하지 않으며, ASR/FPR은 세팅별 관찰값·"개선 N% 보장" 금지·가드레일은 위험 감소지 제거가 아님을 명시한다.
- **승인 게이트·관찰성**: Phase 0(정책) 직후 승인 게이트는 항상. 각 Phase는 1줄로 보고하고, 요청되지 않은 사이드 에이전트나 중복 실행을 만들지 않는다.
- **경계**: 오프라인 AI 출력 평가·프로덕션 장애 RCA·상류 핸드오프 검수·사람↔에이전트 협업 설계·에이전트 병렬화 토폴로지·일반 백엔드 구현·코딩 에이전트 코드 변경 거버넌스·웹 소스 취약점 스캔·아이덴티티/인가 아키텍처 설계는 범위 밖이다.
- 4개 에이전트 협업 하네스이므로 오케스트레이터 SKILL.md의 모든 Agent 호출에 `model: "opus"`를 명시한다.
- 다른 마켓플레이스 플러그인에 의존하지 않는 독립 플러그인이다(경계의 '범위 밖'은 일반 도메인 개념으로만 서술).

## Change History

변경 이력은 [CHANGELOG.md](CHANGELOG.md)에 있다. 변경 시 그 표 맨 아래에 행을 추가한다.
