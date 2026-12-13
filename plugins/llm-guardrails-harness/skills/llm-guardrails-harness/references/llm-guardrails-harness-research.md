# LLM Guardrails — 연구 dossier (cited)

> 이 문서는 `llm-guardrails-harness` 하네스 설계의 근거가 된 조사 결과다. 출발점은 **Tech-Verse 2026 S04 "Beyond
> Intelligence to Safety: External AI Guardrails"** 세션이며, 거기서 *전이 가능한 코어*(외부 강제 원칙 + 레일 taxonomy +
> OWASP 매핑)만 추출해 1차 표준·논문으로 접지했다. v0.2.0에서 LY 기술블로그 글(§7)과 그 주제의
> deep-research 검증 근거(§8~§13)로 계단식 레일·서비스 맥락 레일·grounding 3상태·적응형 평가·결정론 행동 가드를 보강했다. [llm-guardrails-harness-principles.md](./llm-guardrails-harness-principles.md)의
> 원칙과 상호 참조된다(§N은 이 dossier의 절 번호).
>
> **정직성 가드(머리말).** (1) Tech-Verse S04 발표는 부분적으로 **LINE 사내 LLM 게이트웨이 케이스 스터디**다 — 본
> 하네스는 그 조직 특유 구현이 아니라 *이전 가능한 코어*(레일 taxonomy + OWASP 매핑 + 외부-강제-우선 원칙)만
> 일반화하고, 특정 사내 구현·설정을 귀속하지 않는다. (2) **"개선 N% 보장"을 쓰지 않는다.** ASR/FPR 수치는 *세팅
> (모델·공격 스위트·정책)별 관찰값*이지 보편 법칙이 아니다. (3) **가드레일은 앱을 "안전"하게 만들지 않는다** — 위험을
> *줄이는* 방어심층(defense-in-depth)이며 적응형 공격자는 개별 레일을 우회한다(§4 SoK arXiv:2506.10597). (4) 신뢰도
> 등급은 소스의 성격(표준/피어리뷰 논문/프리프린트)에 따르며, MEDIUM 소스는 보강으로만 쓴다. v0.2.0 절(§8~§13)의 HIGH는
> GOLD에 준하는 1차 출처(벤더 1차 모델카드·피어 인용 프리프린트)이고, CASE는 조직 사례(§7)다. 예외: CASE·MEDIUM(§7·§11)은
> *기법 패턴*(서비스 정의 토픽 컨트롤·grounding 3상태·문자 주입 정규화)의 단독 근거로 쓸 수 있되, 그 수치는 관찰값으로만 둔다. (5) 시점 민감성 —
> OWASP Top 10은 2025판, NeMo Guardrails 문서는 지속 개정, arXiv 프리프린트는 개정 가능(절 번호·수치가 버전 간 바뀔 수 있음).

---

## §1. OWASP Top 10 for LLM Applications 2025 — 위험 카탈로그 [GOLD]

- **제목**: OWASP Top 10 for Large Language Model Applications (2025)
- **출처**: https://genai.owasp.org/llm-top-10/
- **신뢰도**: GOLD (커뮤니티 합의 표준, 폭넓게 채택)
- **핵심**: LLM 앱의 표준 위험 카탈로그. 본 하네스가 Phase 0에서 매핑하는 축 — **LLM01 Prompt Injection**(직접/간접,
  정렬·지시로 닫히지 않음), **LLM02 Sensitive Information Disclosure**(PII·시크릿 유출), **LLM05 Improper Output
  Handling**(raw 출력이 다운스트림 sink로 무검증 흐름), **LLM06 Excessive Agency**(과도한 기능/권한/자율성), **LLM08
  Vector and Embedding Weaknesses**(RAG 인덱스·검색 악용). LLM05→LLM06 이음매(무검증 출력이 과도한 행동을 트리거)가
  본 하네스 Phase 3 강제의 핵심 근거다.
- **본 하네스 매핑**: Phase 0 위협 모델링의 canonical 축(references §1·§5·§6). 콘텐츠/행동 카테고리를 이 목록에 접지한다.
- **CAVEAT**: 2025판 기준. 항목 번호·명칭은 판 개정 시 바뀔 수 있다(2023판과 이미 상이). 위험 *목록*이지 구현 레시피가 아니다.

## §2. NVIDIA NeMo Guardrails — 레일 taxonomy(5 rail types) [GOLD]

- **제목**: NVIDIA NeMo Guardrails — Guardrails Process / Rail Types
- **출처**: https://docs.nvidia.com/nemo/guardrails/latest/user-guides/guardrails-process.html ·
  repo https://github.com/NVIDIA-NeMo/Guardrails
- **신뢰도**: GOLD (벤더 1차 문서 + 오픈소스 구현)
- **핵심**: 프로그래머블 레일을 요청 라이프사이클의 5개 지점으로 조직한다 — **input rails**(사용자 입력에 적용, 거부/변경/
  중단), **dialog rails**(대화 흐름 제어), **output rails**(LLM 생성에 적용), **retrieval rails**(검색된 청크에 적용), **execution
  rails**(호출된 커스텀 액션/tool의 입출력에 적용). 레일은 pass/block뿐 아니라 *rewrite/mask*도 한다. → 본 하네스의 레일
  배치(Phase 0)와 Phase 1(input)·Phase 2(output/retrieval)·Phase 3(execution)의 구조적 근거.
- **본 하네스 매핑**: references §2 전체 taxonomy 커버 + Phase↔레일 대응.
- **CAVEAT**: 특정 프레임워크의 taxonomy다 — 본 하네스는 *레일 종류의 개념 구조*만 차용하고 특정 API·Colang 문법을
  요구하지 않는다(도메인 무관). 문서는 지속 개정된다.

## §3. Llama Guard — LLM 기반 input-output safeguard [GOLD]

- **제목**: "Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations"
- **저자/출처**: Inan et al. (Meta), 2023-12 · arXiv:2312.06674 · https://arxiv.org/abs/2312.06674
- **신뢰도**: GOLD (피어 인용 다수·오픈 모델·표준 참조 구현)
- **핵심**: 안전 위험 taxonomy를 정의하고, 프롬프트(입력)와 응답(출력)을 **SAFE/UNSAFE + 위반 카테고리 ID**로 분류하는
  LLM 기반 safeguard. 입력·출력 모두에 적용 가능한 분류기 접근. → 본 하네스 Phase 1 "Llama-Guard 스타일 입력 분류
  (SAFE/UNSAFE + 카테고리)"와 Phase 2 출력 분류의 직접 참조 모델.
- **본 하네스 매핑**: references §2(분류형 레일) · Phase 1·2 분류 설계.
- **CAVEAT**: 특정 모델·taxonomy다 — 본 하네스는 *분류 인터페이스 패턴*(SAFE/UNSAFE + 카테고리)만 차용하고 특정 모델
  가중치를 요구하지 않는다. 분류기 자체도 공격 가능한 LLM이다(§4·§5와 연결) — 단일 분류기에 의존하지 않는다.

## §4. SoK: Evaluating Jailbreak Guardrails — ASR/FPR·적응형 우회 [GOLD]

- **제목**: "SoK: Evaluating Jailbreak Guardrails for Large Language Models"
- **출처**: arXiv:2506.10597 · https://arxiv.org/html/2506.10597v2
- **신뢰도**: GOLD (Systematization-of-Knowledge, 다수 가드레일·공격 교차 평가)
- **핵심**: jailbreak 가드레일을 체계적으로 평가한다 — 핵심 지표는 **ASR(Attack Success Rate, 놓친 공격)** 과 **FPR
  (False Positive Rate, 과차단된 benign)**. 어느 단일 가드레일도 만능이 아니며 **적응형(adaptive) 공격이 개별 방어를
  우회**한다. 고정·알려진 공격 벤치마크의 정확도가 아니라 *일반화*를 봐야 한다. → 본 하네스 Phase 3 red-team의 지표
  (ASR·FPR 함께)·다층 방어(§4)·정적 벤치마크 불신(§8)·"안전 달성 아님" 정직성(§9)의 1차 근거.
- **본 하네스 매핑**: references §4(다층)·§7(ASR/FPR)·§8(일반화)·§9(정직성).
- **CAVEAT**: SoK는 *가드레일을 평가*하는 프레임이지 특정 가드레일이 "N% 낫다"는 보증이 아니다. ASR/FPR은 *세팅별*
  관찰값 — 본 하네스는 보편 수치를 인용하지 않는다.

## §5. OWASP LLM Prompt Injection Prevention Cheat Sheet — 방어심층·최소권한·사람승인 [GOLD]

- **제목**: OWASP Cheat Sheet Series — LLM Prompt Injection Prevention
- **출처**: https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html
- **신뢰도**: GOLD (OWASP 실무 가이드)
- **핵심**: prompt injection 방어 실무 지침 — **가드레일 LLM 자체가 injectable**이므로 단일 방어에 의존하지 말고
  **defense-in-depth**로 겹치고, **least-privilege**로 tool·권한을 좁히며, **고위험/비가역 행동에 human approval**을 둔다.
  입력 검증만으로 injection을 완전히 막을 수 없음을 명시. → 본 하네스 §1(외부 강제)·§4(다층·가드레일도 취약)·§5(최소
  권한+사람 게이트)·§3(fail-closed)의 실무 근거.
- **본 하네스 매핑**: references §1·§3·§4·§5.
- **CAVEAT**: 지속 개정되는 실무 문서다 — 특정 라이브러리를 지정하지 않는다. "완전 차단" 대신 *위험 감소*를 전제한다(§9와 일치).

## §6. Adaptive Evaluation of Out-of-Band Defenses Against Prompt Injection in LLM Agents [SILVER, 보강]

- **제목**: "Adaptive Evaluation of Out-of-Band Defenses Against Prompt Injection in LLM Agents"
- **출처**: arXiv:2606.26479 · https://arxiv.org/pdf/2606.26479
- **신뢰도**: SILVER(MEDIUM) — 최신 프리프린트(피어리뷰 전), 보강 근거로만 사용
- **핵심**: LLM 에이전트에 대한 *out-of-band* 방어(모델 바깥의 외부 방어)를 **적응형 공격**으로 평가한다 — 고정 공격이
  아니라 방어를 아는 적응형 공격자에 대한 강건성을 본다. 에이전트 맥락(tool 호출·검색)에서의 injection·간접 injection을
  다룬다. → 본 하네스 §6(검색/도구 반환 불신·indirect injection)·§8(적응형·미지 공격 일반화 평가)를 *보강*.
- **본 하네스 매핑**: references §6·§8(보강).
- **CAVEAT**: **보강 소스**(MEDIUM) — 프리프린트라 개정·철회 가능. 본 하네스의 1차 근거는 §1·§2·§4·§5(GOLD)이고,
  이 절은 적응형·에이전트 맥락을 구체화하는 보조 인용이다. 구체 수치·기법을 GOLD 소스에 귀속하지 않는다.

---

> **v0.2.0 보강(2026-12-10).** 아래 §7~§13은 LY Corporation 기술블로그 "AI 시대 필수 보안: 외부 가드레일 완벽 가이드"
> (§7) 정독과, 그 주제를 1차 문헌으로 재구성한 deep-research(5축 검색 → 21개 출처 → 주장별 3표 적대 검증, 2/3 반박 시
> 탈락)에서 살아남은 근거다. 원문 블로그는 사례(조직 구현)이므로 §7은 *기법 패턴*만 이전하고 수치는 관찰값으로 둔다.

## §7. LY Corporation 기술블로그 — "AI 시대 필수 보안: 외부 가드레일 완벽 가이드" [CASE, MEDIUM]

- **출처**: https://techblog.lycorp.co.jp/ko/external-guardrails-for-ai-security (김영현·한종우·장혁재·이수아, LINE Plus,
  게시일 본문 미표기 — 2026-12-10 열람). 플랫폼명 "LY AI Guardrails"(LY 그룹 공통 AI 안전성 플랫폼)
- **신뢰도**: CASE/MEDIUM — 조직 실무 사례 보고. 외부 학술·표준 링크 없이 OWASP·OpenAI/Apollo 연구를 이름만 언급한다.
  그림 1~10은 이미지라 본문 텍스트로만 파악했다.
- **일반 논의(이전 가능)**: 내부 가드레일(시스템 프롬프트에 규칙) vs 외부 가드레일(별도 API·경량 모델·규칙 검사기)
  비교 — 외부의 이득 4가지(경량 모델 선필터로 토큰 절감·차단 카테고리/사유와 정책·모델 버전의 추적·재현·주력 LLM 교체
  리스크 감소·여러 LLM에 같은 정책). 원문: "AI의 판단을 그대로 믿는 것이 아니라, 서비스가 정한 기준으로 다시 확인하는 구조".
  → principles §10.
- **기법 패턴(조직 구현에서 추출)**:
  - 5종 가드레일: 텍스트 모더레이션(관련성·실행 가능성·문화권별 허용 여부 단계 판단) · 프롬프트 인젝션 디텍션 · PII 필터
    (BIOES 개체명 태깅, 형식+문맥, 서비스 정의 PII용 이중 출력 구조 개발 중) · 토픽 컨트롤(서비스 시스템 프롬프트에서 추출한
    "서비스 정의"+사용자 메시지를 단일 모델에) · 할루시네이션 디텍션(출력 단계 근거 검증). → principles §12·§13.
  - 계단식: "가벼운 분류기로 먼저 판단하고, 애매하거나 복잡한 입력에는 LLM이 추가로 판단". → principles §11.
  - grounding 2단계(근거 검색→답변 검증), 하이브리드 검색·식별자 키워드 가중·문장 단위 분할·표→문장·섹션 제목 맥락,
    3상태(PASS/보류/FAIL, 모순이 근거보다 충분히 강할 때만 FAIL), 로컬 소형 NLI, 리랭커 제거. 함정: 동의어 간극·부정문·
    식별자 충돌. 원문: "검색 유사도가 높다는 이유만으로 답변의 근거로 삼아서는 안 됩니다". → principles §13.
  - 오탐 운영: 메인 에이전트가 목표·카테고리를 잡고 카테고리별 서브 에이전트가 공격+정상 데이터를 생성해 오탐/미탐을 골라
    재학습, 새 공격 패턴 시 카테고리 추가. 토픽 기준은 에이전트 팀(GPT·Claude)이 평가 결과로 프롬프트를 반복 개선. → principles §14.
- **관찰값(일반화 금지)**: 토픽 컨트롤 약 900건(일본어·한국어·태국어) 벤치마크에서 모델 고정·프롬프트 개선만으로 정확도
  약 73%(개선 전 수치 미공개). grounding: 의미 검색만일 때 일본어 4/5·영어 5/8 → 개선 후 일본어 5/5·영어 12/12·노이즈 영어
  9/9. 인젝션 오탐 감소는 수치 없이 정성 보고. 지연·비용 수치 없음. **표본이 매우 작다(5~12건)** — 기대 성능으로 옮기지 않는다.
- **CAVEAT**: 게이트웨이·프록시 등 인프라 배치, 로그 저장·보존 설계, 한국어 특화 처리는 본문에 없다(미상). 동반 글 2편
  (`/ko/safety-and-cost-saving-why-separate-guardrails-are-necessary`, `/ko/advancing-guardrail-models-with-coding-agents`)은
  deep-research에서 참조됐으나 검증 통과 주장으로 쓰지 않았다.

## §8. LlamaFirewall — 계층형 가드레일 구성 [HIGH, 단일 벤치마크]

- **출처**: arXiv:2505.03574 · https://arxiv.org/html/2505.03574v1 (Meta)
- **핵심**: PromptGuard 2(DeBERTa 기반 탈옥·주입 분류기, 사용자 프롬프트·비신뢰 데이터 대상) · AlignmentCheck(목표 탈취를
  감사하는 LLM 기반 CoT 감사기, 실험적) · CodeShield(Semgrep·regex 기반 생성 코드 정적 분석) 3계층. AgentDojo에서 ASR
  기준 17.63% → PromptGuard 단독 7.53% → AlignmentCheck 단독 2.89% → 조합 1.75%, utility 47.73% → 42.68%. 논문 스스로
  PromptGuard 단독은 부족할 수 있다고 적는다. → principles §11(계단식·utility 비용).
- **CAVEAT**: 벤더 자체 평가·AgentDojo 단일 벤치마크·독립 재현 없음, 부록 utility 수치와 표의 내부 불일치. 검증 3-0.

## §9. Llama Prompt Guard 2 모델카드 — 경량 입력 분류기의 운용 한계 [HIGH]

- **출처**: https://developer.meta.com/ai/docs/model-cards-and-prompt-formats/prompt-guard/ (HF 카드 교차 확인)
- **핵심**: 86M·22M 두 크기의 주입·탈옥 분류기. 컨텍스트 창 512토큰 → 긴 입력은 분할해 병렬 스캔. v2는 benign/malicious
  이진 라벨, 명시적인 알려진 공격 패턴 중심. 22M은 비영어에 더 약함. 자기 앱 데이터로 미세조정 권장. → principles §11.
- **CAVEAT**: 간접 주입 커버리지는 명시되지 않음. 특정 모델 카드이므로 *운용 패턴*(창 분할·언어별 평가·미세조정)만 차용. 검증 3-0.

## §10. The Attacker Moves Second — 적응형 공격이 최신 방어를 우회 [HIGH]

- **출처**: arXiv:2510.09023 · https://arxiv.org/abs/2510.09023 (Nasr·Carlini·Tramèr 외, Google DeepMind·OpenAI·ETH, 2025-10)
  "The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections"
- **핵심**: 경사하강·RL·무작위 탐색·사람 주도 레드팀의 적응형 공격이 최신 방어 12종(PromptGuard·Protect AI·Model Armor
  같은 탐지기와 다중 가드레일 조합 포함)을 대부분 ASR 90% 넘게 우회했다 — 대부분 원래 ASR≈0을 보고하던 방어다. 고정 공격
  문자열·약한 최적화로 방어를 평가하는 방식은 결함이 있다. → principles §14.
- **CAVEAT**: 공격에 큰 계산 예산이 들고 방어 간 ASR은 직접 비교 불가. PIGuard는 71%. 검증 3-0.

## §11. Bypassing LLM Guardrails — 문자 주입·대리 모델 전이 [MEDIUM]

- **출처**: arXiv:2504.11168 · https://arxiv.org/pdf/2504.11168 (Hackett 외, Mindgard·Lancaster, LLMSec 2025)
  "Bypassing LLM Guardrails: An Empirical Analysis of Evasion Attacks against Prompt Injection and Jailbreak Detection Systems"
- **핵심**: Emoji Smuggling 등 문자 주입이 Azure Prompt Shield·ProtectAI v1/v2·Meta Prompt Guard·NeMo Guard Jailbreak
  Detect·Vijil에서 주입·탈옥 모두 *탐지* 100% 회피. 공개 화이트박스 가드레일(ProtectAI v2)로 계산한 단어 중요도가 블랙박스
  상용 가드레일(Azure) 회피를 높였다(주입 8기법 중 7, 탈옥 8기법 중 6) — 오픈 가드 모델이 공격자의 대리 모델이 된다. → principles §14.
- **CAVEAT**: ASR은 탐지 회피율이지 다운스트림 공격 성공률이 아니다. 데이터셋 소규모(주입 476·탈옥 78), 블랙박스 대상은
  Azure 하나, 2025년 초 모델 버전, 저자가 보안 벤더 관련. 검증 3-0(한 검증자 medium).

## §12. ToolGuards — 정책을 도구별 결정론 가드 코드로 [HIGH, 단일 도메인]

- **출처**: arXiv:2507.16459 · https://arxiv.org/html/2507.16459v1 (IBM, EMNLP 2025 Industry)
  "Towards Enforcing Company Policy Adherence in Agentic Workflows"
- **핵심**: 빌드 타임에 LLM으로 정책을 도구에 매핑하고 테스트 우선·타입 검사 피드백으로 도구별 Python 가드를 생성(전문가
  검토 선택). 런타임에 각 도구 호출 직전 가드를 실행하고 위반 시 위반 규칙을 설명해 재계획을 요구. τ-bench Airlines 정책
  위반 과제에서 pass^1 0.450→0.685, pass^10 0.227→0.500(반성 기반 프롬프팅은 pass^10 0.273). → principles §15.
- **CAVEAT**: 22개 과제·한 도메인·자체 보고. 호출을 *막는* 정책만 다루며 필요한 호출을 하지 않는 생략형 위반은 못 잡는다. 검증 3-0.

## §13. OWASP Top 10 for Agentic Applications (2026) — 에이전트 위협 축 [GOLD]

- **출처**: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/ (ASI01 하위 페이지·PDF로 확인)
- **핵심**: ASI01~ASI10(목표 탈취·도구 오용·신원/권한 남용·공급망·예상치 못한 코드 실행·메모리/컨텍스트 오염·에이전트 간
  통신·연쇄 실패·인간-에이전트 신뢰 악용·불량 에이전트). 에이전트는 지시와 내용을 안정적으로 구분하지 못하므로 사용자 텍스트·
  업로드 문서·검색 결과 등 자연어 입력을 모두 비신뢰로 보고 계획·도구 호출 전에 검증하라고 권고. ASI08 대응으로 외부 정책
  엔진에 의한 계획/실행 분리, 할당량·진행 상한·서킷 브레이커 같은 피해 반경 가드레일, 고영향 도구 호출의 policy-as-code
  사전 검증. → principles §15, Phase 0 매핑 축.
- **CAVEAT**: OWASP는 "external guardrail"이라는 용어를 쓰지 않는다 — 외부 레일 매핑은 본 하네스의 해석이다. 2026판 기준. 검증 3-0.

---

## 반박·비귀속 (투명성)

> 조사·설계에서 *경계로 둔* 주장이다. 본문 근거로 쓰지 않으며 투명성을 위해 기록한다.

- **사내 게이트웨이 구현의 일반화** — Tech-Verse S04는 부분적으로 LINE 사내 LLM 게이트웨이 케이스다. 그 조직 특유의
  구현·수치·아키텍처를 *일반 원칙으로 귀속하지 않는다*. 본 하네스는 이전 가능한 코어(레일 taxonomy·OWASP 매핑·외부
  강제 원칙)만 취한다(머리말 (1)).
- **"가드레일 = 안전 달성"** — 가드레일은 위험을 *제거*하지 않는다. 방어심층으로 *줄일* 뿐이며 적응형 공격자는 개별
  레일을 우회한다(§4 SoK). "가드레일을 붙였으니 안전하다"는 주장은 쓰지 않는다.
- **보편 ASR/FPR 수치** — 특정 세팅(모델·공격 스위트·정책)의 ASR/FPR을 *보편 성능*으로 인용하는 것은 과강하다. 수치는
  세팅별 관찰값으로만 읽는다(§4 CAVEAT).
- **단일 분류기 만능론** — Llama-Guard 스타일 분류기 하나로 injection을 "닫는다"는 것은 §5(가드레일 LLM도 injectable)에
  반한다. 분류기는 *다층 중 한 레일*이다.
- **"개선 N% 보장"** — 어떤 레일·구성도 개선 폭을 보장하지 않는다. 금지한다(머리말 (2)).
- **"가드레일은 앱 코드 변경 없이 프록시 엔드포인트로 붙일 수 있다"** — deep-research 적대 검증에서 **0-3으로 반박**(NeMo
  Microservices 아키텍처 문서 근거 불충분). 설계 근거로 쓰지 않는다. 해당 문서는 보관 처리됐고 NeMo Microservices는 2026-10-01
  지원 종료, NemoGuard 명칭은 Nemotron Safety Guard로 전환 중이다(시점 민감).
- **LY 사례 수치의 일반화** — 토픽 약 73%, grounding 5/5·12/12·9/9는 그 조직·소표본 관찰값이다(§7). 목표치·기대 성능 금지.
- **LlamaFirewall·ToolGuards·문자 주입 수치의 일반화** — 모두 자체 보고·단일 벤치마크·소표본이다(§8·§11·§12). 방향(계층 조합이
  ASR을 낮추되 utility를 깎는다, 결정론 가드가 프롬프팅보다 정책 준수가 낫다, 분류기는 문자 주입에 취약하다)만 취한다.

## 방법론 — 세션 → 1차 표준·논문 접지

- **출발점**: Tech-Verse 2026 S04 "Beyond Intelligence to Safety: External AI Guardrails" 정독 → *조직 특유 구현 제거,
  전이 가능한 코어(외부-강제-우선 · 레일 taxonomy · OWASP 매핑 · ASR/FPR 적대 검증) 추출*.
- **접지**: 각 코어를 1차 표준·피어 인용 소스로 매핑 — 위험 카탈로그=OWASP LLM Top 10 2025(§1), 레일 taxonomy=NeMo
  Guardrails(§2), 분류형 레일=Llama Guard(§3), 적대 검증·지표=SoK Jailbreak Guardrails(§4), 방어심층 실무=OWASP
  Cheat Sheet(§5), 적응형·에이전트 맥락=out-of-band 적응형 평가(§6, 보강).
- **신뢰도 등급**: v0.1 — GOLD(표준·벤더 1차·피어 인용 다수) 5건 + SILVER/MEDIUM(최신 프리프린트, 보강) 1건. v0.2.0 —
  CASE·MEDIUM 1건(§7), HIGH 4건(§8·§9·§10·§12), MEDIUM 1건(§11), GOLD 1건(§13). MEDIUM은 원칙적으로 GOLD 결론을
  *구체화*할 때만 인용하되, 머리말 (4)의 예외(§7·§11을 기법 패턴의 단독 근거로, 수치는 관찰값으로만)를 따른다.
- **v0.2.0 보강 방법**: LY 기술블로그(§7) 전문 정독 → 같은 주제를 deep-research로 1차 문헌에 재구성(5축 병렬 검색·21개 출처
  fetch·주장별 3표 적대 검증, 2/3 반박 시 탈락·1건 0-3 반박) → 살아남은 주장 §8~§13을 원칙 §10~§15에 매핑. 블로그 고유 주장은
  deep-research 검증을 통과한 것이 없어 *직접 정독 결과*로만 §7에 두고, 수치는 관찰값·기법은 패턴으로 분리했다.
- **정직성·정확 귀속 가드**: 세션 사례(조직 특유) vs 1차 표준/논문(일반 근거)을 분리. 특정 프레임워크(NeMo)·모델
  (Llama Guard)의 taxonomy·인터페이스는 *개념 패턴*으로만 차용하고 특정 API·가중치를 요구하지 않는다. 수치는 세팅별
  관찰값으로 한정, "개선 N% 보장" 금지, "가드레일=위험 감소지 제거 아님"을 명기. 시점 민감성(OWASP 2025판·NeMo 문서
  개정·arXiv 프리프린트 개정 가능)을 표기한다.
