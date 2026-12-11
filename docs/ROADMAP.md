# 8주 개발 로드맵

가정: 1인 개발 + Codex, 주 8–12시간 정도의 목표(경험과 환경에 따라 조정). 각 주의 완료 조건을 먼저 확인하고 작은 PR 단위로 진행한다. 아래 시간·지표는 계획이며 실적이 아니다. 8주에 모든 기능이 완료되지 않더라도 단일 게임의 안전한 전체 흐름과 평가를 우선한다.

| 주차 | 목표 | AX 학습 영역 | 산출물 |
|---|---|---|---|
| 1 | 데이터 수집 기반 | 업무 분석, Backend, Data | 수집기, DB, 테스트 |
| 2 | LLM 분석 | Prompt, Structured Output, Offline Eval | 분류기, baseline |
| 3 | 지식 검색과 후보 | Context, RAG, dedup | 근거 리포트, retrieval eval |
| 4 | Tool & MCP | Tool Engineering, 시스템 연동 | MCP server/client, dry-run |
| 5 | Agent Harness | Orchestration, State, Approval, Recovery | LangGraph end-to-end |
| 6 | 평가 및 관측 | Offline/Online Eval, Tracing | 실험 리포트, 안전 테스트 |
| 7 | 서비스 배포 | Frontend, DevOps, Automation | UI, CI, 배포 |
| 8 | 운영 및 개선 | LLMOps, Business KPI | 운영 기록, 개선 실험, 포트폴리오 |

## Week 1 — Foundation & ingestion
- [ ] W1-01 업무 분석 및 게임 선정, 수동 처리 baseline 측정 방법 기록.
- [ ] W1-02 uv + Python 프로젝트, FastAPI health/readiness, env, Ruff/mypy/pytest, GitHub Actions 기본 CI.
- [ ] W1-03 Docker Compose PostgreSQL(pgvector 가능 이미지), SQLAlchemy/Alembic, games/reviews/ingestion_runs 모델. 구현과 네이티브 PostgreSQL 검증 완료. Compose 기동과 원격 CI 확인 대기.
- [ ] W1-04 Steam adapter: 공식 API 계약, HTTPX, pagination, retry/timeout/rate limit/caps, normalize/upsert. fake fixture 우선.
- [ ] W1-05 CLI 또는 API로 game 등록·수집·조회; 사용법 및 소량의 실제 스모크 테스트(가능할 때).
**완료:** fresh clone에서 DB/서버 기동, 마이그레이션, 합성 fixture 수집과 재수집 시 중복 0, 실패 처리 테스트. API 접근이 가능하면 실제 리뷰 소량 수집 후 범위/시각 기록. 실패하면 mock 명시. 게임 하나와 언어 범위 확정.
**Demo:** 리뷰 수집 결과가 DB에 저장되고 조회된다. 태그 후보 `v0.1.0`.

## Week 2 — LLM analysis & baseline
- [ ] W2-01 분류 taxonomy, Pydantic 결과, prompt v1, 모델 adapter + fake provider.
- [ ] W2-02 배치 분류, 입력 길이/비용 제한, 버전 관리, content hash 기반 재분석 방지.
- [ ] W2-03 SQL/Python 통계(추천 비율과 텍스트 감성 분리), 분석 조회 API.
- [ ] W2-04 라벨 가이드, dev/holdout 분리, deterministic baseline과 LLM 분류 실험.
**완료:** 분류/요약/집계 재현 가능, 잘못된 출력 처리, 첫 실제 측정값 기록(또는 키 없는 경우 mock임을 명시). 최소 30개 dev 라벨 + holdout 초안, 최종 비교용 holdout 미사용.
**Demo:** 동일 리뷰 집합의 유형별 통계와 평가 결과. `v0.2.0`.

## Week 3 — Context & RAG
- [ ] W3-01 패치 노트·매뉴얼·기존 테스트 이슈를 출처/날짜와 함께 curate.
- [ ] W3-02 chunk/embedding/pgvector, 모델/차원 고정, game-scoped top-k 검색.
- [ ] W3-03 유사 리뷰/이슈 검색 및 중복 후보; 규칙 기반 priority.
- [ ] W3-04 근거 기반 보고서 초안, no-evidence fallback, retrieval eval.
**완료:** 실제 문서 또는 허용된 fixture 검색, 출처 및 evidence ID 포함 리포트 생성, Recall@5 측정과 RAG on/off 비교. 패치 해결 여부를 추정으로 확정하지 않음.
**Demo:** 특정 불만이 관련 패치와 기존 이슈에 연결된다. `v0.3.0`.

## Week 4 — Tools & MCP
- [ ] W4-01 Tool 인터페이스/권한/JSON schema; 기존 조회 서비스를 재사용.
- [ ] W4-02 로컬 MCP server/client; get_reviews/search_knowledge/search_existing_issues discovery/contract test.
- [ ] W4-03 GitHub issue/Discord adapter, fake + dry-run, allowlist, action receipt 데이터 모델.
- [ ] W4-04 승인된 action ID 전용 write service 설계; 실제 쓰기 비활성 상태로 테스트.
**완료:** MCP 도구를 실제 로컬 client로 호출, 오류 계약 테스트. GitHub/Discord는 기본 dry-run으로 payload 확인; 모델은 외부 쓰기 직접 호출 불가.
**Demo:** 읽기 도구와 업무 초안 payload. `v0.4.0`.

## Week 5 — Harness & agent execution
- [ ] W5-01 먼저 결정론적 workflow, 필요 구간에 bounded LLM tool choice + LangGraph state.
- [ ] W5-02 PostgreSQL checkpoint/thread ID, DB run queue + worker, run status/trace ID.
- [ ] W5-03 interrupt, approval exact payload hash, approve/reject/edit/reapproval, 서버 측 auth.
- [ ] W5-04 action idempotency, timeout/retry/budget/step caps, ambiguous remote outcome reconciliation.
- [ ] W5-05 injection, permission, no-evidence, restart/resume, duplicate side effect tests; 본인 테스트 레포 실제 실행은 명시 승인 후만.
**완료:** end-to-end dry-run 성공. 승인 전 외부 쓰기 0, 거절·변경·만료 시 차단, 재개 및 중복 테스트 통과. 실제 API 자격 증명과 승인 확보 시 테스트 Issue 1개 생성하고 receipt 확인.
**Demo:** 승인 대기 → worker 재시작 → 승인 → 이슈 등록/시뮬레이션. `v0.5.0`.

## Week 6 — Evaluation & observability
- [ ] W6-01 Langfuse tracing/metadata/redaction, evaluator adapters.
- [ ] W6-02 실제 라벨 데이터셋 100개 내외 목표; group/time split, holdout freeze; RAG/agent task fixtures.
- [ ] W6-03 baseline vs RAG vs harness 비교, 오류 유형별 분석; cost/latency 표.
- [ ] W6-04 safety regression tests; online sampling/evaluation job, human correction capture.
**완료:** 버전 고정된 평가 보고서(표본 수, 분모, 실제 값, 한계), trace 확인, live 또는 mock trace 구분. 실패 사례를 다음 dev regression dataset으로 추가하며 기존 holdout 오염 금지.
**Demo:** 동일 과제를 여러 버전으로 실행한 성능 비교. `v0.6.0`.

## Week 7 — UI, deployment & scheduling
- [ ] W7-01 Next.js: Dashboard/Games/Reviews/Issues/Approvals 우선, Agent run/Evals는 단순 표.
- [ ] W7-02 API integration 및 loading/empty/error states, approval auth/CSRF 등 방식에 맞춘 안전 처리.
- [ ] W7-03 Playwright E2E, Docker Compose, GitHub Actions CI.
- [ ] W7-04 단일 호스트 배포(예: AWS EC2) 또는 로컬 운영; TLS/auth/secrets/backups/spend caps. n8n 또는 cron은 실행 요청 트리거만 담당, 중복 job 방지.
**완료:** fresh setup, 핵심 E2E, 인증된 서비스(또는 로컬 한정)에서 예약 실행 및 승인 화면 사용. 실제 배포 못 했으면 사유 기록.
**Demo:** 웹 관제센터에서 리뷰 분석부터 승인까지. `v0.7.0`.

## Week 8 — Operate, learn, portfolio
- [ ] W8-01 실제 리뷰 입력을 여러 날 처리, 운영 trace sample/feedback/비용 기록.
- [ ] W8-02 실패 유형 분석, 수정 → offline regression → 재배포 1회 이상.
- [ ] W8-03 같은 과제의 수작업 vs AI+검토 시간 측정, 품질 차이/한계 기록.
- [ ] W8-04 README 아키텍처, ADR, demo video/screenshot, 실제 eval 표, 실패 사례와 개선 PR, secrets 검토.
**완료:** end-to-end 재현, 실제 측정 결과 또는 실행 불가 범위 공개. 운영 표본 부족 시 추가 운영 필요로 표기. `v1.0.0`은 완료 조건 충족 시만.
**선택 확장:** multi-agent, runtime skills, multi-game, 모델 라우팅은 baseline 대비 효과가 있을 때 다음 milestone.
