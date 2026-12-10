# Progress log

Current milestone: Week 1 — W1-01 완료. 수동 기준선 측정은 미실행.

## 2026-12-10 · W1-01 게임 선정과 수동 기준선

대상은 Hades II(Steam App ID `1145350`)의 영어(`english`) 공개 리뷰로 확정했다. 기준선은 운영자 한 명이 Steam 상점에서 리뷰를 찾아 읽고, 리뷰별 주 이슈 유형을 기록하는 데 걸린 시간이다. 표본은 실행당 서로 다른 리뷰 20건이다. [Steam 상점](https://store.steampowered.com/app/1145350)

### 측정 절차

1. **준비.** 타이머와 빈 기록표를 준비하고 날짜 범위를 정한다. 첫 실행의 기본 범위는 Steam에 표시된 작성일 기준으로 오늘을 제외한 최근 7일이다. 시작일·종료일, 측정 시각과 사용 시간대를 기록한다.
2. **찾기.** 빈 브라우저 탭에서 타이머를 시작한다. Steam 상점의 Hades II 리뷰로 이동해 영어와 최신순을 적용한다. 정한 기간에 작성된 리뷰 중 표시 순서대로 서로 다른 20건을 선택한다. 추천과 비추천, 짧거나 판단하기 어려운 리뷰도 표본에 포함한다. 같은 리뷰가 다시 보이면 건너뛴다. 선택한 리뷰 20건의 순서와 링크를 로컬 기록표에 적으면 첫 구간을 끝낸다.
3. **읽기.** 선택한 순서대로 리뷰 본문을 끝까지 읽고, 20번째 리뷰를 다 읽으면 두 번째 구간을 끝낸다. 페이지 로딩과 본문 펼치기에 걸린 시간도 해당 구간에 포함한다.
4. **분류.** 프로젝트의 주 이슈 유형 중 리뷰당 하나를 직접 선택한다. 여러 이슈가 있으면 글쓴이가 가장 강조한 이슈를 선택하고, 주 이슈를 판단할 근거가 부족하면 `insufficient_evidence`를 기록한다. 필요한 재읽기와 분류 결과 입력 시간을 포함해 20번째 결과를 기록한 시점에 타이머를 멈춘다. [프로젝트 명세의 분류 기준](PROJECT.md#4-도메인-분류-및-보고서)
5. **기록.** 세 구간의 소요 시간을 초 단위로 기록한다. 총 시간은 세 구간의 합이고, 완료한 실행의 건당 시간은 총 시간을 20으로 나눈 값이다. 업무 외 중단만 타이머에서 제외하고 중단 사유를 기록한다. 목록 끝이나 범위 시작일보다 오래된 리뷰까지 확인해도 20건에 못 미치면, 확보 건수와 사유를 남기고 해당 실행을 `미완료`로 표시한다.

| 측정 상태 | 표본 목표 | 처리 건수 | 찾기(초) | 읽기(초) | 분류(초) | 총 시간(초) | 건당 시간(초) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 미실행 | 20 | — | — | — | — | — | — |

실행 후 이 문서에는 기간·언어·정렬, 측정일, 구간별 시간, 분류별 건수, 중단·누락 사유를 기록한다. 리뷰별 링크와 분류 결과는 로컬 기록표에만 두고 Git에는 집계만 남긴다. 이후 AI+사람 검토 시간과 비교할 때는 동일한 리뷰 20건과 분류 기준을 적용하고, 원문이 수정되거나 사라진 경우 차이를 기록한다.

문서 점검에서 `git diff --check`가 통과했고, 변경 범위는 `docs/PROGRESS.md` 한 파일로 확인했다.

## Decisions to validate
- Repository: `gameops-ai` (suggested, not reserved).
- Weekly capacity is still to be confirmed.
- Modular monolith, PostgreSQL/pgvector, Python/Next.js, OpenAI runtime model, LangGraph/MCP/Langfuse phased rollout.
- Current Steam API reference checked 2026-12-10; actual connectivity and data terms to verify in Week 1.
- All integrations dry-run by default; external writes restricted to owned test resources and exact-payload approval.

## Milestone record template
- Date / milestone / ticket:
- Goal / acceptance criteria:
- Decisions and alternatives:
- Files changed:
- Commands executed and observed results:
- Eval dataset/model/prompt/graph version and measured results (if any):
- Known limitations / blockers / security notes:
- Next task:
