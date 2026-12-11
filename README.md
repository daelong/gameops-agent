# GameOps AI

**Agentic AI Platform for Game Live Operations**

Steam 공개 리뷰와 패치 노트를 분석하고, 근거가 포함된 운영 이슈를 생성하여 사람의 승인 후 테스트용 GitHub 저장소에 등록하는 AX 학습 프로젝트입니다. 실제 게임사의 공식 서비스가 아닙니다.

## Goals

- 리뷰 수집 → 분류 → 검색 → 이슈 초안 → 승인 → 외부 실행 → 평가의 전 과정을 구현한다.
- 단순한 Python 파이프라인을 출발점으로 RAG, MCP, Harness, Eval, LLMOps를 단계적으로 추가한다.
- 기술을 추가할 때마다 동일한 평가 데이터와 실행 기록으로 필요성과 효과를 설명한다.

## Status

**Week 1 · W1-03.** PostgreSQL 개발 환경과 초기 스키마, FastAPI의 `GET /readyz`를 추가했습니다. 검증 결과는 [진행 기록](docs/PROGRESS.md)에 있습니다.

## 로컬 실행

[uv 설치 안내](https://docs.astral.sh/uv/getting-started/installation/)에 따라 uv를 설치한 뒤 저장소 루트에서 실행합니다. `.python-version`에 맞춰 Python 3.12를 설치하고, `uv.lock`에 기록된 의존성을 사용합니다.

```sh
cd apps/api
uv python install
uv sync --locked
uv run --locked uvicorn gameops.api.main:create_app --factory --host 127.0.0.1 --port 8000
```

별도 터미널에서 `curl --fail http://127.0.0.1:8000/healthz`를 실행하면 HTTP 200과 `{"status":"ok"}`가 반환됩니다.

OpenAPI의 서비스 제목은 `GAMEOPS_APP_NAME`으로 설정할 수 있고, 기본값은 `GameOps AI`입니다. 환경 파일을 사용하려면 처음 한 번 저장소 루트의 `.env.example`을 `.env`로 복사한 후 값을 수정합니다. 저장소 루트에서 `uv run --project apps/api --locked --env-file .env uvicorn gameops.api.main:create_app --factory --host 127.0.0.1 --port 8000`으로 실행하면 `.env`가 로드됩니다.

## PostgreSQL과 마이그레이션

루트의 `.env`에 로컬 개발용 `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`를 설정합니다. `DATABASE_URL`은 같은 값으로 `postgresql+psycopg://<user>:<url-encoded-password>@127.0.0.1:5432/<database>` 형태를 사용합니다. 저장소 루트에서 DB를 기동하고 스키마를 적용합니다.

```sh
docker compose up -d --wait --wait-timeout 60 db
uv run --project apps/api --locked --env-file .env alembic -c apps/api/alembic.ini upgrade head
uv run --project apps/api --locked --env-file .env alembic -c apps/api/alembic.ini check
uv run --project apps/api --locked --env-file .env uvicorn gameops.api.main:create_app --factory --host 127.0.0.1 --port 8000
```

`/readyz`는 앱 자격 증명으로 `SELECT 1`을 실행합니다. 성공 시 HTTP 200과 `{"status":"ready"}`, DB 미설정이나 접속 실패 시 HTTP 503과 `{"status":"not_ready"}`를 반환합니다. 마이그레이션 적용 여부는 Alembic으로 확인합니다. DB 없이 서버를 시작해 `/healthz`와 OpenAPI를 확인할 수 있습니다.

PostgreSQL 17 이미지는 `vector` 확장을 설치할 수 있는 상태로 제공됩니다. 실제 확장 활성화는 벡터 스키마와 함께 추가할 예정입니다. `docker compose down`으로 컨테이너를 내린 후에도 `postgres_data` 볼륨에 있는 데이터는 보존됩니다. `docker compose down --volumes`는 그 볼륨도 삭제합니다.

## 로컬 검증

`apps/api`에서 기본 검사를 실행합니다.

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest -m "not integration"
```

통합 테스트는 Compose DB에 별도의 `gameops_test` 데이터베이스를 한 번 생성한 뒤 실행합니다. 루트 `.env`의 `TEST_DATABASE_URL`에는 위와 같은 형식으로 DB 이름을 `gameops_test`로 지정합니다. pytest가 이 테스트 DB에 Alembic을 적용하고 합성 데이터로 제약조건과 트랜잭션을 검사합니다. 아래 명령은 저장소 루트에서 실행합니다.

```sh
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" gameops_test'
uv run --project apps/api --locked --env-file .env pytest -m integration
```

## Getting started with Codex

1. GitHub에 `gameops-ai`를 생성하고 로컬에 clone한다.
2. 이 문서 묶음의 내용을 저장소 루트에 복사한다. 기존 README 등은 검토 후 병합한다.
3. Codex에서 해당 저장소를 열고 `docs/CODEX_PROMPTS.md`의 Week 1 시작 프롬프트를 입력한다.
4. 계획과 diff를 검토하고 테스트 결과를 확인한 뒤 커밋한다. 한 번에 한 작업만 진행한다.

## Project documentation

| File | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Codex의 지속적인 작업 규칙 |
| [docs/PROJECT.md](docs/PROJECT.md) | 목표, 범위, 사용자 시나리오, 기능 명세 |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 기술스택, 모듈, DB, API, Agent 설계 |
| [docs/ROADMAP.md](docs/ROADMAP.md) | 8주 목표와 완료 기준, 백로그 |
| [docs/EVALUATION.md](docs/EVALUATION.md) | 평가 데이터셋, 지표, 실험, 운영 계획 |
| [docs/CODEX_PROMPTS.md](docs/CODEX_PROMPTS.md) | 주차별 Codex 프롬프트와 리뷰 절차 |
| [docs/PROGRESS.md](docs/PROGRESS.md) | 구현 및 검증 기록 |

## Planned stack

Python / FastAPI / PostgreSQL + pgvector / OpenAI API / LangGraph / MCP Python SDK / Langfuse / Next.js / Docker Compose / GitHub Actions / n8n (scheduled trigger).

## Safety & data

공개 자료의 이용 조건을 확인하고 최소한의 데이터를 저장한다. 외부 쓰기는 본인 소유 테스트 저장소/채널로 제한하고 명시적인 승인과 중복 방지를 적용한다. 실제 장애 재현·해결 여부를 리뷰만으로 확정하지 않는다. API 키나 원본 개인정보, 실제 사용자 리뷰 데이터셋은 공개 레포에 커밋하지 않는다.
