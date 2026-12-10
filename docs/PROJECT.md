# 프로젝트 명세 — GameOps AI

## 1. 문제와 목표
가상의 게임 운영자가 매일 공개 유저 리뷰를 읽고 불만을 분류하며 기존 패치·이슈와 비교하고 버그 리포트를 만드는 업무를 줄인다. 공개 데이터로 운영 업무를 모사하며, 실제 게임의 내부 로그나 개발팀 시스템에 접근하지 않는다.

AS-IS: 리뷰 탐색 → 수작업 분류 → 패치 검색 → 우선순위 판단 → 보고서 → 이슈 등록.
TO-BE: 수집 및 집계 자동화 → LLM 분류 → 근거 검색 → 후보 검증 → 보고서 초안 → 승인된 외부 실행 → 평가 및 개선.

초기 범위: 게임 한 개, 리뷰 언어 한두 개, 단일 운영자, 단일 LLM 공급자, 하루 수집/분석량 상한 설정. 대상 게임은 본인이 좋아하며 충분한 최근 리뷰와 공식 패치 노트가 있는 게임으로 Week 1에서 선정한다. 초기 로컬 CLI/API로 먼저 검증하고 이후 UI를 확장한다.

## 2. 사용 흐름
1. 운영자가 Steam app ID와 기간을 등록한다.
2. 공개 리뷰를 수집하고 고유 ID와 수정 시각으로 upsert한다.
3. 분류 결과와 기간별 통계를 확인한다. 리뷰 추천 여부(voted_up)와 텍스트 감성을 구분한다.
4. 관련 리뷰를 묶고 패치 문서·기존 이슈를 검색한다.
5. AI는 근거가 있는 후보만 리포트로 생성한다. 정보가 부족하면 unknown/needs investigation.
6. 사람이 제목·본문·우선순위·대상을 확인하고 승인, 수정 또는 거절한다.
7. 승인된 이슈만 본인 소유 테스트 GitHub에 등록한다. 알림도 승인된 범위에서 발송한다.
8. 운영자는 실행 이력, 비용, 평가 결과를 확인한다.

## 3. 기능 백로그
| ID | 기능 | 우선순위 | 완료 조건 |
|---|---|---|---|
| F01 | 게임 등록 | P0 | app ID 검증과 중복 등록 방지 |
| F02 | 리뷰 수집 | P0 | 페이지네이션·upsert·실패 처리·수집량 상한 |
| F03 | 리뷰 분석 | P0 | 감성·주요 유형·요약·근거 검증 및 버전 기록 |
| F04 | 트렌드 | P0 | 기간·언어·표본 수 기준의 결정론적 집계 |
| F05 | 대시보드 | P0 | 실제 API 데이터 및 빈/오류/로딩 상태 |
| F06 | 지식 저장 | P0 | 패치 노트 URL/제목/날짜/버전/해시 저장 |
| F07 | RAG | P0 | 게임 범위 검색, 출처, top-k, 검색 평가 |
| F08 | 이슈 탐지 | P0 | 반복 불만 통합, 중복 후보, 불충분 근거 분기 |
| F09 | 리포트 | P0 | 증거 ID·출처·미확인 사실 명시 |
| F10 | AI Agent | P1 | 제한된 읽기 도구 선택 및 분기 |
| F11 | MCP | P1 | 도구 발견/호출 계약과 가짜 서버 테스트 |
| F12 | GitHub | P1 | dry-run 기본, 승인+멱등성 적용 후 테스트 레포 등록 |
| F13 | Discord | P1 | 승인된 알림과 실패 기록 |
| F14 | 사람 승인 | P1 | 승인/거절/수정 후 재승인, 서버 측 권한 확인 |
| F15 | Harness | P1 | 상태·체크포인트·재시도·복구·실행 예산 |
| F16 | Offline Eval | P0 | 초기 baseline, 고정 holdout, 비교 실험 |
| F17 | Online Eval | P1 | 실제 trace 표본과 사용자 승인/수정 피드백 |
| F18 | 자동화 | P1 | 중복 실행 방지한 스케줄, 실패 알림 |
| F19 | LLMOps | P1 | 토큰, 비용, latency, 실행 실패율 모니터링 |
| F20 | Multi-Agent | P2 | 단일 Agent 대비 개선이 측정될 때만 도입 |
| F21 | Runtime skills | P2 | 버전 관리된 업무 지침을 런타임에서 명시적으로 로딩 |
| F22 | 최적화 | P2 | 비용/품질 비교, 캐싱 또는 모델 라우팅 |
| F23 | 멀티 게임 | P2 | 게임별 데이터·권한·실행 범위 격리 |

P0는 분석 MVP, P1은 8주 목표인 end-to-end 운영형 MVP, P2는 이후 선택 확장이다. 8주 일정에 여유가 없으면 UI 범위와 Discord/n8n을 먼저 줄이고 승인/평가/안전성은 유지한다.

## 4. 도메인 분류 및 보고서
초기 주 분류: crash, performance, network, gameplay, balance, UI/UX, content, monetization, other, insufficient_evidence. 리뷰의 여러 주장 중 주 이슈 하나와 보조 태그를 구분한다. sentiment는 positive/negative/mixed/neutral/unknown. 모델 confidence는 자체 추정치이지 보정된 확률이 아니다.

보고서 필드: title, summary, category, suspected_severity, frequency/sample_window, evidence_review_ids, source_urls, related_patch_ids, duplicate_candidate_ids, known_unknowns, reproduction_status (unverified), suggested_investigation, priority_score, priority_reason. 실제 버그·원인·패치 적용을 확인하지 못했다면 확정하지 않는다. 초기 우선순위는 관찰 빈도와 영향도에 기반한 명시적 규칙으로 산정하고 사람 검토로 조정한다.

## 5. 성공 기준
- 실제 리뷰 수집 및 분석, 근거 기반 후보 생성, 승인된 테스트 이슈 등록이 재현 가능하다.
- Offline Eval에서 baseline과 RAG/Agent 버전을 동일한 데이터로 비교한다.
- 승인 없는 쓰기/중복 쓰기/인젝션/복구 테스트를 통과한다.
- 실제 운영 표본을 수집해 수정률·비용·시간·품질을 관측한다.
- 수동으로 같은 업무를 한 시간과 AI+검토 시간을 측정하고 절감률과 품질 차이를 기록한다. 목표와 관찰값을 구분한다.
