# spec-driven-development 변경 이력

| 날짜 | 변경 | 내용 |
|------|------|------|
| 2026-06-25 | 플러그인 신설 | spec-driven-development(엔지니어용 실행 가능 명세=source of truth + 명세 대비 생성·자기검증 + comprehension 게이트) 멀티 에이전트 하네스. deep-research 3-vote 적대 검증 근거 + 2025+ 출처(arXiv:2602.00180 'Spec-Driven Development: From Code to Contract' + Addy Osmani 'How to write a good spec for AI agents'·'The 80% Problem in Agentic Coding', 2026-01) |
| 2026-10-18 | **/doctor 점검 — 설명 축약·CLAUDE.md 경량화** | v0.1.1. (1) 스킬 description `spec-driven-development` 839자 → 535자 — 발동 문구와 범주 경계만 남기고 절차 서술은 본문에 맡김. (2) plugin.json description 517자 → 244자, marketplace.json 항목을 같은 문구로 통일, 미사용 `tags` 제거. (3) 플러그인 CLAUDE.md 3,661자 → 1,557자 — `Structure`·`Phase 요약` 절 삭제(SKILL.md·references·README가 정본), 변경 이력은 이 파일로 이관. 트리거 평가 재실행은 미수행 |
| 2026-11-08 | /doctor 전수 점검 — README 설치 줄 + 리스팅 아이콘 | (1) README `## 설치`에 원스텝 설치 줄 `/plugin install spec-driven-development --marketplace seungahhong/seungah-claude-plugins` + 2단계(marketplace add → install) 추가 — 기존 `claude plugin add`는 존재하지 않는 명령이라 교체. (2) 디렉터리 리스팅 아이콘 `.claude-plugin/icon.png`(1024×1024 PNG, 기존 frontend-harness·test-layering-harness 아이콘과 같은 톤: 네이비 그라데이션 + 밝은 도형 + #3D5AFE 포인트) 추가 — 기본 경로라 plugin.json `icon` 불필요. 기능 변경 없음·버전 유지 |
| 2026-12-13 | 전수 내용 검토 결함 수정 (v0.1.2) | 12개 검토 에이전트 보고를 파일과 대조해 객관적 결함만 수정: 모든 검증 분기에서 conformance.md에 Verdict를 쓰고 보고 머리말을 [SDD {완료|보정 필요}]로 · spec-implementer의 comprehension 게이트 주체를 spec-verifier로 정정 · evals 근거 현행화 |
