# [13주차] Lean Startup 실험 운영

## 1. 실습 개요

11주차에서 구현한 Feature Flag 및 A/B 테스트 기능을
확장하여 Lean Startup의 Build-Measure-Learn 사이클을
기반으로 사용자 실험을 설계하였다.

CTA(Call To Action) 버튼의 디자인과 문구 개선이
사용자의 클릭 의향과 만족도에 미치는 영향을 평가하고,
실험 데이터 분석 및 주간 리포팅을 자동화하였다.

### 개발 환경

- Python
- Flask
- HTML / CSS / JavaScript
- Python unittest
- GitHub Actions
- GitHub Issues
- GitHub Projects
- Codex LLM Sub-agents

### 주요 구현 내용

- Feature Flag 기반 A/B 테스트
- SHA-256 기반 사용자 균등 배정
- LLM 페르소나 10명의 사용자 평가
- 14일간 가상 행동 데이터 시뮬레이션
- 핵심 지표 및 주차별 변화 분석
- GitHub Actions 기반 리포팅 자동화
- Pivot / Persevere 의사결정

실제 2주간 서비스를 운영하지는 않았으며,
14일간의 가상 데이터를 활용하여 실험 운영 시스템을 검증하였다.

---

## 2. 실험 가설 및 성공 기준

실험 ID: cta_design_v2

버튼의 시각적 강조와 명확한 행동 유도 문구를 적용하면
기존 버튼보다 클릭률과 사용자 만족도가 향상될 것이라는
가설을 설정하였다.

| Metric | Target |
|---|---|
| CTR | A그룹 대비 B그룹 10%p 이상 증가 |
| Task Success Rate | B그룹 80% 이상 |
| Satisfaction | B그룹 평균 4.0/5.0 이상 |
| Error Rate | B그룹 10% 이하 |

실험 가설과 성공 기준은 평가 데이터를 생성하기 전에 정의하였다.

- [실험 계획서](week13/reports/EXPERIMENT_PLAN.md)
- [시뮬레이션 생성 방법](week13/reports/SIMULATION_METHOD.md)

---

## 3. Build: 사용자 시나리오 기반 기능 구현

### 3.1 A/B 테스트 구성

| 항목 | A그룹 | B그룹 |
|---|---|---|
| 그룹 구분 | Control | Variant |
| 버튼 문구 | Try Feature | Start Free Demo |
| 버튼 색상 | 파란색 | 초록색 |
| 글자 크기 | 14px | 18px |
| 글자 굵기 | 기본 | Bold |
| 보조 안내 | 없음 | No signup required |
| IMPROVED_CTA | OFF | ON |
| 사용자 수 | 5명 | 5명 |

기존 11주차 코드를 13주차 디렉터리로 복사한 뒤
실험 목적에 맞게 수정하였다.

### 3.2 사용자 그룹 배정

실험 ID와 사용자 ID를 결합하여 SHA-256 해시를 계산하고,
해시값을 기준으로 정렬한 후 5명씩 균등 배정하였다.

동일한 사용자 목록과 실험 ID를 사용하면
일관된 그룹 배정 결과를 얻을 수 있다.

- A: U01, U02, U03, U04, U06
- B: U05, U07, U08, U09, U10

### 3.3 Feature Flag 및 이벤트 수집

IMPROVED_CTA 환경변수를 활성화하면
B그룹에만 개선된 CTA 버튼이 적용된다.

Feature Flag를 비활성화하면 모든 그룹에서
기존 버튼을 사용하도록 구성하였다.

수집 이벤트는 다음과 같다.

| Event | Description |
|---|---|
| impression | 버튼 노출 |
| click | 버튼 클릭 |
| task_success | 데모 접근 성공 |
| task_error | 작업 실패 이벤트 |

사용자 ID, 세션 ID, 그룹, Feature Flag 상태,
이벤트 종류 및 타임스탬프를 기록하도록 구현하였다.

### 3.4 실행 화면

#### A그룹 - 기존 CTA 버튼

![Variant A](images/week13/week13-variant-a.png)

#### B그룹 - 개선된 CTA 버튼

![Variant B](images/week13/week13-variant-b.png)

#### 버튼 클릭 및 작업 성공

![Task Success](images/week13/week13-task-success.png)

실제 로컬 브라우저에서 버튼 노출, 클릭 및
작업 성공 이벤트가 동일한 세션에 기록되는 것을 확인하였다.

### 관련 소스코드

- [A/B 그룹 배정](week13/backend/ab_test.py)
- [Feature Flag](week13/backend/feature_flags.py)
- [Flask API](week13/backend/app.py)
- [이벤트 수집](week13/backend/event_tracker.py)
- [프론트엔드](week13/frontend/index.html)
- [로컬 검증 이벤트](week13/data/experiment_events.json)

---

## 4. Measure: LLM 사용자 피드백 수집

### 4.1 사용자 페르소나

서로 다른 행동 패턴과 사용 목적을 가진
가상 사용자 10명을 정의하였다.

| ID | Group | Persona |
|---|---|---|
| U01 | A | 디지털 입문자 |
| U02 | A | 대학생 |
| U03 | A | 숙련된 개발자 |
| U04 | A | 고령 사용자 |
| U05 | B | 저시력 사용자 |
| U06 | A | 모바일 중심 사용자 |
| U07 | B | 신중한 사용자 |
| U08 | B | 업무 중심 사용자 |
| U09 | B | UI/UX 디자이너 |
| U10 | B | 신규 서비스 탐색 사용자 |

Codex의 독립적인 서브 에이전트 10개를 활용하였다.

각 평가자에게 해당 페르소나의 행동 특성,
공통 사용자 시나리오 및 배정된 그룹의 이미지를 제공하였다.

다른 평가자의 응답이나 실험 성공 기준은 제공하지 않았다.

### 4.2 개별 평가 결과

| ID | Group | Click Intent | Satisfaction | Clarity | Usability |
|---|---|---|---:|---:|---:|
| U01 | A | No | 2 | 2 | 3 |
| U02 | A | Yes | 3 | 3 | 3 |
| U03 | A | No | 2 | 2 | 3 |
| U04 | A | No | 3 | 2 | 3 |
| U05 | B | Yes | 3 | 3 | 3 |
| U06 | A | Yes | 3 | 3 | 3 |
| U07 | B | Yes | 4 | 3 | 4 |
| U08 | B | Yes | 3 | 3 | 3 |
| U09 | B | Yes | 3 | 3 | 3 |
| U10 | B | Yes | 3 | 3 | 4 |

### 4.3 그룹별 평가 결과

| Metric | A | B | Difference |
|---|---:|---:|---:|
| Click Intent Rate | 40% | 100% | +60%p |
| Satisfaction | 2.6 | 3.2 | +0.6 |
| Clarity | 2.4 | 3.0 | +0.6 |
| Usability | 3.0 | 3.4 | +0.4 |

B그룹은 모든 평가 지표에서 A그룹보다 높은 결과를 보였다.

다만 만족도는 사전에 설정한 목표인 4.0점에
도달하지 못하였다.

클릭 의향률은 LLM이 응답한 클릭 의사이며,
실제 사용자 클릭률과 동일한 지표가 아니다.

### 4.4 데이터 검증 및 문제 해결

평가 결과를 저장하는 과정에서 한글 인코딩이 손상되어
일부 문자열이 물음표로 표시되는 문제가 발생하였다.

기존 서브 에이전트의 원본 응답을 활용하여
UTF-8 형식으로 복구하였다.

재평가는 수행하지 않았으며 기존 점수, 클릭 의향,
그룹 배정이 유지되었는지 확인하였다.

JSON 파싱, 고유 ID, 그룹별 인원수, 점수 범위 및
원본 응답과 통합 결과의 일치 여부도 검증하였다.

### 관련 데이터

- [페르소나 정의](week13/experiments/personas.json)
- [사용자 시나리오](week13/experiments/user_scenarios.json)
- [평가 프롬프트](week13/experiments/evaluation_prompt.md)
- [평가 수행 방법](week13/experiments/evaluation_method.md)
- [개별 원본 응답](week13/experiments/raw_responses/)
- [통합 평가 결과](week13/experiments/user_feedback.json)

---

## 5. 14일 A/B 테스트 시뮬레이션

### 5.1 데이터 생성 조건

| 항목 | 설정 |
|---|---|
| 가상 실험 기간 | 14일 |
| 가상 사용자 | 10명 |
| 사용자별 일일 세션 | 1회 |
| 전체 세션 | 140 |
| 그룹별 세션 | 70 |
| 난수 시드 | 20261213 |
| 클릭 확률 | 50% |
| 클릭 후 작업 성공 확률 | 90% |
| 클릭 후 작업 실패 확률 | 10% |

A/B 그룹에 동일한 행동 확률을 적용하였다.

확률과 난수 시드는 결과를 확인하기 전에 정의하였으며,
LLM 평가 결과를 행동 확률에 반영하지 않았다.

총 306개의 가상 이벤트가 생성되었다.

### 5.2 전체 시뮬레이션 결과

| Metric | A | B | Difference |
|---|---:|---:|---:|
| Impressions | 70 | 70 | 0 |
| Clicks | 43 | 40 | -3 |
| Successes | 40 | 32 | -8 |
| Errors | 3 | 8 | +5 |
| CTR | 61.43% | 57.14% | -4.29%p |
| Task Success Rate | 93.02% | 80.00% | -13.02%p |
| Error Rate | 6.98% | 20.00% | +13.02%p |

### 5.3 주차별 핵심 지표 변화

| Metric | Group | Week 1 | Week 2 | Change |
|---|---|---:|---:|---:|
| CTR | A | 57.14% | 65.71% | +8.57%p |
| CTR | B | 57.14% | 57.14% | 0.00%p |
| Task Success Rate | A | 95.00% | 91.30% | -3.70%p |
| Task Success Rate | B | 90.00% | 70.00% | -20.00%p |
| Error Rate | A | 5.00% | 8.70% | +3.70%p |
| Error Rate | B | 10.00% | 30.00% | +20.00%p |

시뮬레이션에서는 B그룹의 작업 성공률이 감소하고
오류율이 증가하는 결과가 나타났다.

그러나 동일한 행동 확률을 적용한 가상 데이터이므로
이러한 차이를 실제 CTA 버튼의 결함으로 해석할 수 없다.

시뮬레이션의 목적은 실험 데이터 생성 및
지표 분석 파이프라인을 검증하는 것이다.

### 5.4 데이터 출처 구분

| Source | Description |
|---|---|
| local_demo | 로컬 브라우저 기능 검증 |
| llm_persona_simulation | LLM 기반 사용자 평가 |
| synthetic_14day | 14일 가상 행동 데이터 |

세 종류의 데이터를 구분하여 관리하였다.

### 관련 데이터 및 분석 코드

- [시뮬레이션 코드](week13/scripts/simulate_experiment.py)
- [지표 분석 코드](week13/scripts/analyze_metrics.py)
- [가상 이벤트 CSV](week13/data/simulated_events.csv)
- [통합 지표 JSON](week13/data/metrics_summary.json)
- [1주차 리포트](week13/reports/WEEK1_METRICS.md)
- [2주차 리포트](week13/reports/WEEK2_METRICS.md)
- [전체 리포트](week13/reports/OVERALL_METRICS.md)

---

## 6. GitHub Actions 기반 실험 자동화

### 6.1 자동화 테스트

Python unittest를 활용하여 총 12개의 테스트를 작성하였다.

- 사용자 수 및 그룹 균등 배정 검증
- 그룹 배정 일관성 검증
- Feature Flag 활성화 및 비활성화 검증
- Flask API 응답 검증
- 잘못된 사용자 및 이벤트 요청 처리 검증
- 세션 ID 누락 처리 검증
- LLM 평가 데이터 검증
- 시뮬레이션 데이터 검증

로컬 환경에서 12개의 테스트가 모두 통과하였다.

![Automated Tests](images/week13/week13-automated-tests.png)

### 6.2 워크플로우 구성

GitHub Actions를 활용하여 다음 과정을 자동화하였다.

1. 저장소 Checkout
2. Python 실행 환경 설정
3. 의존성 설치
4. 가상 실험 데이터 생성
5. 자동화 테스트 실행
6. 핵심 지표 분석
7. Markdown 리포트 생성
8. Actions Summary 게시
9. Artifact 업로드

Push, Pull Request, 수동 실행 및 정기 실행 조건을 구성하였다.

정기 실행은 매주 월요일 오전 9시(KST)로 설정하였다.

Push 이벤트를 통한 워크플로우 실행은 성공하였으나,
정기 스케줄에 의한 실행은 아직 검증하지 않았다.

고정된 난수 시드를 사용하므로 정기 실행은
동일한 가상 실험을 재현하는 방식이다.

### Actions 실행 결과

![Actions Success](images/week13/week13-actions-success.png)

![Workflow Steps](images/week13/week13-workflow-steps.png)

### 지표 Summary

![Metrics Summary](images/week13/week13-metrics-summary.png)

### Artifact 생성

![Report Artifact](images/week13/week13-report-artifact.png)

- [자동화 테스트 코드](week13/tests/test_week13.py)
- [GitHub Actions 워크플로우](.github/workflows/week13-experiment.yml)

---

## 7. GitHub Issues 및 Projects

실험 완료 내역과 후속 개선 과제를 관리하기 위해
GitHub Issues 5개를 생성하였다.

| Issue | Task | Status |
|---|---|---|
| #51 | 실험 설계 및 가설 설정 | Done |
| #52 | Feature Flag A/B 테스트 구현 | Done |
| #53 | LLM 사용자 피드백 수집 | Done |
| #54 | 지표 분석 및 리포팅 자동화 | Done |
| #55 | 후속 CTA 개선 실험 | Todo |

완료된 작업 4개는 Close 처리하였으며,
후속 실험 과제는 Open 상태로 유지하였다.

Issues와 Projects는 실험 수행 후
완료 내역 및 후속 실험 백로그를 정리하는 용도로 구성하였다.

### GitHub Issues

![Experiment Issues](images/week13/week13-experiment-issues.png)

### GitHub Projects

![Project Board](images/week13/week13-project-board.png)

기존 과제의 Issue와 구분하기 위해 Week 13 필터를 적용하였다.

Project는 비공개 상태이므로 캡처 이미지로 구성 결과를 제공한다.

---

## 8. Learn: Pivot 또는 Persevere 결정

### 성공 기준 비교

| Metric | Target | Observed | Result |
|---|---|---|---|
| CTR | +10%p | -4.29%p | 시뮬레이션 기준 미달 |
| Task Success Rate | 80% 이상 | 80% | 시뮬레이션 기준 충족 |
| Error Rate | 10% 이하 | 20% | 시뮬레이션 기준 미달 |
| Satisfaction | 4.0 이상 | 3.2 | LLM 평가 기준 미달 |

### Decision: Provisional Pivot

개선된 CTA 버튼은 LLM 평가에서 클릭 의향과
문구 명확성 측면의 긍정적인 신호를 보였다.

그러나 사용자 만족도는 목표에 도달하지 못하였다.

따라서 현재 개선안을 그대로 확대 적용하기보다는
서비스 기능 설명과 CTA 문구를 보완한 후
후속 실험을 진행하기로 결정하였다.

시뮬레이션 결과만으로 실제 버튼의 성능을 판단할 수 없으므로
본 결정은 탐색적인 LLM 평가에 근거한 잠정적 결정이다.

### 후속 개선 방향

- 서비스 기능 및 데모 실행 결과에 대한 설명 개선
- CTA 버튼 문구 개선
- 모바일 환경 사용성 검증
- 실험 상태와 작업 성공 메시지가 노출되지 않는 평가 화면 구성
- 실제 사용자 대상 14일 A/B 테스트 운영
- 핵심 지표 및 만족도 재측정

- [Pivot / Persevere 결정 기록](week13/reports/DECISION.md)
- 후속 개선 과제: GitHub Issue #55

---

## 9. 과제 요구사항 충족 여부

| 요구사항 | 결과 |
|---|---|
| 사용자 시나리오 기반 코드 생성 및 평가 | 완료 |
| 서로 다른 LLM 페르소나 10명 평가 | 완료 |
| Feature Flag 기반 A/B 테스트 구현 | 완료 |
| 실제 2주간 A/B 테스트 운영 | 미충족 |
| 14일 시뮬레이션 및 핵심 지표 분석 | 완료 |
| GitHub Issues 실험 백로그 | 완료 |
| GitHub Projects 진행 상태 관리 | 완료 |
| GitHub Actions 지표 분석 자동화 | 완료 |
| 주간 리포팅 자동화 구성 | 완료 |
| 정기 스케줄 실행 검증 | 미검증 |
| Pivot / Persevere 결정 문서화 | 완료 |

---

## 10. 실험 한계 및 고찰

이번 실습에서는 기존 Feature Flag 기능을 확장하여
Lean Startup 실험 운영 과정에 적용하였다.

기능을 구현하는 것뿐만 아니라 사전에 가설과 성공 기준을
정의하고 결과를 측정하는 과정이 중요하다는 점을 확인하였다.

LLM 평가에서는 개선된 버튼이 클릭 의향을 높이는
긍정적인 신호를 보였으나 만족도 목표를 달성하지 못하였다.
이를 통해 버튼 디자인 개선 외에도 서비스에 대한
명확한 설명이 필요하다는 개선 방향을 도출하였다.

다만 평가 인원이 그룹별 5명으로 제한적이며,
서로 다른 페르소나 특성이 결과에 영향을 미칠 수 있다.

정적 이미지를 사용한 평가이므로 실제 브라우저 조작과
모바일 사용성을 검증하지 못하였다.
또한 평가 화면에 그룹 정보와 실험 상태가 표시되었으며,
B그룹 이미지에는 작업 성공 메시지도 노출되어 있었다.
따라서 완전한 블라인드 평가로 볼 수 없다.

버튼의 색상, 크기 및 문구를 동시에 변경하였으므로
각 요소의 독립적인 효과도 구분하기 어렵다.

14일 시뮬레이션은 실제 사용자 행동을 수집한 것이 아니라
데이터 생성과 분석 시스템을 검증하기 위한 가상 실험이다.
실제 2주간 운영이라는 과제 조건은 충족하지 못하였다.

향후 실제 사용자 대상 실험을 진행하고
동일한 조건에서 평가를 반복하여 가설을 재검증할 필요가 있다.

이번 실습을 통해 Build-Measure-Learn 사이클에서
실험 결과가 예상과 다르더라도 데이터를 수정하는 것이 아니라
결과와 한계를 분석하여 다음 개선 방향을 도출해야 한다는
Lean Startup의 핵심 원칙을 학습하였다.
EOFcd /c/OSS_SW_Programming

cat > WEEK13_LEAN_STARTUP_EXPERIMENT.md <<'EOF'
