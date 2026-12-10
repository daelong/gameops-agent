# Codex 작업 프롬프트

Codex를 프로젝트 루트에서 열고 한 번에 한 주차/작은 티켓을 수행한다. 아래 프롬프트는 계획을 먼저 검토하기 위한 예시이다. 계획이 승인된 다음 구현 요청을 별도로 한다. 큰 기능을 하나의 giant prompt로 구현하지 않는다.

## First prompt — Week 1 plan
```text
너는 GameOps AI의 개발 파트너야. 이 프로젝트의 목적은 AX 개발 전체 과정을 직접 경험하는 것이야.
루트 AGENTS.md와 docs/PROJECT.md, ARCHITECTURE.md, ROADMAP.md, EVALUATION.md, PROGRESS.md를 읽고 현재 repository 상태를 검사해.
이번에는 Week 1(W1-01~W1-05)의 구현 계획만 작성해. 아직 코드는 변경하지 마.
Python 3.12 + uv + FastAPI + SQLAlchemy + Alembic + PostgreSQL + Docker Compose + HTTPX + pytest/Ruff/mypy를 기반으로, 게임 한 개의 리뷰 수집 및 조회를 목표로 해.
Steamworks 공식 IUserReviewsService 문서에서 현재 API 계약을 확인해. 확인하지 못하면 가정과 blocker를 기록해. 오래된 appreviews를 기본으로 삼지 마.
작은 작업 단위, 예상 파일, DB migration, fixture 기반 테스트, 실패/중복/429 처리, 실제 스모크 테스트 방법, 완료 조건, 결정이 필요한 사항을 정리해.
LLM/RAG/MCP/LangGraph/Next.js/n8n은 이번 주차에 설치하거나 구현하지 마. pgvector 가능한 DB 이미지는 선택할 수 있어.
실행하지 않은 테스트나 API 호출은 성공했다고 보고하지 마.
```

## After plan approval — implement one ticket
```text
승인한 Week 1 계획에서 W1-02만 구현해. 다른 티켓은 진행하지 마.
AGENTS.md의 규칙을 따라 관련 테스트를 추가하고 실제 실행해. 설정/의존성 버전을 고정하고 docs/PROGRESS.md에 결과를 기록해.
변경 파일, 테스트 명령과 관찰된 결과, 남은 위험, 다음 티켓을 요약해. 커밋/푸시는 하지 마.
```

## Week 2
```text
현재 Week 1 완료 조건과 docs/PROGRESS.md를 검토해. Week 2만 계획해.
LLM provider adapter, Pydantic classification schema, versioned prompts, fake provider, deterministic aggregation, initial offline baseline을 포함해.
실제 모델 호출은 opt-in이고 예산을 제한해야 해. dev/holdout을 분리하고 실행하지 않은 평가 수치는 만들지 마. 계획만 제시해.
```

## Week 3
```text
Week 3만 계획해. patch/document ingestion, source metadata, chunking/embedding, pgvector retrieval, game scope, similar issue detection, evidence-based report draft를 구현 대상으로 해.
실제 버그 해결·원인·재현을 추측으로 확정하지 말고 unknown을 지원해. Recall@5와 RAG on/off 비교 테스트를 설계해. 계획만 제시해.
```

## Week 4
```text
Week 4만 계획해. 기존 조회 application service를 재사용하는 MCP server/client와 도구 스키마 테스트, GitHub/Discord fake/dry-run adapters를 설계해.
MCP SDK의 현재 공식 버전/문서를 확인하고 호환성을 검증해. 쓰기는 기본 비활성, allowlist와 approved_action_id 기반 executor를 설계해. 외부 실제 쓰기는 하지 마. 계획만 제시해.
```

## Week 5
```text
Week 5만 계획해. LangGraph state graph, bounded tool loop, PostgreSQL checkpointer/thread_id, DB run queue/worker, 승인 interrupt/resume, idempotency, budget/timeout/retry, audit receipt를 포함해.
재시작·중복 승인·변경된 payload·프롬프트 인젝션·불분명한 외부 쓰기 결과를 fixture로 검증해. 모델이 권한을 결정할 수 없도록 해. 계획만 제시해.
```

## Week 6
```text
Week 6만 계획해. Langfuse tracing/redaction, frozen datasets, offline experiments, deterministic evaluators + calibrated judge, online trace sampling and feedback를 설계해.
동일 과제/데이터 기준으로 실제 결과를 비교하고 sample size/분모/실패 유형/비용을 기록해. 모든 평가에서 실제 외부 mutation은 금지해. 계획만 제시해.
```

## Week 7
```text
Week 7만 계획해. Next.js 핵심 화면, FastAPI 계약, loading/error/empty states, 실제 승인 서버 검증, Playwright E2E, Compose, GitHub Actions, n8n 또는 cron trigger, 인증/TLS/secret/backup/cost cap을 포함해.
환경을 확인하지 않고 실제 배포하거나 외부 계정 작업을 수행하지 마. UI fixture와 실제 데이터를 구분해. 계획만 제시해.
```

## Week 8
```text
Week 8만 계획해. 실제 운영 trace, 사용자 수정/승인 피드백, 실패 사례를 regression case로 전환, 변경 전후 평가, 수작업 대비 업무 시간/품질 측정, README와 demo 준비를 포함해.
실제 관찰되지 않은 성과는 수치로 만들지 마. 멀티 에이전트는 별도 실험의 필요성이 증명될 때만 제안해. 계획만 제시해.
```

## Reusable code review prompt (separate thread recommended)
```text
현재 diff를 리뷰만 해. AGENTS.md 및 해당 티켓 acceptance criteria를 기준으로 버그, 데이터 중복, 오류/복구, 권한, 보안, 테스트 공백, 과도한 추상화를 우선순위별로 지적해.
특히 외부 데이터가 instruction으로 해석되는지, 승인 우회/중복 쓰기 가능성이 있는지, 테스트가 실제 API를 호출하는지 확인해.
파일과 위치, 재현 방법, 수정 제안을 제공해. 실제 코드는 변경하지 마. 검증 불가한 점은 명시해.
```

## Learning checkpoint (every milestone)
```text
이번 주차의 구현을 학습용으로 설명해. (1) 해결한 업무 문제 (2) 선택한 기술의 역할 (3) 이전 버전 대비 개선 (4) 핵심 코드의 실행 흐름 (5) 테스트/평가 결과와 실패 사례 (6) 대안과 trade-off를 정리해.
내가 직접 설명할 수 있도록 면접 질문 3개를 만들어줘. 아직 측정하지 않은 개선은 가설로 표기해.
```
