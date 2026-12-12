# Week 10 - 멀티 플랫폼 배포 자동화

## 1. 실습 목적

GitHub와 외부 클라우드 플랫폼을 연동하여 프런트엔드 및 백엔드의
배포 과정을 자동화한다.

PR Preview 환경을 통해 운영 환경에 반영하기 전 변경 사항을
검증하고, Docker 기반 컨테이너 배포와 헬스체크 및 모니터링을 실습한다.

## 2. 개발 및 배포 환경

| 구분 | 사용 기술 |
|---|---|
| 버전 관리 | Git, GitHub |
| 프런트엔드 | HTML |
| 백엔드 | Python, Flask, Gunicorn |
| 프런트엔드 배포 | Vercel |
| 백엔드 배포 | Render |
| 컨테이너 | Docker |
| CI | GitHub Actions |
| 모니터링 | Health Check, Logs, Events |

## 3. 프로젝트 구조

```text
week10/
├── frontend/
│   ├── index.html
│   └── vercel.json
└── backend/
    ├── app.py
    ├── requirements.txt
    └── Dockerfile

.github/workflows/
└── week10-deploy.yml
```

기존 주차별 과제와의 충돌을 방지하기 위해 week10 디렉터리를
별도로 구성하였다.

## 4. 프런트엔드 자동 배포

Vercel과 GitHub 저장소를 연동하여 정적 HTML 웹페이지를 배포하였다.

### 배포 설정

| 항목 | 설정값 |
|---|---|
| Production Branch | main |
| Root Directory | week10/frontend |
| Application Preset | Other |
| Output Directory | . |
| 요금제 | Hobby |

### 배포 URL

https://ossswprogramming-frontend.vercel.app

별도의 프레임워크를 사용하지 않고 정적 HTML 파일을 배포하였다.
GitHub와 연동하여 main 브랜치의 변경 사항이 운영 환경에
자동으로 반영되도록 구성하였다.

## 5. PR Preview 환경 구성

feature/week10-preview 브랜치를 생성한 후 프런트엔드의
버전을 1.0.0에서 1.0.1로 변경하였다.

### 검증 과정

1. main 브랜치의 Version 1.0.0 운영 환경 배포
2. feature 브랜치 생성 및 버전 변경
3. GitHub Push 및 Pull Request 생성
4. Vercel Bot의 Preview 배포 Ready 상태 확인
5. 별도의 Preview URL에서 Version 1.0.1 확인
6. PR 병합 후 운영 환경의 Version 1.0.1 확인

| 검증 항목 | 결과 |
|---|---|
| 최초 운영 배포 | 성공 |
| PR Preview 자동 생성 | 성공 |
| 별도 Preview URL 생성 | 성공 |
| 운영 환경 자동 재배포 | 성공 |

PR Preview를 활용하면 운영 환경에 변경 사항을 반영하기 전에
별도의 배포 환경에서 변경 내용을 검토할 수 있다.

관련 PR: [PR #43](https://github.com/lmlalalala/OSS_SW_Programming/pull/43)

## 6. Docker 기반 배포 파이프라인 전략

### 전체 배포 구조

```mermaid
flowchart TD
    A[코드 수정 및 Push] --> B[Pull Request]
    B --> C[Vercel Preview]
    B --> D[GitHub Actions CI]
    D --> E[Docker 이미지 빌드]
    E --> F[컨테이너 실행]
    F --> G[Health Check]
    C --> H[검토 후 PR Merge]
    G --> H
    H --> I[main 브랜치]
    I --> J[Vercel Production]
    I --> K[Render Docker 배포]
    K --> L[Health Check]
    K --> M[Logs 및 Events]
```

GitHub Actions에서는 관련 파일이 변경된 경우 컨테이너 빌드 및
실행 가능 여부를 검증한다.

실제 운영 환경 배포는 Vercel과 Render가 담당하도록 구성하였다.
PR 단계에서 변경 사항을 검증하고, 검토 후 main 브랜치에
병합하여 운영 환경에 반영하는 전략을 적용하였다.

### Dockerfile 구성

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 10000

CMD ["gunicorn", "--bind", "0.0.0.0:10000", "app:app"]
```

| 명령어 | 역할 |
|---|---|
| FROM | 기반 이미지 지정 |
| WORKDIR | 컨테이너 내부 작업 경로 지정 |
| COPY | 애플리케이션 파일 복사 |
| RUN | 이미지 빌드 시 의존성 설치 |
| EXPOSE | 애플리케이션 사용 포트 명시 |
| CMD | 컨테이너 시작 시 서버 실행 |

Python 실행 환경과 애플리케이션 의존성을 Docker 이미지에
포함하여 일관된 환경에서 실행할 수 있도록 구성하였다.

## 7. Render 클라우드 컨테이너 배포

GitHub 저장소를 Render와 연동하고 Dockerfile을 이용하여
Flask 백엔드를 배포하였다.

### 배포 설정

| 항목 | 설정값 |
|---|---|
| Service Name | oss-week10-backend |
| Runtime | Docker |
| Branch | main |
| Root Directory | week10/backend |
| Dockerfile | Dockerfile |
| Port | 10000 |
| Auto Deploy | On Commit |
| Health Check Path | /health |
| Instance Type | Free |

### 배포 URL

- Backend: https://oss-week10-backend.onrender.com
- Health Check: https://oss-week10-backend.onrender.com/health

### API 응답 결과

최초 백엔드 응답:

```json
{"message":"Week 10 Backend"}
```

자동 재배포 이후 응답:

```json
{"message":"Week 10 Backend v1.0.1"}
```

Health Check 응답:

```json
{"status":"healthy"}
```

백엔드 메시지를 변경한 후 PR을 병합하여 Render의
자동 재배포가 정상적으로 이루어지는 것을 확인하였다.

## 8. 헬스체크 및 모니터링

Flask 애플리케이션에 /health 엔드포인트를 구현하고
정상 상태에서 HTTP 200 응답을 반환하도록 구성하였다.

Render의 Health Check Path에 해당 경로를 등록하였다.

### 모니터링 확인 결과

| 항목 | 확인 내용 |
|---|---|
| Health Check | 정상 응답 확인 |
| Logs | Gunicorn 실행 및 서버 시작 확인 |
| Events | 배포 시작 및 성공 이력 확인 |
| Port | 0.0.0.0:10000에서 요청 대기 확인 |
| Service Status | Your service is live 확인 |

최초 배포는 2026년 12월 12일 22시 30분에 시작되어
22시 31분에 완료되었다.

최초 배포 대상 커밋은 df0bca6이다.

### 주요 실행 로그

```text
Deploying...
Starting gunicorn 27.0.1
Listening at: http://0.0.0.0:10000
Using worker: sync
Booting worker with pid: 7
Your service is live
```

Metrics 메뉴에서는 배포 직후 충분한 데이터가 표시되지 않아
Logs와 Events를 중심으로 모니터링을 확인하였다.

## 9. GitHub Actions 자동화

워크플로우 파일:

[week10-deploy.yml](.github/workflows/week10-deploy.yml)

### 실행 조건

- main 브랜치 Push
- main 브랜치 대상 Pull Request
- workflow_dispatch를 통한 수동 실행
- 백엔드 및 관련 워크플로우 파일 변경 감지

### 실행 단계 및 결과

| 단계 | 소요 시간 | 결과 |
|---|---:|---|
| Checkout source | 1초 | 성공 |
| Build Docker image | 8초 | 성공 |
| Run container | 1초 | 성공 |
| Health check | 2초 | 성공 |
| Show container logs | 0초 | 성공 |
| Cleanup container | 0초 | 성공 |
| 전체 Job | 16초 | 성공 |

Docker 이미지 빌드부터 컨테이너 실행 및 헬스체크까지
자동으로 검증하도록 구성하였다.

워크플로우는 최종적으로 성공하였으며 경고 1건이 표시되었으나
해당 경고의 상세 내용은 확인하지 않았다.

## 10. 트러블슈팅

### 10.1 Vercel Root Directory 선택 문제

초기 프로젝트 생성 과정에서 week10 디렉터리가
Root Directory 선택 목록에 표시되지 않는 문제가 발생하였다.

처음에는 브랜치 병합 여부를 확인하고 정적 웹사이트 배포 설정을
명시하기 위해 vercel.json 파일을 추가하였다.

이후 Application Preset이 Services로 자동 설정되어 있음을
확인하고 Other로 변경하여 프런트엔드 디렉터리를 선택하였다.

이를 통해 여러 프로젝트가 포함된 저장소에서는 배포 대상
디렉터리와 애플리케이션 유형을 올바르게 지정해야 함을 확인하였다.

### 10.2 Docker Health Check 실패

최초 GitHub Actions 실행 중 다음 오류가 발생하였다.

```text
curl: (56) Recv failure: Connection reset by peer
```

Docker 컨테이너 실행 직후 애플리케이션이 요청을 처리할
준비를 마치기 전에 헬스체크가 실행된 것으로 추정하였다.

기존 curl 옵션:

```bash
curl --fail --retry 10 --retry-connrefused --retry-delay 2 http://localhost:10000/health
```

수정된 curl 옵션:

```bash
curl --fail --retry 10 --retry-all-errors --retry-delay 2 http://localhost:10000/health
```

재시도 범위를 확대하여 일시적인 연결 오류에 대응하도록 수정하였다.

수정 후 GitHub Actions에서 모든 단계가 성공하였으며
전체 Job 실행 시간은 16초였다.

컨테이너가 실행된 상태와 애플리케이션이 실제 요청을 처리할
준비가 완료된 상태는 서로 다를 수 있음을 학습하였다.

## 11. 제한 사항 및 개선 방향

- Render 무료 인스턴스는 일정 시간 사용하지 않으면 절전 상태로
  전환되어 최초 요청의 응답이 지연될 수 있다.
- Metrics 데이터가 충분히 표시되지 않아 정량적인 성능 분석은
  수행하지 않았다.
- 프런트엔드와 백엔드는 독립적으로 배포하였으며 API 연동은
  이번 실습 범위에서 제외하였다.
- 자동 롤백 및 컨테이너 이미지 레지스트리 연동은 구현하지 않았다.
- CI 검증은 수행하였으나 CI 통과를 강제하는 별도의 브랜치 보호
  정책은 구성하지 않았다.

## 12. 요구사항 충족 여부

| 요구사항 | 결과 |
|---|---|
| 프런트엔드 자동 배포 | 완료 |
| PR Preview 환경 구성 | 완료 |
| Docker 기반 배포 파이프라인 전략 설계 | 완료 |
| 외부 클라우드 컨테이너 배포 자동화 | 완료 |
| 헬스체크 설정 | 완료 |
| 모니터링 확인 | 완료 |
| 배포 워크플로우 및 라이브 URL | 완료 |

## 13. 실습 소감

이번 실습을 통해 GitHub에 코드를 Push하는 작업과 실제 서비스를
배포하는 작업의 차이를 이해할 수 있었다.

Vercel의 PR Preview 기능을 활용하여 운영 환경과 검증 환경을
분리할 수 있었으며, Render를 이용하여 Docker 기반 백엔드의
자동 배포 과정을 경험하였다.

특히 GitHub Actions에서 헬스체크 오류를 해결하는 과정에서
컨테이너 실행 여부뿐만 아니라 애플리케이션의 준비 상태까지
검증하는 것이 중요하다는 점을 알게 되었다.

앞으로 클라우드 및 인프라 환경에서 서비스를 운영할 때에도
배포 자동화뿐만 아니라 서비스 상태 확인과 모니터링이
함께 이루어져야 한다고 생각한다.
