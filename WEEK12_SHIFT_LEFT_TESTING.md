# [12주차] Shift-Left 테스트 자동화

## 1. 과제 개요

### 1.1 실습 목적

개발 초기 단계부터 테스트를 수행하는 Shift-Left Testing의 개념을 이해하고, TDD(Test-Driven Development)를 적용하여 기능을 구현한다.

Jest를 활용하여 단위 테스트와 코드 커버리지를 측정하고, GitHub Actions를 통해 테스트가 자동으로 실행되는 CI 환경을 구축한다.

추가로 Playwright 기반 E2E 테스트, 실패 스크린샷 자동 수집, 기존 레거시 코드의 테스트 보강 및 리팩토링을 수행한다.

### 1.2 과제 요구사항 및 달성 결과

| 구분 | 요구사항 | 달성 결과 |
|---|---|---|
| 필수 | 단위 테스트 구현 | Jest 기반 테스트 작성 완료 |
| 필수 | 코드 커버리지 80% 이상 | 100% 달성 |
| 필수 | CI 자동 실행 | GitHub Actions 구축 완료 |
| 필수 | 핵심 기능 5개 이상 구현 | 5개 구현 |
| 필수 | TDD Red-Green-Refactor 적용 | 기능별 적용 완료 |
| 선택 | Playwright E2E 시나리오 1개 | 계산기 시나리오 구현 |
| 선택 | 실패 스크린샷 Artifact 저장 | 의도적 실패 실험으로 검증 |
| 선택 | 레거시 코드 테스트 보강 | 14개 테스트 추가 |
| 선택 | 리팩토링 안정성 검증 | 전후 테스트 및 커버리지 비교 완료 |

---

## 2. 개발 환경

| 항목 | 사용 환경 |
|---|---|
| 운영체제 | Windows |
| 터미널 | Git Bash |
| 개발 도구 | Visual Studio Code |
| Node.js | v24.11.0 |
| npm | 10.8.1 |
| 단위 테스트 | Jest 30.5.2 |
| E2E 테스트 | Playwright 1.66.0 |
| 테스트 브라우저 | Chromium |
| CI/CD | GitHub Actions |
| CI Runner | ubuntu-latest |
| 버전 관리 | Git / GitHub |

### 2.1 프로젝트 구조

기존 과제에 미치는 영향을 최소화하기 위해 12주차 전용 디렉터리를 구성하였다.

```text
OSS_SW_Programming/
├── .github/
│   └── workflows/
│       └── week12-testing.yml
├── week9/
│   ├── index.js
│   ├── test.js
│   └── package.json
├── week12/
│   ├── src/
│   │   └── utils.js
│   ├── tests/
│   │   ├── utils.test.js
│   │   └── legacy.test.js
│   ├── e2e/
│   │   └── calculator.spec.js
│   ├── public/
│   │   └── index.html
│   ├── server.js
│   ├── jest.config.js
│   ├── playwright.config.js
│   ├── package.json
│   └── package-lock.json
├── images/
│   └── week12/
└── WEEK12_SHIFT_LEFT_TESTING.md
```

---

## 3. Shift-Left Testing

### 3.1 개념

Shift-Left Testing은 개발이 완료된 이후에 테스트를 수행하는 방식과 달리, 소프트웨어 개발 초기 단계부터 테스트를 수행하여 결함을 조기에 발견하는 개발 방식이다.

```text
기존 개발 방식

설계 → 개발 → 빌드 → 테스트 → 배포
                       ↑
                    결함 발견


Shift-Left 방식

설계 → 개발 → 빌드 → 테스트 → 배포
  ↑      ↑      ↑
  └──── 지속적인 테스트 ────┘
```

### 3.2 이번 과제의 적용 방법

- 기능 구현 전에 테스트 코드를 작성하였다.
- 테스트 실패를 확인한 후 기능을 구현하였다.
- 리팩토링 이후 기존 테스트를 다시 실행하였다.
- Push 및 Pull Request 이벤트에서 테스트가 자동 실행되도록 구성하였다.
- 커버리지 기준 미달 시 CI가 실패하도록 설정하였다.
- 기존 9주차 코드에도 회귀 테스트를 추가하였다.

이를 통해 테스트를 개발 이후의 별도 작업이 아닌 개발 과정의 일부로 적용하였다.

---

## 4. TDD 기반 핵심 기능 구현

### 4.1 Red-Green-Refactor 사이클

TDD는 테스트 코드를 먼저 작성한 후 테스트를 통과하는 기능을 구현하는 개발 방식이다.

| 단계 | 의미 | 수행 작업 |
|---|---|---|
| Red | 테스트 실패 | 구현되지 않은 기능의 테스트 작성 |
| Green | 테스트 성공 | 테스트를 통과하는 기능 구현 |
| Refactor | 코드 개선 | 기존 동작을 유지하면서 코드 개선 |

각 기능에 대해 테스트 작성, 기능 구현, 리팩토링 작업을 구분하여 Git 커밋으로 기록하였다.

### 4.2 핵심 기능 구성

| 번호 | 함수명 | 기능 | 테스트 수 |
|---|---|---|---:|
| 1 | add() | 두 숫자의 합 계산 | 3 |
| 2 | divide() | 나눗셈 및 0으로 나누기 예외 처리 | 3 |
| 3 | isValidEmail() | 이메일 형식 검사 | 7 |
| 4 | calculateAverage() | 배열의 평균 계산 | 4 |
| 5 | removeDuplicates() | 배열 중복 제거 | 4 |
| 합계 | | | 21 |

### 4.3 Red 단계

덧셈 함수를 구현하기 전에 다음 테스트를 작성하였다.

```javascript
const { add } = require('../src/utils');

describe('add', () => {
  test('adds two positive numbers', () => {
    expect(add(2, 3)).toBe(5);
  });

  test('adds negative numbers', () => {
    expect(add(-2, -3)).toBe(-5);
  });

  test('adds zero', () => {
    expect(add(5, 0)).toBe(5);
  });
});
```

함수가 구현되지 않은 상태에서 테스트를 실행하였다.

```bash
npm test
```

실행 결과 `TypeError: add is not a function` 오류가 발생하였으며, 테스트 3개가 모두 실패하였다.

이는 구현 전에 테스트를 작성하였기 때문에 발생한 의도적인 실패이다.

![TDD Red 단계](images/week12/week12-tdd-red.png)

### 4.4 Green 단계

테스트를 통과하기 위한 덧셈 함수를 구현하였다.

```javascript
function add(a, b) {
  return a + b;
}

module.exports = { add };
```

기능 구현 이후 동일한 테스트를 실행하여 3개의 테스트가 모두 통과하는 것을 확인하였다.

![TDD Green 단계](images/week12/week12-tdd-green.png)

### 4.5 Refactor 단계

덧셈 함수는 이미 간결하게 구현되어 있었으므로 반복되는 테스트 코드를 `test.each()`를 활용하여 개선하였다.

```javascript
const { add } = require('../src/utils');

describe('add', () => {
  test.each([
    [2, 3, 5],
    [-2, -3, -5],
    [5, 0, 5]
  ])('add(%i, %i) returns %i', (a, b, expected) => {
    expect(add(a, b)).toBe(expected);
  });
});
```

리팩토링 이후에도 기존 테스트 3개가 모두 통과하였으며, 커버리지 100%를 확인하였다.

![TDD Refactor 단계](images/week12/week12-tdd-refactor.png)

### 4.6 기능별 리팩토링 내용

| 기능 | 개선 내용 |
|---|---|
| 덧셈 | test.each()를 활용한 반복 테스트 코드 제거 |
| 나눗셈 | 예외 발생 이후 불필요한 else 제거 |
| 이메일 검증 | 정규표현식의 test() 반환값 직접 활용 |
| 평균 계산 | 반복문을 reduce() 메서드로 개선 |
| 중복 제거 | 반복문과 includes()를 Set 자료구조로 개선 |

모든 리팩토링 과정에서 기존 테스트를 재실행하여 기능의 동작이 유지되는지 확인하였다.

### 4.7 최종 기능 코드

파일: `week12/src/utils.js`

```javascript
function add(a, b) {
  return a + b;
}

function divide(a, b) {
  if (b === 0) {
    throw new Error('Cannot divide by zero');
  }

  return a / b;
}

function isValidEmail(email) {
  if (typeof email !== 'string') {
    return false;
  }

  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function calculateAverage(numbers) {
  if (numbers.length === 0) {
    return 0;
  }

  const sum = numbers.reduce((total, number) => total + number, 0);

  return sum / numbers.length;
}

function removeDuplicates(items) {
  return [...new Set(items)];
}

module.exports = {
  add,
  divide,
  isValidEmail,
  calculateAverage,
  removeDuplicates
};
```

빈 배열의 평균은 실습에서 정의한 요구사항에 따라 0을 반환하도록 구현하였다.

이메일 검증은 기본적인 문자열 형식 검사이며, 실제 이메일 주소의 존재 여부까지 검증하지는 않는다.

---

## 5. Jest 단위 테스트 및 커버리지

### 5.1 테스트 구성

정상 입력뿐만 아니라 경계값과 예외 상황도 검증하도록 테스트를 구성하였다.

| 기능 | 주요 테스트 항목 |
|---|---|
| add() | 양수, 음수, 0 |
| divide() | 정상 나눗셈, 소수점 결과, 0으로 나누기 |
| isValidEmail() | 정상 이메일, 잘못된 형식, 공백, 빈 문자열, null |
| calculateAverage() | 일반 배열, 원소 1개, 빈 배열, 소수점 평균 |
| removeDuplicates() | 숫자 중복, 문자열 중복, 빈 배열, 중복 없는 배열 |

### 5.2 커버리지 기준

Jest 설정에 다음과 같이 최소 커버리지 기준을 설정하였다.

```javascript
coverageThreshold: {
  global: {
    branches: 80,
    functions: 80,
    lines: 80,
    statements: 80
  }
}
```

| 지표 | 의미 |
|---|---|
| Statements | 전체 실행 구문의 실행 비율 |
| Branches | 조건문의 분기 실행 비율 |
| Functions | 전체 함수의 실행 비율 |
| Lines | 전체 코드 라인의 실행 비율 |

테스트가 통과하더라도 설정된 커버리지 기준을 충족하지 못하면 Jest가 실패하도록 구성하였다.

### 5.3 단위 테스트 실행 결과

```bash
npm run coverage
```

| 항목 | 결과 |
|---|---:|
| Test Suites | 1/1 PASS |
| Tests | 21/21 PASS |
| Statements | 100% |
| Branches | 100% |
| Functions | 100% |
| Lines | 100% |

과제에서 요구한 최소 커버리지 80%보다 20%p 높은 결과를 달성하였다.

![신규 기능 최종 커버리지](images/week12/week12-final-coverage.png)

---

## 6. GitHub Actions 기반 CI 자동화

### 6.1 워크플로우 구성

워크플로우 파일:

[week12-testing.yml](.github/workflows/week12-testing.yml)

Push, Pull Request 및 수동 실행 이벤트를 통해 테스트가 자동으로 수행되도록 구성하였다.

주차별 경로 필터를 설정하여 관련 코드가 변경되었을 때 워크플로우가 실행되도록 하였다.

최종 워크플로우에서는 신규 코드와 레거시 코드의 변경 사항을 모두 감지한다.

```yaml
paths:
  - 'week12/**'
  - 'week9/**'
  - '.github/workflows/week12-testing.yml'
```

### 6.2 CI 실행 과정

```text
Push / Pull Request / 수동 실행
                ↓
        GitHub Actions
                ↓
    ┌───────────┴───────────┐
    ↓                       ↓
Jest Unit Test       Playwright E2E
    ↓                       ↓
의존성 설치             브라우저 설치
    ↓                       ↓
단위 테스트             웹서버 실행
    ↓                       ↓
커버리지 검증           E2E 테스트
    ↓                       ↓
Coverage Artifact    실패 Screenshot
```

### 6.3 주요 설정

| 설정 | 역할 |
|---|---|
| actions/checkout | 저장소 소스 코드 가져오기 |
| actions/setup-node | Node.js 실행 환경 구성 |
| npm ci | Lock 파일 기반 의존성 설치 |
| npm run coverage | 단위 테스트 및 커버리지 검증 |
| npm cache | npm 의존성 캐싱 |
| actions/upload-artifact | 테스트 결과 파일 저장 |
| retention-days | Artifact 보관 기간 설정 |

### 6.4 초기 CI 실행 결과

Jest 테스트를 GitHub Actions에 연동한 초기 실행에서 정상적으로 테스트 및 커버리지 검증이 수행되었다.

| 항목 | 결과 |
|---|---|
| 실행 브랜치 | feature/week12-tdd |
| 실행 커밋 | a2c54b9 |
| Workflow 실행 시간 | 13초 |
| Jest Job 실행 시간 | 10초 |
| CI 결과 | Success |
| Coverage Artifact | 18.2 KB |

![초기 CI 실행 성공](images/week12/week12-ci-success.png)

![CI 단위 테스트 실행 결과](images/week12/week12-ci-coverage.png)

### 6.5 커버리지 보고서 Artifact

커버리지 측정 결과가 CI 실행 이후에도 확인 가능하도록 Artifact 업로드를 구성하였다.

```yaml
- name: Upload coverage report
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: week12-coverage-report
    path: week12/coverage/
    retention-days: 14
```

![커버리지 Artifact 생성 결과](images/week12/week12-coverage-artifact.png)

---

## 7. Playwright 기반 E2E 테스트

### 7.1 E2E 테스트 개요

단위 테스트는 개별 함수의 동작을 검증하지만, E2E 테스트는 실제 사용자의 서비스 이용 흐름을 검증한다.

이번 실습에서는 기존 TDD 과정에서 구현한 add() 함수를 활용하여 간단한 웹 계산기를 구성하였다.

### 7.2 서비스 구조

```text
사용자 브라우저
       ↓
public/index.html
       ↓
HTTP 요청
/api/add?a=10&b=20
       ↓
Node.js server.js
       ↓
src/utils.js
       ↓
add(10, 20)
       ↓
JSON 응답
{"result":30}
       ↓
브라우저 결과 출력
```

별도의 프론트엔드 프레임워크 없이 HTML, JavaScript 및 Node.js의 HTTP 모듈을 활용하였다.

### 7.3 E2E 시나리오

| 순서 | 사용자 동작 | 기대 결과 |
|---|---|---|
| 1 | 웹페이지 접속 | 계산기 화면 표시 |
| 2 | 첫 번째 숫자 입력 | 10 입력 |
| 3 | 두 번째 숫자 입력 | 20 입력 |
| 4 | 계산 버튼 클릭 | 서버에 덧셈 요청 |
| 5 | 계산 결과 확인 | 30 출력 |

### 7.4 E2E 테스트 코드

파일: `week12/e2e/calculator.spec.js`

```javascript
const { test, expect } = require('@playwright/test');

test('user can calculate the sum of two numbers', async ({ page }) => {
  await page.goto('/');

  await page.locator('#first').fill('10');
  await page.locator('#second').fill('20');

  await page.locator('#calculate').click();

  await expect(page.locator('#result')).toHaveText('30');
});
```

### 7.5 Playwright 설정

```javascript
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './e2e',

  use: {
    browserName: 'chromium',
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure'
  },

  outputDir: 'test-results',

  webServer: {
    command: 'node server.js',
    url: 'http://localhost:3000',
    reuseExistingServer: false
  }
});
```

webServer 설정을 통해 테스트 실행 시 웹서버가 자동으로 시작되도록 구성하였다.

screenshot 옵션은 테스트 실패 시에만 브라우저 화면을 저장하도록 설정하였다.

### 7.6 로컬 실행 결과

```bash
npm run test:e2e
```

Playwright를 통해 계산기 접속, 숫자 입력, 버튼 클릭 및 결과 확인 시나리오를 검증하였다.

![Playwright 로컬 실행 성공](images/week12/week12-e2e-success.png)

### 7.7 E2E CI 자동화

기존 Jest Job과 별도로 Playwright E2E Job을 추가하였다.

두 Job 사이에 별도의 실행 의존성을 설정하지 않아 병렬 실행이 가능하도록 구성하였다.

![Jest 및 Playwright CI 실행 성공](images/week12/week12-e2e-ci-success.png)

---

## 8. E2E 실패 스크린샷 자동 수집 실험

### 8.1 실험 목적

정상적인 테스트 실행뿐만 아니라 테스트 실패 시에도 원인 분석에 필요한 자료를 자동으로 수집할 수 있는지 확인하고자 하였다.

### 8.2 의도적인 실패 발생

계산기의 실제 결과는 30이지만, E2E 테스트의 기대값을 일시적으로 999로 변경하였다.

```javascript
await expect(page.locator('#result')).toHaveText('999');
```

변경된 테스트를 작업 브랜치에 Push하여 GitHub Actions에서 의도적인 실패가 발생하도록 하였다.

### 8.3 실패 실행 결과

| 검증 항목 | 결과 |
|---|---|
| Jest Unit Test | Success |
| Playwright E2E Test | Failure |
| 기대값 | 999 |
| 실제 결과 | 30 |
| 종료 코드 | 1 |
| 실패 스크린샷 | test-failed-1.png |

단위 테스트는 정상적으로 통과하였으며, E2E 테스트만 의도한 대로 실패하였다.

![의도적인 E2E CI 실패](images/week12/week12-e2e-ci-failure.png)

![E2E 실패 상세 로그](images/week12/week12-e2e-failure-log.png)

### 8.4 실패 Artifact 자동 업로드

다음과 같이 테스트 실패 시 스크린샷이 자동으로 업로드되도록 설정하였다.

```yaml
- name: Upload failure screenshots
  if: failure()
  uses: actions/upload-artifact@v4
  with:
    name: week12-e2e-failure-screenshots
    path: week12/test-results/**/*.png
    retention-days: 14
```

실험 결과 실패 스크린샷 Artifact가 정상적으로 생성되었다.

| 항목 | 결과 |
|---|---|
| Artifact 이름 | week12-e2e-failure-screenshots |
| Artifact 크기 | 7.52 KB |
| 브라우저 스크린샷 | 생성 확인 |

![실패 스크린샷 Artifact](images/week12/week12-e2e-failure-artifact.png)

Artifact를 다운로드하여 실제 실패 당시의 브라우저 화면도 확인하였다.

![자동 수집된 브라우저 화면](images/week12/week12-e2e-failure-browser.png)

### 8.5 테스트 정상 복구

실패 증빙 자료를 확보한 이후 테스트의 기대값을 다시 30으로 복구하였다.

```javascript
await expect(page.locator('#result')).toHaveText('30');
```

복구된 코드를 커밋하고 Push하여 정상적인 테스트가 수행되도록 하였다.

의도적인 실패는 기능 오류가 아닌 실패 대응 자동화 검증을 위한 실험이며, 최종 코드에는 잘못된 기대값이 남아 있지 않다.

---

## 9. 레거시 코드 테스트 보강

### 9.1 대상 선정

9주차에 구현한 npm 유틸리티 패키지를 레거시 코드 테스트 대상으로 선정하였다.

기존 패키지에는 Lodash 기반 카멜 케이스 변환 기능과 배열 중복 제거 기능이 구현되어 있었다.

파일: `week9/index.js`

```javascript
const _ = require('lodash');

function toCamelCase(text) {
    return _.camelCase(text);
}

function removeDuplicates(items) {
    return _.uniq(items);
}

module.exports = {
    toCamelCase,
    removeDuplicates
};
```

기존 테스트는 각 기능별 정상 입력을 확인하는 2개의 테스트로 구성되어 있었다.

### 9.2 테스트 보강

기존 테스트를 삭제하거나 수정하지 않고, 12주차 Jest 테스트 환경에서 레거시 코드에 대한 테스트를 추가하였다.

파일: `week12/tests/legacy.test.js`

| 기능 | 기존 테스트 | 추가 Jest 테스트 |
|---|---:|---:|
| toCamelCase() | 1 | 7 |
| removeDuplicates() | 1 | 7 |
| 합계 | 2 | 14 |

카멜 케이스 변환에서는 대문자, 하이픈, 언더스코어, 빈 문자열 및 null 입력을 검증하였다.

배열 중복 제거에서는 숫자 및 문자열 중복, 빈 배열, 원소 순서 유지, 숫자와 문자열 자료형의 구분을 검증하였다.

### 9.3 리팩토링 전 검증

기존 코드의 동작을 변경하기 전에 보강된 테스트를 실행하여 기준 결과를 확보하였다.

| 항목 | 결과 |
|---|---|
| 신규 기능 테스트 | 21/21 PASS |
| 레거시 추가 테스트 | 14/14 PASS |
| 전체 Jest 테스트 | 35/35 PASS |
| 신규 코드 커버리지 | 100% |
| 레거시 코드 커버리지 | 100% |

![레거시 리팩토링 전 테스트](images/week12/week12-legacy-before.png)

---

## 10. 레거시 코드 리팩토링 및 안정성 검증

### 10.1 리팩토링 내용

기존 코드에서는 Lodash 모듈을 `_`라는 이름으로 가져와 사용하였다.

구조 분해 할당을 활용하여 실제 사용하는 함수가 명확하게 드러나도록 변경하였다.

#### Before

```javascript
const _ = require('lodash');

function toCamelCase(text) {
    return _.camelCase(text);
}

function removeDuplicates(items) {
    return _.uniq(items);
}
```

#### After

```javascript
const { camelCase, uniq } = require('lodash');

function toCamelCase(text) {
    return camelCase(text);
}

function removeDuplicates(items) {
    return uniq(items);
}

module.exports = {
    toCamelCase,
    removeDuplicates
};
```

이번 변경의 목적은 코드의 가독성과 사용하는 의존 함수의 명확성을 개선하는 것이다.

기존 함수의 인터페이스, 반환값, Lodash 의존성 및 패키지 버전은 변경하지 않았다.

### 10.2 리팩토링 후 검증

기존 9주차 테스트와 12주차 Jest 테스트를 동일하게 재실행하였다.

![레거시 리팩토링 후 테스트](images/week12/week12-legacy-after.png)

### 10.3 리팩토링 전후 비교

| 검증 항목 | Before | After |
|---|---:|---:|
| 신규 기능 Jest 테스트 | 21/21 | 21/21 |
| 레거시 Jest 테스트 | 14/14 | 14/14 |
| 전체 Jest 테스트 | 35/35 | 35/35 |
| Statements | 100% | 100% |
| Branches | 100% | 100% |
| Functions | 100% | 100% |
| Lines | 100% | 100% |

리팩토링 전후 동일한 테스트가 통과하고 커버리지가 유지되는 것을 확인하였다.

이를 통해 작성된 테스트의 검증 범위 내에서 기존 기능의 동작이 유지됨을 확인하였다.

### 10.4 기존 패키지 배포 영향 검토

9주차 npm 패키지 배포 워크플로우는 다음과 같이 태그 기반으로 구성되어 있다.

```yaml
on:
  push:
    tags:
      - 'week9-v*'
```

이번 작업에서는 배포 태그를 생성하지 않았으며, 기존 패키지 버전인 1.0.1을 유지하였다.

따라서 레거시 코드 수정에 따른 npm 패키지 재배포는 수행하지 않았다.

---

## 11. 트러블슈팅

### 11.1 문제 상황

12주차 Jest 환경에서 9주차 레거시 테스트를 추가한 이후 테스트 35개는 모두 정상적으로 통과하였다.

그러나 커버리지 결과표에는 12주차의 utils.js만 표시되고 9주차 index.js가 표시되지 않았다.

### 11.2 해결 과정

| 순서 | 시도한 방법 | 결과 |
|---|---|---|
| 1 | collectCoverageFrom에 week9/index.js 추가 | 미해결 |
| 2 | rootDir을 저장소 최상위로 변경 | 미해결 |
| 3 | jest --showConfig로 실제 설정값 확인 | 설정 정상 확인 |
| 4 | 명령어에서 커버리지 대상 직접 지정 | 미해결 |
| 5 | V8 커버리지 방식으로 실행 | 해결 |

다음 명령어를 통해 V8 기반 커버리지 측정을 시도하였다.

```bash
npx jest --coverage --coverageProvider=v8 --no-cache
```

실행 결과 신규 코드와 레거시 코드가 모두 커버리지 결과표에 표시되었다.

### 11.3 최종 Jest 설정

파일: `week12/jest.config.js`

```javascript
module.exports = {
  rootDir: '..',
  testEnvironment: 'node',
  coverageProvider: 'v8',
  testMatch: ['<rootDir>/week12/tests/**/*.test.js'],
  collectCoverageFrom: [
    'week12/src/**/*.js',
    'week9/index.js'
  ],
  coverageDirectory: '<rootDir>/week12/coverage',
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80
    }
  }
};
```

기존 커버리지 저장 경로와 최소 커버리지 기준은 유지하였다.

Babel 방식에서 해당 파일이 제외되었던 정확한 내부 원인까지 규명하지는 못하였으나, V8 방식으로 변경한 이후 두 디렉터리의 커버리지가 모두 정상적으로 측정되는 것을 확인하였다.

### 11.4 CI 환경의 레거시 의존성 문제 예방

레거시 코드에서 사용하는 Lodash 의존성은 week9 디렉터리에 정의되어 있다.

기존 CI에서는 week12의 의존성만 설치하였으므로, 레거시 테스트가 정상적으로 실행되도록 다음 단계를 추가하였다.

```yaml
- name: Install legacy dependencies
  working-directory: week9
  run: npm ci

- name: Run legacy original tests
  working-directory: week9
  run: npm test
```

이를 통해 새로운 CI Runner에서도 레거시 코드와 신규 코드의 테스트가 모두 수행되도록 구성하였다.

---

## 12. 최종 통합 CI 검증

### 12.1 최종 워크플로우 실행 결과

신규 단위 테스트, 레거시 회귀 테스트 및 Playwright E2E 테스트가 포함된 최종 CI 실행을 검증하였다.

| 항목 | 결과 |
|---|---|
| Workflow 실행 번호 | #5 |
| 실행 커밋 | 9cb8b55 |
| 전체 실행 시간 | 45초 |
| Jest Job | Success |
| Jest Job 실행 시간 | 18초 |
| Playwright E2E Job | Success |
| Playwright Job 실행 시간 | 42초 |
| Coverage Artifact | 22.9 KB |

![최종 통합 CI 성공](images/week12/week12-final-ci-success.png)

### 12.2 최종 커버리지 결과

| 측정 대상 | Statements | Branches | Functions | Lines |
|---|---:|---:|---:|---:|
| week12/src/utils.js | 100% | 100% | 100% | 100% |
| week9/index.js | 100% | 100% | 100% | 100% |
| 전체 | 100% | 100% | 100% | 100% |

| 테스트 항목 | 결과 |
|---|---|
| Test Suites | 2/2 PASS |
| 신규 기능 테스트 | 21/21 PASS |
| 레거시 추가 테스트 | 14/14 PASS |
| 전체 Jest 테스트 | 35/35 PASS |
| Playwright E2E | PASS |

![최종 CI 커버리지 측정 결과](images/week12/week12-final-ci-coverage.png)

### 12.3 GitHub Flow 적용

12주차 과제는 다음 브랜치에서 진행하였다.

- 기능 구현 브랜치: feature/week12-tdd
- 보고서 작성 브랜치: docs/week12-report
- 기본 브랜치: main

TDD의 각 단계와 레거시 코드 테스트 보강 및 리팩토링을 개별 커밋으로 기록하였다.

기능 구현과 CI 검증을 완료한 후 Pull Request를 생성하여 main 브랜치에 병합하였다.

병합 이후 main을 동기화하고 별도의 보고서 작성 브랜치를 생성하였다.

---

## 13. 실습 결과 요약

| 평가 항목 | 요구사항 | 실제 결과 |
|---|---|---|
| 핵심 기능 | 5개 이상 | 5개 |
| 단위 테스트 | 구현 | 신규 21개 |
| 코드 커버리지 | 80% 이상 | 100% |
| TDD | Red-Green-Refactor | 기능별 적용 |
| CI 자동화 | 테스트 자동 실행 | 구축 완료 |
| E2E 테스트 | 시나리오 1개 | 1개 |
| 실패 스크린샷 | Artifact 저장 | 실험 검증 완료 |
| 레거시 테스트 | 테스트 보강 | 14개 추가 |
| 리팩토링 | 안정성 검증 | 전후 테스트 통과 |
| 최종 Jest 테스트 | 전체 검증 | 35/35 PASS |
| 최종 통합 CI | 정상 실행 | Success |

---

## 14. 실습 회고 및 개선 방향

이번 실습을 통해 기능을 먼저 구현하고 테스트를 작성하는 방식과 테스트를 먼저 작성한 후 기능을 구현하는 TDD 방식의 차이를 확인할 수 있었다.

특히 Red 단계에서 발생하는 테스트 실패를 단순한 오류가 아닌 기능 구현을 위한 기준으로 활용할 수 있다는 점을 이해하였다.

Green 단계 이후에도 리팩토링을 수행하고 기존 테스트를 반복하여 실행함으로써 코드 수정 과정에서 기존 기능이 유지되는지 확인할 수 있었다.

GitHub Actions에 테스트와 커버리지 검증을 연동하면서 개발자가 직접 테스트를 실행하지 않더라도 코드 변경 시 자동으로 검증할 수 있는 환경을 구성하였다.

또한 Playwright를 활용하면서 단위 테스트만으로는 확인하기 어려운 브라우저 입력, 서버 통신 및 화면 출력 과정을 하나의 시나리오로 검증할 수 있었다.

의도적인 E2E 테스트 실패 실험에서는 실패 당시의 브라우저 화면을 Artifact로 저장하고 다운로드하였다. 이를 통해 CI 환경에서 발생한 오류를 분석할 때 자동으로 수집된 증빙 자료가 도움이 될 수 있음을 확인하였다.

레거시 코드 리팩토링 과정에서는 기존 코드를 바로 수정하기보다 현재 동작에 대한 테스트를 먼저 보강하는 것이 중요하다는 점을 학습하였다.

커버리지 측정 과정에서 외부 디렉터리의 파일이 표시되지 않는 문제도 발생하였다. 설정값을 확인하고 여러 방법을 시도한 결과, V8 커버리지 방식으로 변경하여 해결할 수 있었다.

다만 커버리지 100%가 모든 입력과 오류 상황에 대한 완전한 검증을 의미하지는 않는다. 이번 실습에서 작성한 테스트와 측정 대상의 범위 내에서 달성한 결과이다.

향후에는 다음과 같은 부분을 개선할 수 있다.

- 다양한 입력값과 예외 상황에 대한 테스트 확대
- Playwright의 다양한 브라우저 환경 테스트
- 계산기 웹서버의 입력값 검증 보강
- 서버 코드에 대한 별도의 단위 및 통합 테스트
- 커버리지 결과의 지속적인 관리
- GitHub Actions 실행 환경 관련 지원 중단 경고 점검

이번 과제를 통해 테스트 자동화가 단순한 기능 검증을 넘어 개발 초기 결함 발견, 리팩토링 안정성 확보 및 CI 품질 관리에도 활용될 수 있음을 이해하였다.

---

## 15. 관련 링크

- [GitHub 저장소](https://github.com/lmlalalala/OSS_SW_Programming)
- [12주차 실습 소스 코드](week12/)
- [신규 기능 구현 코드](week12/src/utils.js)
- [Jest 신규 기능 테스트](week12/tests/utils.test.js)
- [레거시 코드 테스트](week12/tests/legacy.test.js)
- [Playwright E2E 테스트](week12/e2e/calculator.spec.js)
- [Jest 설정 파일](week12/jest.config.js)
- [Playwright 설정 파일](week12/playwright.config.js)
- [GitHub Actions 워크플로우](.github/workflows/week12-testing.yml)
- [12주차 Actions 실행 내역](https://github.com/lmlalalala/OSS_SW_Programming/actions/workflows/week12-testing.yml)
- [실습 증빙 이미지](images/week12/)