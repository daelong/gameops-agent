# GameOps AI

**Agentic AI Platform for Game Live Operations**

Steam 공개 리뷰와 패치 노트를 분석하고, 근거가 포함된 운영 이슈를 생성하여 사람의 승인 후 테스트용 GitHub 저장소에 등록하는 AX 학습 프로젝트입니다. 실제 게임사의 공식 서비스가 아닙니다.

## Goals

- 리뷰 수집 → 분류 → 검색 → 이슈 초안 → 승인 → 외부 실행 → 평가의 전 과정을 구현한다.
- 단순한 Python 파이프라인을 출발점으로 RAG, MCP, Harness, Eval, LLMOps를 단계적으로 추가한다.
- 기술을 추가할 때마다 동일한 평가 데이터와 실행 기록으로 필요성과 효과를 설명한다.

## Status

**Planning only.** 이 묶음은 개발 시작용 문서이며, 애플리케이션 소스·실행 결과·API 키는 포함되어 있지 않습니다. 현재 목표는 Week 1입니다.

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
