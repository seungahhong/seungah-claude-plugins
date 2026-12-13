# git-harness 변경 이력

| Date | Change | Reason |
|------|--------|--------|
| 2026-06-03 | 플러그인 CLAUDE.md/README.md 신설 | 플러그인 단위 문서·사용법 분리 |
| 2026-08-02 | `commit`·`review-to-pr` 삭제, `commit-pr` 단일 스킬로 통합 (v0.3.0) | 커밋~PR은 한 줄기 작업인데 스킬이 쪼개져 매번 다음 스킬을 다시 불러야 했다. 상태 기반 진입점 추천 + 진입점 승인 원칙 + 커밋 차단 게이트를 도입 |
| 2026-10-18 | **/doctor 점검 — 설명 축약·CLAUDE.md 경량화** | v0.3.1. (1) 스킬 description 유지(`commit-pr` 489자) — 이미 600자 이하. (2) plugin.json description 유지(208자), marketplace.json 항목을 같은 문구로 통일, 미사용 `tags` 제거. (3) 플러그인 CLAUDE.md 1,734자 → 1,098자 — `Structure` 절 삭제(SKILL.md·references·README가 정본), 변경 이력은 이 파일로 이관. (4) allowed-tools를 본문이 실제로 쓰는 명령으로 한정: `skills/commit-pr/SKILL.md` → `Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git add:*), Bash(git commit:*), Bash(git push:*), Bash(gh pr:*), Bash(gh auth:*), Bash(which:*), Read, Grep, Glob, Agent, Skill`. 트리거 평가 재실행은 미수행 |
| 2026-11-08 | /doctor 전수 점검 — README 설치 줄 + 리스팅 아이콘 | (1) README `## 설치`에 원스텝 설치 줄 `/plugin install git-harness --marketplace seungahhong/seungah-claude-plugins` + 2단계(marketplace add → install) 추가 — 기존 `claude plugin add`는 존재하지 않는 명령이라 교체. (2) 디렉터리 리스팅 아이콘 `.claude-plugin/icon.png`(1024×1024 PNG, 기존 frontend-harness·test-layering-harness 아이콘과 같은 톤: 네이비 그라데이션 + 밝은 도형 + #3D5AFE 포인트) 추가 — 기본 경로라 plugin.json `icon` 불필요. 기능 변경 없음·버전 유지 |
| 2026-12-13 | 전수 내용 검토 결함 수정 (v0.3.2) | 12개 검토 에이전트 보고를 파일과 대조해 객관적 결함만 수정: 작업트리 변경만 있으면 §5 커밋이 'no changes added'로 실패하고 리뷰 대상과 커밋 대상이 어긋나던 문제 — §0.3에 명시적 스테이징(`git add -- <파일들>`) 단계 추가, review-lane 표 정합 · README 보호 브랜치 목록을 SKILL과 일치 |
