# [11주차] Feature Flags 및 점진적 배포 실습

## 1. 실습 개요

### 1.1 실습 목적

- Feature Flag를 활용하여 소스 코드 변경 없이 기능을 활성화하거나 비활성화하는 방법을 학습한다.
- 환경 변수 및 대상 사용자에 따른 기능 제어를 구현한다.
- A/B 테스트를 통해 사용자별 실험 그룹을 일관되게 할당하고 이벤트를 추적한다.
- Canary 배포를 통해 신규 버전의 제공 범위를 점진적으로 확대한다.
- 헬스체크 실패 시 이전 정상 배포 상태로 자동 롤백하는 시나리오를 검증한다.

### 1.2 개발 환경

| 항목 | 내용 |
|---|---|
| 운영체제 | Windows |
| 터미널 | Git Bash |
| Python | 3.13.2 |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| 테스트 도구 | Python unittest |
| 로그 저장 방식 | JSON |
| 사용자 할당 알고리즘 | SHA-256 |
| 실행 포트 | 5011 |
| CI 환경 | GitHub Actions |
| 작업 브랜치 | feature/week11-feature-flags |

### 1.3 실습 진행 방향

10주차에서 구현한 Flask 백엔드와 HTML 프론트엔드를
week11 디렉터리로 복제하여 기능을 확장하였다.

기존 10주차 배포 결과물에 영향을 주지 않도록 실습 디렉터리를
분리하였으며, Feature Flag, A/B 테스트, 이벤트 추적,
Canary 배포 기능을 각각 독립된 모듈로 구현하였다.

## 2. 프로젝트 구조

    week11/
    ├── backend/
    │   ├── app.py
    │   ├── feature_flags.py
    │   ├── ab_test.py
    │   ├── event_tracker.py
    │   ├── rollout.py
    │   ├── requirements.txt
    │   └── tests/
    │       └── test_week11.py
    ├── frontend/
    │   └── index.html
    ├── config/
    │   └── rollout.json
    └── logs/
        ├── experiment-events.json
        └── rollout-results.json

| 파일 | 역할 |
|---|---|
| app.py | Flask 애플리케이션 및 API |
| feature_flags.py | 환경 변수 및 사용자별 기능 제어 |
| ab_test.py | A/B 테스트 사용자 할당 |
| event_tracker.py | 이벤트 추적 및 JSON 로그 저장 |
| rollout.py | Canary 배포 및 자동 롤백 시뮬레이션 |
| rollout.json | 단계별 배포 설정 |
| index.html | 기능 확인용 웹 인터페이스 |
| test_week11.py | 자동화 테스트 |
| week11-ci.yml | GitHub Actions CI 워크플로우 |

## 3. Feature Flag 구현

### 3.1 Feature Flag 개념

Feature Flag는 기능의 활성화 여부를 설정값으로 제어하는 방식이다.
기능을 비활성화하기 위해 소스 코드를 삭제하거나 수정할 필요가 없으며,
특정 사용자에게만 신규 기능을 제공할 수 있다.

### 3.2 구현한 Feature Flag

| Feature Flag | 제어 기준 | 기본값 |
|---|---|---|
| NEW_UI | 환경 변수 | OFF |
| BETA_FEATURE | 환경 변수 및 사용자 ID | OFF |
| ADMIN_DASHBOARD | 환경 변수 및 사용자 권한 | OFF |

NEW_UI는 환경 변수에 따라 새로운 UI를 활성화한다.

BETA_FEATURE는 기능이 활성화되어 있고 사용자가 베타 사용자
목록에 포함되어 있을 경우에만 제공한다.

ADMIN_DASHBOARD는 기능이 활성화되어 있고 사용자의 권한이
admin일 경우에만 제공한다.

### 3.3 환경 변수 설정

    export NEW_UI=true
    export BETA_FEATURE=true
    export ADMIN_DASHBOARD=true
    export BETA_USERS=user02

Python의 os.getenv()를 이용하여 환경 변수의 값을 읽도록 구현하였다.
환경 변수가 설정되지 않았을 경우에는 기본적으로 기능을 비활성화한다.

환경 변수 변경 사항을 실행 중인 Flask 프로세스에 반영하기 위해서는
서버를 재시작해야 한다.

### 3.4 사용자 구성

| 사용자 ID | 권한 | 유형 |
|---|---|---|
| user01 | user | 일반 사용자 |
| user02 | user | 베타 사용자 |
| admin01 | admin | 관리자 |

### 3.5 사용자별 테스트 결과

GET /api/features API를 이용하여 사용자별 기능 활성화 여부를 확인하였다.

| Feature Flag | user01 | user02 | admin01 |
|---|---|---|---|
| NEW_UI | ON | ON | ON |
| BETA_FEATURE | OFF | ON | OFF |
| ADMIN_DASHBOARD | OFF | OFF | ON |

환경 변수 비활성화에 대한 자동화 테스트도 수행하였으며,
모든 Feature Flag가 OFF 상태로 반환되는 것을 검증하였다.

## 4. A/B 테스트 구현

### 4.1 실험 설계

기존 버튼과 신규 버튼의 디자인을 비교하는 실험을 구성하였다.

| 항목 | Variant A | Variant B |
|---|---|---|
| 실험 그룹 | 대조군 | 실험군 |
| 버튼 색상 | 파란색 | 초록색 |
| 목표 할당 비율 | 50% | 50% |
| 수집 이벤트 | 노출 및 클릭 | 노출 및 클릭 |

실험 식별자는 button_design_v1으로 설정하였다.

### 4.2 사용자 할당 알고리즘

Python의 hashlib 라이브러리를 이용하여 SHA-256 기반의
사용자 할당 알고리즘을 구현하였다.

실험 ID와 사용자 ID를 결합한 문자열의 해시값을 계산하고,
정수 변환 후 100으로 나눈 나머지를 사용하였다.

- 0~49: Variant A
- 50~99: Variant B

무작위 할당 대신 해시 기반 할당을 사용하여 동일한 사용자가
반복적으로 접속하더라도 동일한 Variant를 제공하도록 하였다.

### 4.3 사용자별 할당 결과

| 사용자 ID | 할당 결과 |
|---|---|
| user01 | Variant A |
| user02 | Variant B |
| admin01 | Variant B |

user01에 대해 API를 5회 반복 호출한 결과,
모든 요청에서 Variant A가 반환되었다.

### 4.4 가상 사용자 10,000명 분배 테스트

| 구분 | 목표 비율 | 실제 사용자 수 | 실제 비율 | 목표 대비 편차 |
|---|---:|---:|---:|---:|
| Variant A | 50% | 5,056명 | 50.56% | +0.56%p |
| Variant B | 50% | 4,944명 | 49.44% | -0.56%p |
| 합계 | 100% | 10,000명 | 100% | - |

목표 비율인 50:50에 근접한 분배 결과를 확인하였다.

해시 기반 사용자 할당은 개별 사용자의 그룹을 일관되게
유지하면서 전체 사용자를 비교적 균등하게 분배할 수 있었다.

단, 해당 결과는 실제 서비스 이용자가 아닌 가상 사용자 ID를
생성하여 수행한 분배 테스트이다.

## 5. 이벤트 추적 및 실험 로그

### 5.1 이벤트 유형

| 이벤트 | 발생 시점 |
|---|---|
| impression | 실험 버튼이 사용자에게 노출될 때 |
| click | 사용자가 실험 버튼을 클릭할 때 |

### 5.2 로그 데이터 구성

| 필드 | 내용 |
|---|---|
| timestamp | UTC 기준 이벤트 발생 시간 |
| experiment_id | 실험 식별자 |
| user_id | 사용자 식별자 |
| variant | 사용자의 실험 그룹 |
| event | 이벤트 유형 |

POST /api/events API를 구현하여 사용자 행동을 기록하였다.

클라이언트에서 Variant를 직접 입력받지 않고 서버에서 사용자 ID를
기반으로 다시 계산하여 실험 그룹을 기록하도록 구성하였다.

이벤트 기록 과정에서는 threading.Lock을 사용하여 동일 프로세스
내에서 발생할 수 있는 동시 파일 쓰기 충돌을 방지하였다.

### 5.3 예외 처리

허용되지 않은 이벤트 유형인 invalid를 전송하였을 때
HTTP 400 BAD REQUEST가 반환되는 것을 확인하였다.

### 5.4 실제 실험 로그 집계

curl을 이용한 API 테스트에서 최초 4건의 이벤트를 기록하였다.
이후 웹 화면에서 사용자 변경과 버튼 클릭을 수행하여
추가로 13건의 이벤트를 기록하였다.

총 17건의 실험 이벤트를 확인하였다.

| 사용자 | Variant | 노출 | 클릭 | 전체 이벤트 |
|---|---|---:|---:|---:|
| user01 | A | 3 | 2 | 5 |
| user02 | B | 3 | 7 | 10 |
| admin01 | B | 1 | 1 | 2 |
| 합계 | - | 7 | 10 | 17 |

동일 사용자가 버튼을 반복적으로 클릭할 경우 각각의 클릭이
독립된 이벤트로 저장되는 것을 확인하였다.

이번 실험은 이벤트 추적 기능 검증을 목적으로 수행하였으므로
수집된 클릭 횟수만으로 특정 Variant의 성과가 더 우수하다고
판단하지 않았다.

## 6. Canary 점진적 배포 (선택과제)

### 6.1 배포 전략

Canary 배포는 신규 버전을 일부 사용자에게 먼저 제공한 후
안정성을 확인하면서 배포 범위를 점진적으로 확대하는 전략이다.

이번 실습에서는 다음과 같은 배포 단계를 구성하였다.

    1% -> 10% -> 50% -> 100%

각 단계에서 헬스체크를 수행하고 정상일 경우 다음 단계로 진행한다.

### 6.2 배포 설정

배포 비율 및 버전 정보를 rollout.json 파일로 분리하였다.

| 설정 항목 | 값 |
|---|---|
| stable_version | v1.0.0 |
| canary_version | v1.1.0 |
| stages | 1, 10, 50, 100 |
| health_check.enabled | true |
| health_check.url | http://127.0.0.1:5011/health |
| rollback_on_failure | true |

SHA-256 해시 기반 사용자 할당 방식을 사용하여
배포 비율이 증가할수록 신규 버전 사용자 범위가 확대되도록 하였다.

### 6.3 정상 배포 시나리오

가상 사용자 10,000명을 대상으로 Canary 배포를 수행하였다.

| 목표 비율 | 신규 버전 사용자 | 기존 버전 사용자 | 실제 비율 | 헬스체크 |
|---|---:|---:|---:|---|
| 1% | 80 | 9,920 | 0.80% | healthy |
| 10% | 970 | 9,030 | 9.70% | healthy |
| 50% | 5,095 | 4,905 | 50.95% | healthy |
| 100% | 10,000 | 0 | 100.00% | healthy |

모든 단계에서 헬스체크가 성공하였으며 최종 배포 비율은
100%로 확인되었다.

해시 기반 할당 특성으로 인해 일부 단계에서 목표 비율과
실제 사용자 비율 사이에 차이가 발생하였다.

## 7. 헬스체크 기반 자동 롤백 (선택과제)

### 7.1 HTTP 헬스체크

Flask의 /health API를 이용하여 서버 응답 상태를 확인하였다.

| 요청 | HTTP 응답 | 상태 |
|---|---|---|
| /health | 200 OK | healthy |
| /health?simulate_failure=true | 503 SERVICE UNAVAILABLE | unhealthy |

Python 내장 urllib 라이브러리를 이용하여 실제 HTTP 요청을
전송하고 응답 상태에 따라 배포 진행 여부를 결정하도록 하였다.

### 7.2 장애 발생 시나리오

50% 배포 단계에서 의도적으로 HTTP 503 응답을 발생시켰다.

    1% 배포 -> 헬스체크 성공
    10% 배포 -> 헬스체크 성공
    50% 배포 -> 헬스체크 실패
    10% 상태로 자동 롤백
    추가 배포 중단

### 7.3 자동 롤백 결과

| 배포 단계 | 상태 | 처리 결과 |
|---|---|---|
| 1% | healthy | 다음 단계 진행 |
| 10% | healthy | 다음 단계 진행 |
| 50% | unhealthy | 자동 롤백 |
| 100% | 미실행 | 배포 중단 |

| 검증 항목 | 실제 결과 |
|---|---|
| 장애 발생 비율 | 50% |
| 장애 발생 시 신규 버전 사용자 | 5,095명 |
| 롤백 대상 비율 | 10% |
| 롤백 후 신규 버전 사용자 | 970명 |
| 최종 배포 비율 | 10% |
| 추가 배포 실행 여부 | 미실행 |

초기 구현에서는 이전 정상 배포 비율을 로그에 기록하는 방식으로
롤백을 시뮬레이션하였다.

이후 HTTP 헬스체크와 현재 활성 배포 비율을 연동하도록 개선하여,
장애 발생 시 시뮬레이션 배포 상태가 실제로 이전 비율로 복구되고
사용자 할당 인원도 함께 복구되는 것을 확인하였다.

전체 결과는 rollout-results.json 파일에 저장하였다.

## 8. 프론트엔드 연동

### 8.1 웹 인터페이스 구성

Flask에서 HTML 파일을 제공하도록 구성하여 별도의
프론트엔드 서버 없이 웹 화면에서 기능을 검증하였다.

접속 주소:

    http://localhost:5011/demo

웹 화면에는 다음 기능을 구성하였다.

- 일반 사용자, 베타 사용자, 관리자 선택
- Feature Flag별 ON/OFF 상태 표시
- NEW_UI에 따른 배경색 변경
- 베타 사용자 및 관리자 전용 콘텐츠 표시
- A/B Variant 및 버튼 색상 변경
- 노출 및 클릭 이벤트 자동 기록
- Canary 배포 결과 및 롤백 결과 표시

### 8.2 일반 사용자

일반 사용자는 NEW_UI만 활성화되며 Variant A의
파란색 버튼이 표시되는 것을 확인하였다.

### 8.3 베타 사용자

베타 사용자는 NEW_UI와 BETA_FEATURE가 활성화되며
Variant B의 초록색 버튼과 베타 전용 문구가 표시되었다.

### 8.4 관리자

관리자는 NEW_UI와 ADMIN_DASHBOARD가 활성화되며
Variant B의 초록색 버튼과 관리자 전용 문구가 표시되었다.

웹 화면에서 사용자를 변경하거나 버튼을 클릭하면
실험 이벤트가 JSON 로그에 추가되는 것도 확인하였다.

## 9. 자동화 테스트

### 9.1 테스트 구성

Python 내장 unittest를 이용하여 총 12개의 자동화 테스트를 작성하였다.

| 테스트 항목 | 검증 내용 | 결과 |
|---|---|---|
| test_general_user | 일반 사용자 기능 제어 | PASS |
| test_beta_user | 베타 사용자 기능 제어 | PASS |
| test_admin_user | 관리자 기능 제어 | PASS |
| test_disabled_flags | 환경 변수 OFF 제어 | PASS |
| test_variant_consistency | 동일 사용자 할당 일관성 | PASS |
| test_variant_distribution | A/B 사용자 분배 비율 | PASS |
| test_event_tracking | 이벤트 기록 및 저장 | PASS |
| test_invalid_event | 잘못된 이벤트 차단 | PASS |
| test_health_check | HTTP 200 및 503 응답 | PASS |
| test_canary_assignment | 신규 및 기존 버전 할당 | PASS |
| test_normal_rollout | 정상 점진적 배포 | PASS |
| test_automatic_rollback | 장애 발생 시 자동 롤백 | PASS |

### 9.2 로컬 테스트 결과

    python -m unittest discover -s tests -v

실행 결과:

    Ran 12 tests in 0.210s

    OK

모든 테스트가 정상적으로 통과하였다.

이벤트 추적 테스트에서는 임시 디렉터리를 사용하여
기존 실험 로그가 변경되지 않도록 구성하였다.

롤아웃 자동화 테스트에서는 mock을 활용하여 헬스체크 결과를
제어하였다. 실제 HTTP 통신은 별도의 수동 실습에서 검증하였다.

## 10. GitHub Actions CI

### 10.1 워크플로우 구성

워크플로우 파일:

    .github/workflows/week11-ci.yml

| 설정 항목 | 내용 |
|---|---|
| Workflow 이름 | Week 11 Feature Flags CI |
| Runner | ubuntu-latest |
| Python Matrix | 3.11, 3.12, 3.13 |
| 실행 이벤트 | push, pull_request, workflow_dispatch |
| 실행 조건 | week11 관련 파일 변경 |
| 권한 | contents: read |

11주차 관련 파일에 변경 사항이 발생할 경우
자동화 테스트가 실행되도록 구성하였다.

### 10.2 실행 결과

| Python 버전 | Job 실행 시간 | 결과 |
|---|---:|---|
| 3.11 | 12초 | Success |
| 3.12 | 9초 | Success |
| 3.13 | 12초 | Success |

세 가지 Python 버전의 Matrix Job이 모두 성공하였다.

동일한 12개 테스트를 세 가지 Python 버전에서 실행하도록
구성하여 Python 버전별 호환성을 검증하였다.

## 11. GitHub 협업 및 브랜치 관리

GitHub Flow 방식에 따라 main 브랜치에서 기능 브랜치를 생성하였다.

    main
      |
      +-- feature/week11-feature-flags
            |
            +-- Feature Flag 구현
            +-- A/B 테스트 구현
            +-- 이벤트 추적 구현
            +-- Canary 배포 및 자동 롤백
            +-- 프론트엔드 연동
            +-- 자동화 테스트 및 CI
            |
            +-- Pull Request
            |
          main 병합

기능별로 커밋을 분리하고 Conventional Commits 형식을 적용하였다.

GitHub 웹에서 기존 Pull Request 템플릿을 활용하여 변경 사항,
테스트 결과, 코드 리뷰 요청 사항 등을 정리하였다.

기능 브랜치 병합 후 사용이 종료된 브랜치를 정리하였다.

## 12. 실습 요구사항 달성 여부

| 구분 | 요구사항 | 결과 |
|---|---|---|
| 필수 | Feature Flag 3개 이상 | 완료 |
| 필수 | 환경 변수 기반 토글 | 완료 |
| 필수 | 대상 사용자 기반 토글 | 완료 |
| 필수 | A/B Variant 2개 구성 | 완료 |
| 필수 | 사용자 할당 일관성 | 완료 |
| 필수 | 이벤트 추적 로직 | 완료 |
| 선택 | Canary 1%-10%-50%-100% | 완료 |
| 선택 | 헬스체크 기반 자동 롤백 시뮬레이션 | 완료 |
| 추가 | 프론트엔드 연동 | 완료 |
| 추가 | 가상 사용자 10,000명 검증 | 완료 |
| 추가 | 로컬 자동화 테스트 12개 | 완료 |
| 추가 | GitHub Actions Matrix CI | 완료 |

## 13. 구현 제한 사항 및 개선 방향

이번 실습은 Feature Flag 및 점진적 배포의 동작 원리를
검증하는 것을 목적으로 진행하였다.

- 실제 사용자 인증 대신 실습용 사용자 ID와 권한을 사용하였다.
- 환경 변수 변경 시 Flask 서버 재시작이 필요하다.
- 이벤트 데이터는 데이터베이스 대신 JSON 파일에 저장하였다.
- 파일 쓰기 잠금은 단일 프로세스 내에서만 동작한다.
- 반복 클릭을 별도 이벤트로 기록하므로 실제 A/B 실험 성과를
  평가하기 위해서는 추가적인 집계 기준이 필요하다.
- Canary 배포는 실제 클라우드 서버 간 트래픽 분산이 아닌
  가상 사용자 기반 시뮬레이션으로 구현하였다.
- 헬스체크는 실제 HTTP 통신을 사용하였으나 장애 응답은
  실습을 위해 의도적으로 발생시켰다.

향후 실제 서비스에 적용할 경우 사용자 인증, 데이터베이스,
실시간 Feature Flag 관리 시스템 및 실제 트래픽 분산 환경을
추가하여 개선할 수 있을 것으로 판단된다.

## 14. 실습 회고

이번 실습을 통해 기능을 개발하는 과정과 해당 기능을 사용자에게
공개하는 과정을 분리하여 관리할 수 있다는 점을 확인하였다.

Feature Flag를 사용하면 사용자 유형이나 환경에 따라 기능을
제어할 수 있으며, 신규 기능의 제공 범위를 조절할 수 있다.

A/B 테스트에서는 단순히 사용자를 무작위로 나누는 것이 아니라
동일 사용자에게 일관된 실험 환경을 제공하는 것이 중요하다는
점을 학습하였다.

또한 사용자 10,000명을 대상으로 실험 그룹을 할당하면서
목표 분배 비율과 실제 결과를 수치로 비교할 수 있었다.

Canary 배포 실습에서는 신규 버전을 한 번에 모든 사용자에게
제공하는 것보다 단계적으로 제공하고, 문제가 발생했을 때
이전 정상 상태로 복구하는 과정이 중요하다는 것을 확인하였다.

특히 처음에는 롤백 결정을 로그에 기록하는 수준으로 구현하였으나,
이후 실제 HTTP 헬스체크와 시뮬레이션 배포 상태를 연동하면서
장애 감지와 상태 복구의 관계를 구체적으로 이해할 수 있었다.

마지막으로 로컬 테스트뿐 아니라 GitHub Actions Matrix를
활용하여 여러 Python 버전에서도 동일한 테스트를 실행하도록
구성하였다.

이번 실습을 통해 기능 제어, 사용자 실험, 배포 안정성 및
자동화 테스트가 서로 연결되어 있음을 학습하였다.

## 15. 관련 링크

- [GitHub Repository](https://github.com/lmlalalala/OSS_SW_Programming)
- [11주차 실습 코드](./week11)
- [Feature Flag 구현](./week11/backend/feature_flags.py)
- [A/B 테스트 구현](./week11/backend/ab_test.py)
- [이벤트 추적 모듈](./week11/backend/event_tracker.py)
- [실험 이벤트 로그](./week11/logs/experiment-events.json)
- [Canary 배포 구현](./week11/backend/rollout.py)
- [롤아웃 설정](./week11/config/rollout.json)
- [롤아웃 검증 결과](./week11/logs/rollout-results.json)
- [프론트엔드](./week11/frontend/index.html)
- [자동화 테스트](./week11/backend/tests/test_week11.py)
- [GitHub Actions 워크플로우](./.github/workflows/week11-ci.yml)
- [GitHub Actions 실행 내역](https://github.com/lmlalalala/OSS_SW_Programming/actions)


## 16. 실습 증빙 이미지

### 16.1 일반 사용자 Feature Flag 및 Variant A

![일반 사용자 실행 화면](./images/week11/week11-general-user.png)

- NEW_UI 활성화
- BETA_FEATURE 및 ADMIN_DASHBOARD 비활성화
- Variant A 및 파란색 버튼 표시

### 16.2 베타 사용자 Feature Flag 및 Variant B

![베타 사용자 실행 화면](./images/week11/week11-beta-user.png)

- NEW_UI 및 BETA_FEATURE 활성화
- ADMIN_DASHBOARD 비활성화
- Variant B 및 초록색 버튼 표시

### 16.3 관리자 Feature Flag 및 Variant B

![관리자 실행 화면](./images/week11/week11-admin-user.png)

- NEW_UI 및 ADMIN_DASHBOARD 활성화
- BETA_FEATURE 비활성화
- 관리자 전용 콘텐츠 및 Variant B 표시

### 16.4 Canary 점진적 배포 및 자동 롤백

![Canary 배포 및 자동 롤백](./images/week11/week11-canary-rollout.png)

- 1%, 10%, 50%, 100% 단계별 배포 결과
- 50% 단계에서 헬스체크 실패 시 10%로 자동 롤백
- 롤백 후 신규 버전 사용자 970명 확인

### 16.5 GitHub Actions - Python 3.11

![Python 3.11 CI 실행 결과](./images/week11/week11-ci-python311.png)

### 16.6 GitHub Actions - Python 3.12

![Python 3.12 CI 실행 결과](./images/week11/week11-ci-python312.png)

### 16.7 GitHub Actions - Python 3.13

![Python 3.13 CI 실행 결과](./images/week11/week11-ci-python313.png)

세 가지 Python 버전의 Matrix Job에서 모두 성공한 것을 확인하였다.

