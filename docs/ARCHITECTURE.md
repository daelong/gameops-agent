# 기술 설계 — GameOps AI

## 1. 설계 결정
모듈형 모놀리스 + 동일 레포의 웹 앱. Python 서비스와 PostgreSQL부터 시작한다. 초기 CLI/API, 이후 별도 worker 프로세스와 웹 UI를 추가한다. 초기에는 Redis, Celery, Kubernetes, 별도 벡터 DB, 다중 LLM 프레임워크를 도입하지 않는다.

| Layer | 선택 |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.x, Alembic, HTTPX, uv |
| Data | PostgreSQL + pgvector; 임베딩 모델 및 차원 기록 |
| AI | OpenAI API (모델/임베딩 ID 환경설정), 직접 SDK 먼저; 필요시 LangChain 모듈 |
| Runtime | LangGraph + 자체 Python 정책/도구/재시도/예산, PostgreSQL checkpointer |
| Tools | 공식 MCP Python SDK, GitHub REST API, Discord webhook, Steam API |
| Frontend | Next.js, TypeScript, pnpm, Tailwind CSS, shadcn/ui, Recharts |
| Quality | pytest, Ruff, mypy, ESLint, Playwright; Langfuse, RAGAS 선택 |
| Ops | Docker Compose, GitHub Actions, n8n(또는 cron), AWS EC2 등 단일 호스트 |

정확한 패키지 버전은 호환성 확인 후 lockfile에 고정한다. 현재 공식 문서와 실제 스모크 테스트를 근거로 의존성을 결정한다. Codex는 개발 도구이며 GameOps 런타임의 LLM 호출은 별도의 애플리케이션 API 자격 증명과 비용을 사용한다.

## 2. 목표 폴더 구조 (한 번에 만들지 않음)
```text
gameops-ai/
├── AGENTS.md
├── README.md
├── docs/
├── apps/
│   ├── api/
│   │   ├── pyproject.toml
│   │   ├── uv.lock
│   │   ├── alembic/
│   │   ├── src/gameops/
│   │   │   ├── api/           # HTTP routes, schemas, auth
│   │   │   ├── core/          # config, policy, logging
│   │   │   ├── domain/        # typed entities, domain rules
│   │   │   ├── db/            # ORM, repositories
│   │   │   ├── ingestion/     # Steam and document ingestion
│   │   │   ├── analysis/      # classification, metrics, reports
│   │   │   ├── llm/           # provider adapter, prompts
│   │   │   ├── knowledge/     # indexing/retrieval
│   │   │   ├── tools/         # shared application services/adapters
│   │   │   ├── mcp/           # MCP server/client
│   │   │   ├── agent/         # graph, state, approval, budget, recovery
│   │   │   ├── jobs/          # durable run queue and worker
│   │   │   └── observability/ # traces and redaction
│   │   └── tests/
│   └── web/                   # Next.js (Week 7 or earlier thin UI)
├── evals/                     # synthetic examples, runners, schemas
├── workflows/                 # n8n exported config without secrets
├── infra/                     # compose/deployment support
├── .github/workflows/
├── compose.yaml
└── .env.example
```
실제 평가 데이터와 외부 API 응답 원본은 필요 최소한으로 로컬/접근제한 저장소에 보관한다. 공개 레포에는 synthetic 또는 허용된 비식별 예시만 둔다.

## 3. 데이터 모델 (초기 제안)
| Table | 핵심 필드 |
|---|---|
| games | id, steam_app_id unique, name, enabled |
| reviews | id, game_id, external_review_id, text, language, voted_up, created_at, updated_at, content_hash; unique(game_id, external_review_id) |
| ingestion_runs | id, game_id, cursor, status, started_at, ended_at, counts, filter/window |
| review_analyses | review_id, content_hash, model_id, prompt_version, primary_category, sentiment, summary, evidence, status; unique version identity |
| documents | id, game_id, source_url, title, published_at, version, content_hash |
| document_chunks | id, document_id, text, chunk_index, embedding, embedding_model, metadata |
| issue_candidates | id, game_id, title, category, priority, evidence_ids, status, fingerprint |
| reports | id, candidate_id, content_json, version, payload_hash |
| agent_runs | id, game_id, thread_id, status, graph_version, trace_id, budget, timestamps |
| approvals | id, run_id, actor_id, action_type, payload_hash, destination, status, expires_at |
| action_executions | id, approval_id, idempotency_key unique, state, remote_ref, last_error |
| eval_scores | id, run_id or experiment_id, metric, score, evaluator_version, sample_id |

UTC storage and explicit display timezone. Normalize external IDs to strings when necessary. No unnecessary author identifiers. Source metadata and versioning allow retrieval and evaluation reproducibility.

W1-03 uses synchronous SQLAlchemy and psycopg with PostgreSQL 17. The application owns one engine and pool and creates a new ORM session per unit of work. Write operations use `sessionmaker.begin()` for commit or rollback. The initial Alembic migration creates `games`, `reviews`, and `ingestion_runs`. Reviews use a composite unique constraint on `(game_id, external_review_id)` and an index on `(game_id, language, created_at)`. The ingestion history index is `(game_id, started_at)`. The pgvector image provides the extension for the Week 3 schema.

## 4. API contract (v1 proposals)
| Method / path | Purpose |
|---|---|
| GET /healthz | liveness |
| GET /readyz | DB connectivity via `SELECT 1` using application credentials (200 or 503) |
| POST /api/v1/games | register game |
| GET /api/v1/games | list games |
| POST /api/v1/games/{id}/ingestions | bounded ingestion job |
| GET /api/v1/games/{id}/reviews | paginate/filter |
| POST /api/v1/games/{id}/analyses | analysis job |
| GET /api/v1/games/{id}/metrics | time/language/sample counts |
| POST /api/v1/games/{id}/documents | ingest provided text and source metadata |
| GET /api/v1/games/{id}/issues | list candidates |
| POST /api/v1/agent-runs | enqueue analysis; return run ID |
| GET /api/v1/agent-runs/{id} | status, evidence, trace ref |
| POST /api/v1/approvals/{id}/decision | authorized approve/reject, expected payload hash |
| GET /api/v1/evaluations | offline experiments/online sample scores |

Long jobs use 202 + run ID and polling. Week 1 may use synchronous bounded CLI ingestion with a fake provider. Before durable agent runtime, introduce a separate worker and DB-backed job state with claim lease and recovery. One worker first; unique run keys and transactional transitions prevent overlap. Avoid relying on FastAPI BackgroundTasks for durable work. Authenticate any remotely deployed app; do not expose MCP or database directly to public internet.

## 5. Runtime flow
```mermaid
flowchart TD
  A[Manual or scheduled run] --> B[Collect and normalize reviews]
  B --> C[Classify and aggregate]
  C --> D[Retrieve related patches and existing issues]
  D --> E{Enough evidence?}
  E -->|No| F[Needs investigation]
  E -->|Yes| G[Draft report and check duplicate]
  G --> H{Valid and new?}
  H -->|No| F
  H -->|Yes| I[Persist exact payload and interrupt]
  I --> J{Authorized decision}
  J -->|Reject| K[Record rejection]
  J -->|Approve| L[Execute guarded idempotent write]
  L --> M[Notify if included in approval]
  M --> N[Persist and evaluate]
  F --> N
  K --> N
```

Use deterministic nodes for collection, aggregation, score calculation, validation and write policy. Model chooses only bounded read actions when evidence is missing. Node state includes run_id, game_id, window, evidence IDs, draft version, approvals, step count, spend, errors and action receipts. Persistent checkpointer + thread_id support interrupts and restart/resume; side effects still require explicit idempotency/reconciliation. Example limits configurable: 3 read tool rounds, 2 transient retries, timeout per request, cost ceiling and manual review on exhaustion. Approved payload includes destination, title/body, and notification scope. An ambiguous GitHub timeout after server-side creation is reconciled via a deterministic marker in issue body and stored action ID; do not retry blindly. Discord delivery may be uncertain; record failure/unknown separately, avoid automatic duplicate notification.

## 6. Tool contracts
- `get_reviews(game_id, start, end, limit)` -> review IDs and text (read-only)
- `search_knowledge(game_id, query, top_k)` -> document/chunk IDs, source, relevance
- `search_existing_issues(game_id, query, top_k)` -> existing candidate/remote references
- `create_issue(approved_action_id)` -> remote issue ID/URL or dry-run result; server checks approval, allowlist, exact payload and idempotency
- `notify_discord(approved_action_id)` -> delivery status; same policy

Use one application service implementation for direct calls and MCP wrappers. Start with read-only MCP in Week 4. MCP is a protocol, not a permission system. External write tools are disabled by default and only connected to the approved action executor, not freely callable by the model. Test actual MCP discovery/invocation against local fixture server. No arbitrary URL, SQL or shell execution.

## 7. Data sourcing / security
Steamworks official docs (checked 2026-12-10): https://partner.steamgames.com/doc/webAPI/IUserReviewsService . Current replacement is `GET https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/` with `input_json`, enum filters, and cursor pagination. Public access is documented without a key, with lower rate limits. Use explicit date/language/filter, handle 429, set page/review caps and stop on empty/repeated cursor; verify actual response and current access/terms at implementation. Avoid obsolete `/appreviews` as the default. On unavailable live access, use sanitized fixtures and mark ingestion as mock. Public patch notes can begin as manually curated text + source URLs; automate only permitted sources later. Respect source policies and do not mirror full review dumps publicly.

Default secrets configuration names (placeholders only): `DATABASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_EMBEDDING_MODEL`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, `GITHUB_TOKEN`, `GITHUB_ALLOWED_REPO`, `DISCORD_WEBHOOK_URL`, `DRY_RUN=true`, `MAX_RUN_COST_USD`. Keep client-side env free of secrets. Use least privilege, scoped test repo credentials and redacted traces. Production deploy requires auth, TLS, backup and spend caps.

## 8. Official references
- Steam reviews: https://partner.steamgames.com/doc/webAPI/IUserReviewsService
- LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- LangGraph interrupts: https://docs.langchain.com/oss/python/langgraph/interrupts
- MCP Python SDK: https://py.sdk.modelcontextprotocol.io/
- Langfuse evaluation: https://langfuse.com/docs/evaluation/overview
- Codex iterative workflow: https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex
