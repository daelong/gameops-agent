# Progress log

Current milestone: Week 1 — W1-03 구현 및 네이티브 PostgreSQL 검증 완료. Docker Compose 기동과 원격 CI는 미확인.

## 2026-12-11 · W1-03 PostgreSQL 기반과 첫 마이그레이션

- `compose.yaml`에 PostgreSQL 17 및 pgvector 이미지, 루프백 포트, `pg_isready` 헬스체크, `postgres_data` named volume을 구성했다. 접속 설정은 환경 변수로 제공하며, `vector` 확장 활성화는 벡터 스키마를 추가할 때 진행한다.
- 기존 동기 FastAPI 라우트에 맞춰 SQLAlchemy 2.0과 psycopg 3의 동기 방식을 선택했다. 앱은 Engine과 커넥션 풀 한 개를 사용하고 작업별 Session을 연다. 쓰기는 `sessionmaker.begin()`의 성공 시 커밋하고 실패 시 롤백한다.
- Alembic 초기 리비전 `d9b23b4c0d18`이 `games`, `reviews`, `ingestion_runs`를 생성한다. DB에서 게임 App ID와 `(game_id, external_review_id)` 중복을 막고, 게임·언어·작성 시각 및 게임·실행 시작 시각 조회용 인덱스를 추가했다.
- `/readyz`는 앱 자격 증명으로 `SELECT 1`에 성공하면 200, DB 미설정 또는 연결 실패 시 503을 반환한다. 기존 `/healthz`의 응답 계약은 유지했다. CI는 기존 검사 이후 임시 Compose DB의 pgvector 가용성, 통합 테스트, `alembic check`를 실행하도록 구성했다.

검증 환경은 Windows x64, CPython 3.12.16, uv 0.13.13, 네이티브 PostgreSQL 17.5다. PyPI 배포 파일을 내려받아 오프라인에서 uv로 의존성을 해석하고, 배포 메타데이터의 공식 주소 및 SHA-256을 락파일에 반영했다. 기존 패키지 버전을 유지했고 테스트 환경에 사용한 배포 파일의 해시를 대조했다.

| 실행한 검증 | 관찰한 결과 |
|---|---|
| `uv lock --check --offline` · `uv sync --locked --offline` | 40개 패키지 락파일 검사와 로컬 동기화 통과. |
| `ruff check .` · `ruff format --check .` · `mypy` | Ruff 검사 통과, Python 파일 13개 포맷 일치, 타입 검사 파일 11개 오류 0건. 포맷 검사는 읽기 전용으로 실행했다. |
| `pytest -m "not integration"` | 기존 테스트 3건과 readiness 테스트 2건, 총 5건 통과. |
| `alembic upgrade head` · `alembic current` · `alembic check` | 빈 테스트 DB에 `d9b23b4c0d18` 적용. 재실행 시 추가 변경이 없었고, `downgrade base` 후 재적용과 스키마 비교도 통과했다. |
| `pytest -m integration` | 실제 PostgreSQL에서 6건 통과. FK, 고유 제약, 커밋·롤백과 `/readyz` 성공 응답을 확인했다. |
| Uvicorn 및 PostgreSQL 재기동 스모크 | `/readyz`가 200 → DB 중단 시 503 → 재기동 후 200을 반환했다. DB 중단 중 `/healthz`는 200을 반환했고, 합성 행이 네이티브 DB 재기동 후에도 남아 있었다. |
| `docker compose config --quiet` · `docker compose up -d --wait --wait-timeout 60 db` | 단독 Compose CLI 2.40.3의 설정 검사는 통과했다. 기동은 Windows Docker 엔진 파이프가 없어 실패했다. |
| `git diff --check` | 공백 오류 0건. |

남은 검증은 Docker에서의 실제 기동, `vector` 가용성, 컨테이너 재생성 시 named volume 영속성, GitHub Actions 원격 실행이다. 다음 구현 티켓은 W1-04 Steam 어댑터다.

## 2026-12-10 · W1-02 Python 기반과 기본 CI

- `apps/api`에 Python 3.12 uv 프로젝트와 `uv.lock`을 추가했다. FastAPI `GET /healthz`는 HTTP 200과 `{"status":"ok"}`를 반환한다. `GAMEOPS_APP_NAME`은 OpenAPI 제목을 설정하며 기본값은 `GameOps AI`다. 실행·설정 명령은 [README](../README.md#로컬-실행)에 기록했다.
- GitHub Actions는 push와 pull request에서 락파일 기준 설치, Ruff 린트와 포맷 검사, strict mypy, pytest를 실행하도록 구성했다. `/readyz`는 DB가 준비되는 W1-03에 추가한다.
- 첫 pytest 실행에서 Starlette `TestClient`의 HTTPX 연동 폐기 예정 경고가 발생했다. HTTPX `ASGITransport`와 AnyIO pytest 플러그인으로 바꾼 후 세 테스트가 경고 없이 통과했다. [FastAPI 비동기 테스트 문서](https://fastapi.tiangolo.com/advanced/async-tests/)

검증 환경은 macOS ARM64, CPython 3.12.14, uv 0.13.13이다.

| 실행한 검증 | 관찰한 결과 |
|---|---|
| `uv sync --locked` | 락파일을 확인하고 설치 패키지 31개를 검사했다. |
| `uv run --locked ruff check .` · `uv run --locked ruff format --check .` | 린트 통과, Python 파일 6개 포맷 일치. |
| `uv run --locked mypy` | Python 파일 6개, 타입 오류 0건. |
| `uv run --locked pytest` | 상태 응답, 제목 설정, 빈 제목 거부 테스트 3건 통과. |
| 로컬 Uvicorn HTTP 스모크 | 루프백의 `/healthz`는 HTTP 200과 `{"status":"ok"}`를 반환했다. `--env-file`로 전달한 제목이 `/openapi.json`에 반영됐다. 두 응답을 확인한 뒤 서버를 종료했다. |
| CI YAML 로컬 점검 | Ruby YAML 파서로 구문을 읽고 트리거, 작업 경로, 실행 명령을 확인했다. GitHub Actions의 원격 실행은 미확인이다. |
| `git diff --check` | 공백 오류 0건. |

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
