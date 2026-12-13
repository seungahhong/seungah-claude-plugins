# aeo-harness 변경 이력

| Date | Change | Reason |
|------|--------|--------|
| 2026-08-02 | 플러그인 신설 (v0.1.0) | 출발점 글의 주장을 1차 출처로 전수 대조한 결과 **토큰 상한 수치·"llms.txt가 가시성을 올린다"·"robots.txt 조용한 차단"·UA 식별이 전부 교정 대상**이었고, 그 교정 결과를 규약으로 굳힌 하네스가 필요했다 |
| 2026-10-18 | **/doctor 점검 — 설명 축약·CLAUDE.md 경량화** | v0.1.1. (1) 스킬 description 유지(`aeo-audit` 1,033자) — 2026-08-03 실측에서 짧은 대안이 더 나빠(0/8 vs 2/8) 유지 결정. (2) plugin.json description 유지(281자), marketplace.json 항목을 같은 문구로 통일, 미사용 `tags` 제거. (3) 플러그인 CLAUDE.md 4,819자 → 1,596자 — `Structure` 절 삭제(SKILL.md·references·README가 정본), 변경 이력은 이 파일로 이관, `트리거 eval 실측 (2026-08-03)` 절도 기록이라 이 파일로 이관. 트리거 평가 재실행은 미수행 |
| 2026-11-08 | /doctor 전수 점검 — README 설치 줄 + 리스팅 아이콘 | (1) README `## 설치`에 원스텝 설치 줄 `/plugin install aeo-harness --marketplace seungahhong/seungah-claude-plugins` + 2단계(marketplace add → install) 추가 — 기존 `claude plugin add`는 존재하지 않는 명령이라 교체. (2) 디렉터리 리스팅 아이콘 `.claude-plugin/icon.png`(1024×1024 PNG, 기존 frontend-harness·test-layering-harness 아이콘과 같은 톤: 네이비 그라데이션 + 밝은 도형 + #3D5AFE 포인트) 추가 — 기본 경로라 plugin.json `icon` 불필요. 기능 변경 없음·버전 유지 |
| 2026-12-13 | 전수 내용 검토 결함 수정 (v0.1.2) | 12개 검토 에이전트 보고를 파일과 대조해 객관적 결함만 수정: 개입 전후 반복 횟수를 '전후 각 2회 이상'으로 통일 · UNVERIFIED 보고 범위(T-A 적용 + T-B 결정론 검증)를 SKILL·probe·verifier에서 일치 · F6을 지지 근거에서 빼고 반대 근거로만 · Cloudflare 플랜 서술 불일치 병기 · `check_evidence.py` 등급 라벨 검사가 매치 0건으로 늘 통과하던 정규식을 수정(실제 검사·PASS) · (2차) 개입 전 기준선 측정 단계(게이트 D 직후·적용 전 acceptance-verifier)를 추가 · reach_probe.py가 재지 않는 R4 fragment·리다이렉트 체인을 '수동 확인/미측정'으로 명시 |

## 트리거 eval 실측 (2026-08-03)

`evals/trigger-eval.json` 20문항(should-trigger 8 / should-NOT 12)에 대한 실행 기록. **현재 description은 재측정 결과 유지 결정된 것이다.**

### 측정 조건이 결과를 만들었던 사고 — 먼저 기록한다

첫 실행(2026-08-02)에서는 **모든 문항이 발동률 0.00**이었고 세 번의 자동 개선 회차가 전부 동일 점수를 냈다. 쿼리에 스킬 이름을 명시한 통제 검증조차 0.00이었다.

원인은 description이 아니라 **측정 설정**이었다 — skill-creator `run_eval`의 기본값이 **타임아웃 30초 · 동시 실행 10개**인데, 단독 실행 프로브도 30초 안에 끝나지 않았다. 즉 모든 실행이 `Skill` 호출이 나오기 전에 잘렸다.

`claude -p`(2.1.220)를 직접 복제해 원시 스트림을 확인한 결과 메커니즘은 정상이었다 — `Skill` 도구가 호출되고 입력이 `{"skill": "aeo-audit-skill-…", "args": …}` 형태로 잡힌다.

### 재측정 결과 (타임아웃 240초 · 동시 실행 4개 · 문항당 2회)

| description | should-trigger | should-NOT | 합계 |
|---|---|---|---|
| **현재 (유지)** | **2/8** | 12/12 | **14/20** |
| 대안(짧게 다시 쓴 것) | 0/8 | 12/12 | 12/20 |

대안이 현재보다 나쁘므로 **바꾸지 않았다.**

### 자동 최적화도 원본을 이기지 못했다

같은 교정 설정으로 skill-creator 최적화 루프(3회, 13 train / 7 test)를 돌린 결과 **원본이 최고**였다 — iter1(원본) train 10/13 · test 4/7, iter2·iter3 각 train 8/13 · test 4/7.

**지금까지 원본을 이기려 시도한 description 후보는 5개**(자동 생성 4 + 수기 1)이고 **전부 실패**했다. 그래서 현재 description을 유지한다.

일관되게 통과하는 질의와 실패하는 질의가 갈린다:

| | 질의 유형 | 예 |
|---|---|---|
| 통과(발동률 0.50) | **문서↔코딩 에이전트 감사**로 과제를 직접 명명 | "우리 SDK 문서를 코딩 에이전트가 제대로 읽을 수 있는지 감사해줘" |
| 실패(0.00) | **증상만** 서술하고 과제를 명명하지 않음 | "문서 사이트가 JS로 렌더링돼서 그런 건지 확인", "GPTBot이 403 맞고 있는지", "마크다운으로도 서빙하는 게 좋을까" |

이 갈림이 description 문구로 메워지는 것인지는 **미해결**이다. 확인된 것은 다섯 번의 재작성이 test 점수를 올리지 못했다는 사실뿐이고, 그 이상을 주장하지 않는다.

### 이 수치를 읽는 법

- **경계는 잘 서 있다** — should-NOT 12문항이 전부 0.00이다. SEO/GEO·저장소 점수·이해 실측·머지 판정·컨텍스트 파일 작성 요청에 오발동하지 않는다.
- **발동은 약하다** — should-trigger 8문항 중 2개만 통과했고 그 둘도 발동률 0.50이다. 이건 개선 여지이지 통과 신호가 아니다.
- **이 수치는 하한이다.** 동시 실행 4개 환경에서 일부 실행이 여전히 타임아웃에 걸렸을 수 있고, 통과한 두 문항이 0.50인 것도 그 변동과 구분되지 않는다. **실제 발동률은 이보다 높을 수 있다.**
- 따라서 이 절은 "발동률 N%"를 주장하지 않는다. 주장하는 것은 **대안 대비 현재 description이 낫다**는 비교 결과 하나뿐이다.

재측정 명령(재현용):
```
python3 -m scripts.run_eval --eval-set plugins/aeo-harness/evals/trigger-eval.json \
  --skill-path plugins/aeo-harness/skills/aeo-audit \
  --runs-per-query 2 --timeout 240 --num-workers 4 --verbose
```
