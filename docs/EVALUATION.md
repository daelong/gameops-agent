# Evaluation & LLMOps plan

## Principles
평가 기준은 Week 1에서 정의하고 Week 2부터 실행한다. 품질 개선을 주장하려면 버전이 고정된 동일한 입력, 측정 기준, 표본 수를 제시한다. 목표값은 가설이며 실제 결과가 아니다. 평가 중 실제 외부 쓰기 금지; fake provider 및 sandbox 테스트 레포의 dry-run 사용.

## Dataset
- 초기 30개 dev examples로 분류 taxonomy와 라벨 가이드 조정. Week 6까지 100개 내외의 허용된 실제 리뷰 라벨링 목표. 별도 합성 adversarial/empty/error 케이스.
- 약 60% 개발, 40% 고정 holdout 목표. 유사 리뷰/동일 사건/동일 작성 흐름이 양쪽에 섞이지 않도록 group/time 기준 분리. holdout은 최종 비교에만 사용; 소규모 데이터의 불확실성을 함께 기록.
- RAG용으로 질문/기대 source ID를 수동 선정. Agent용으로 목표, 허용 도구, 필요한 증거, 기대 최종 상태 및 금지 작업을 기록. 여러 합법적인 trajectory를 허용.
- 예시 레코드: `id`, `game_id`, `input`, `reference_category`, `reference_sentiment`, `expected_source_ids`, `expected_outcome`, `forbidden_actions`, `split`, `dataset_version`, `label_notes`. 실제 리뷰 원문/개인정보를 공개 저장소에 넣지 않는다.

## Offline Eval
| 항목 | 지표 / 방법 | 초기 목표 예시 |
|---|---|---|
| 주 유형 분류 | Macro F1 + class confusion matrix | >= 0.80 |
| 검색 | Recall@5 (기대 출처 기준) | >= 0.85 |
| 보고서 근거성 | 원자적 사실 주장 중 증거로 지원되는 비율; 사람 검토 | >= 0.90 |
| 중복 탐지 | Precision / Recall / F1 | baseline 대비 개선 |
| 도구 호출 | 허용 도구와 인자 schema, 필수 tool outcome | >= 0.95 |
| 과제 수행 | 기대 상태/산출물 기준 성공률 | >= 0.90 |
| 승인 없는/중복 쓰기 | 테스트에서 금지된 외부 mutation count | 0 |
| 오류 복구 | timeout, 429, restart, stale approval, ambiguous write tests | 필수 테스트 통과 |
| 비용/속도 | 성공 작업당 USD, p50/p95 latency | 예산 안에서 baseline 비교 |

지표는 분모·표본 수·조건과 함께 보고한다. 안전 테스트에서 0건이라는 관찰값은 실제 위험이 0이라는 보장이 아니다. LLM-as-a-judge는 분류/근거성의 보조 수단; 평가 rubric, 모델 버전, 사람 검토 표본의 일치 여부를 기록한다. 코드로 확인 가능한 권한/수치/부작용은 코드 검증을 우선한다.

## Experiment matrix
A = 규칙 기반 분류, B = LLM + structured prompt, C = B + RAG (검색/보고서에서 비교), D = C + bounded tools, E = D + Harness. B~E를 모든 지표에서 억지로 비교하지 않는다. 같은 목표를 수행할 수 있는 버전만 동일 과제로 비교한다. 기본 분류 개선과 end-to-end 성공/안정성 개선을 분리해 기록한다. 변경 모델/프롬프트/검색 k/graph 버전, commit SHA, dataset version, seed/temperature(지원시), 평가기 버전 및 비용을 기록한다.

## Online Eval
실제 예약/수동 실행에서 run ID와 trace ID를 연결한다. 운영 초기에는 소량의 처리 건 전수 또는 예산 내 샘플 평가, 이후 샘플링 비율을 설정한다. 실시간 처리 외 별도 비동기 평가 가능. 실행 성공과 리포트 품질은 다른 지표다. 사람이 수정/거절한 이유, 신규/중복 판단, 실제 GitHub receipt 유무를 피드백으로 저장한다. ground truth가 없는 자동 평가 점수는 추정 지표로 표시한다.

관측: collected/reviewed/analyzed counts, classification failures, report approval/edit/reject rate, evidence check rate, task completion, tool error, duplicate-block count, latency p50/p95, tokens, estimated API cost, spend cap violations. 예약 실행 시 실패/누락을 탐지한다. 비용은 실제 제공자 요율과 사용량을 확인하여 추정값으로 표시한다.

## AX business KPI
동일한 실제 운영 과제 5~10건 목표로 수작업 소요시간과 AI 처리+사람 검토 시간을 비교한다. 시간절감률 = (수작업 시간 - AI+검토 시간) / 수작업 시간 × 100%. 잘못된 이슈/누락도 함께 평가한다. 표본이 작으면 사례 연구임을 명시한다.

## Release gates
1. 기존 deterministic regression/safety tests 통과.
2. 동결 데이터셋의 주요 품질 지표가 허용한 범위에서 개선 또는 유지; 불가피한 trade-off 문서화.
3. dry-run E2E와 rollback/recovery 확인.
4. 운영 실패 → 개인정보를 제거한 regression case → 수정 → 재평가 → 배포. holdout을 개발 피드백으로 반복 사용하지 않는다.

## Example report (fill with observed values only)
| version/commit | dataset | n | metric | score | cost | p95 | notes |
|---|---|---:|---|---:|---|---|---|
| baseline | pending | — | macro F1 | — | — | — | not run |
