# org-transformation-harness 변경 이력

| 날짜 | 변경 | 내용 |
|------|------|------|
| 2026-07-21 | 플러그인 신설 (v0.1.0) | 조직 전환 진단·실행계획 인터랙티브 하네스. 4단계(현행 진단 → 목표 구체화 문진 → 간극·실행계획 → 적대적 검증·공유 요약) + 4 에이전트(opus). 메타 프롬프팅 기법으로 시드 인터뷰 프롬프트를 깎아낸 뒤 그 프롬프트를 하네스로 승격. `/deep-research`(6각도)로 2023~2026 1차 문헌 적대 검증 — DORA 2024/2025(PRIMARY)·조직 진단 학술지·Cagan Transformed/Team Topologies·Kotter·WSJF/RICE. 정직성: 은탄환/'N% 개선' 금지·목표 임의 정의 금지·AI 도입 체감≠시스템 성과(DORA)·'GenAI 파일럿 95% 실패' 반박 수치 미인용·quick-wins/additive-first는 report-only 정직 표기·제안만·점수화 안 함. deep-research synthesize 에이전트 중단으로 dossier는 검증 통과 claim(6 소스 블록)으로 직접 구성. |
| 2026-10-18 | **/doctor 점검 — 설명 축약·CLAUDE.md 경량화** | v0.1.1. (1) 스킬 description 유지(`org-transformation` 575자) — 이미 600자 이하. (2) plugin.json description 1,441자 → 265자, marketplace.json 항목을 같은 문구로 통일, 미사용 `tags` 제거. (3) 플러그인 CLAUDE.md 4,229자 → 1,991자 — `Structure`·`4단계 Phase 요약` 절 삭제(SKILL.md·references·README가 정본), 변경 이력은 이 파일로 이관. 트리거 평가 재실행은 미수행 |
| 2026-11-08 | /doctor 전수 점검 — README 설치 줄 + 리스팅 아이콘 | (1) README `## 설치`에 원스텝 설치 줄 `/plugin install org-transformation-harness --marketplace seungahhong/seungah-claude-plugins` + 2단계(marketplace add → install) 추가 — 기존 `claude plugin add`는 존재하지 않는 명령이라 교체. (2) 디렉터리 리스팅 아이콘 `.claude-plugin/icon.png`(1024×1024 PNG, 기존 frontend-harness·test-layering-harness 아이콘과 같은 톤: 네이비 그라데이션 + 밝은 도형 + #3D5AFE 포인트) 추가 — 기본 경로라 plugin.json `icon` 불필요. 기능 변경 없음·버전 유지 |
| 2026-12-13 | 전수 내용 검토 결함 수정 (v0.1.2) | 12개 검토 에이전트 보고를 파일과 대조해 객관적 결함만 수정: 불변식 '모든 목표·할 일에 트레이드오프+안티패턴'을 gap-planner·vision-elicitor 출력 표에 열로 반영 · evals의 존재하지 않는 trigger-eval 인용 삭제 |
