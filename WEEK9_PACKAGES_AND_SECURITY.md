# 9주차 GitHub Packages 및 의존성 보안 자동화

## 1. 실습 목적

GitHub Packages를 활용한 npm 패키지 배포 및 버전 관리,
Docker 이미지 자동 배포, Dependabot과 npm audit을 활용한
의존성 보안 자동화 환경을 구축한다.

## 2. 개발 환경

| 항목 | 사용 환경 |
|---|---|
| OS | Windows |
| Node.js | v24.11.0 |
| npm | 10.8.1 |
| Docker | 28.1.1 |
| CI/CD | GitHub Actions |
| 패키지 저장소 | GitHub Packages |
| 컨테이너 저장소 | GitHub Container Registry |
| 보안 검사 | Dependabot, npm audit |

## 3. npm 패키지 구현 및 배포

### 3.1 패키지 구성

- 패키지명: @lmlalalala/oss-utils
- 외부 의존성: lodash
- 문자열 Camel Case 변환 기능
- 배열 중복 제거 기능
- Node.js assert 모듈 기반 기능 테스트

### 3.2 배포 자동화

GitHub Actions에서 Git 태그 Push를 감지하여
의존성 설치, 테스트, npm publish를 순차적으로 수행하도록 구성하였다.

- 인증 방식: GITHUB_TOKEN
- 패키지 권한: packages: write
- 실행 조건: week9-v* 태그 Push

관련 파일:
[week9-publish.yml](.github/workflows/week9-publish.yml)

### 3.3 최초 버전 배포

npm 패키지 1.0.0을 구성하고 테스트를 진행한 후
week9-v1.0.0 태그를 생성하여 GitHub Packages에 배포하였다.

![npm 1.0.0 배포](images/week9/npm-package-v1.0.0.png)

![npm 배포 로그](images/week9/npm-publish-log-v1.0.0.png)

### 3.4 버전 업데이트

npm version patch 명령어를 활용하여
패키지 버전을 1.0.0에서 1.0.1로 변경하였다.

repository.url 형식을 개선하고 files 속성을 지정하여
배포 대상에서 불필요한 테스트 파일을 제외하였다.

| 비교 항목 | 1.0.0 | 1.0.1 |
|---|---|---|
| 배포 파일 수 | 3개 | 2개 |
| 패키지 크기 | 651 B | 542 B |
| 기능 테스트 | 성공 | 성공 |

패키지 크기는 약 16.74% 감소하였다.

![npm 1.0.1 배포](images/week9/npm-package-v1.0.1.png)

![npm 1.0.1 배포 로그](images/week9/npm-publish-log-v1.0.1.png)

## 4. Docker 이미지 자동 빌드 및 배포

### 4.1 Docker 이미지 구성

Node.js 24 Alpine 기반 이미지를 사용하였다.

Dockerfile에서 의존성을 설치하고 컨테이너 실행 시
npm test를 수행하도록 구성하였다.

.dockerignore를 활용하여 node_modules 등의
불필요한 파일을 빌드 컨텍스트에서 제외하였다.

관련 파일:
- [Dockerfile](week9/Dockerfile)
- [.dockerignore](week9/.dockerignore)
- [Docker 배포 워크플로우](.github/workflows/week9-docker.yml)

### 4.2 자동 배포 정책

- PR 생성 시: 이미지 빌드 및 컨테이너 테스트
- main 병합 시: 이미지 빌드, 테스트 및 GHCR 배포
- 패키지 버전을 기반으로 이미지 태그 생성
- latest 태그 추가

배포 이미지:

ghcr.io/lmlalalala/oss-utils-docker:1.0.1

ghcr.io/lmlalalala/oss-utils-docker:latest

![Docker 자동 배포 성공](images/week9/docker-build-push.png)

![Docker 배포 로그](images/week9/docker-push-log.png)

![GHCR 패키지 등록](images/week9/docker-package.png)

### 4.3 로컬 실행 검증

다음 명령어를 통해 GHCR에 배포된 이미지를
로컬 환경에서 다운로드하고 실행하였다.

    docker pull ghcr.io/lmlalalala/oss-utils-docker:1.0.1
    docker run --rm ghcr.io/lmlalalala/oss-utils-docker:1.0.1

실행 결과 All tests passed!가 출력되는 것을 확인하였다.

![Docker 로컬 실행 결과](images/week9/docker-local-run.png)

## 5. Dependabot 정책 설정

### 5.1 스케줄 및 그룹 설정

| 항목 | 설정 |
|---|---|
| 패키지 생태계 | npm |
| 검사 경로 | /week9 |
| 검사 주기 | weekly |
| 검사 요일 | Monday |
| 검사 시간 | 09:00 |
| 시간대 | Asia/Seoul |
| Patch 그룹 | patch-updates |
| Minor 그룹 | minor-updates |

관련 파일:
[dependabot.yml](.github/dependabot.yml)

![Dependabot 설정](images/week9/dependabot-config.png)

### 5.2 조건부 자동 머지

Dependabot이 생성한 PR 중 다음 조건을 충족하는
업데이트에 대해 자동 병합을 허용하도록 구성하였다.

- 대상 브랜치가 main인 경우
- PR 작성자가 Dependabot인 경우
- npm 의존성 업데이트인 경우
- 대상 디렉터리가 /week9인 경우
- Patch 버전 업데이트인 경우
- 필수 CI 상태 검사를 통과한 경우

Minor 및 Major 업데이트는 수동 검토 대상으로 유지하였다.

1인 프로젝트의 특성을 고려하여 별도의 필수 리뷰어 승인 대신
main 브랜치 보호 규칙과 필수 상태 검사를 활용하였다.

관련 파일:
[자동 머지 워크플로우](.github/workflows/week9-auto-merge.yml)

![브랜치 보호 설정 1](images/week9/branch-protection%281%29.png)

![브랜치 보호 설정 2](images/week9/branch-protection%282%29.png)

### 5.3 Dependabot 실행 검증

Dependabot 업데이트 검사를 실행하여
week9의 npm 의존성이 정상적으로 인식되는 것을 확인하였다.

검사 결과 No PRs affected가 표시되었다.

실제 업데이트 PR이 생성되지 않았으므로
자동 머지 정책은 설정을 완료하였으나
실제 자동 병합 발생 여부까지 검증하지는 못하였다.

![Dependabot 검사 결과](images/week9/dependabot-update-check.png)

## 6. npm audit 보안 검사 자동화

GitHub Actions를 활용하여 의존성 설치, 기능 테스트,
보안 검사 및 결과 리포트 생성을 자동화하였다.

### 6.1 실행 조건

- main 브랜치 Push
- Pull Request
- 매주 월요일 오전 9시(KST)
- 수동 실행

### 6.2 보안 검사 정책

npm audit --audit-level=high --json 명령어를 활용하였다.

High 이상의 취약점이 발견되면 CI가 실패하도록 설정하고,
검사 결과는 audit-report.json 파일로 저장하였다.

### 6.3 검사 결과 및 리포트

로컬 npm audit 실행 결과:

    found 0 vulnerabilities

검사 결과를 week9-security-report Artifact로 자동 저장하고
보관 기간을 30일로 설정하였다.

관련 파일:
[보안 검사 워크플로우](.github/workflows/week9-security.yml)

![보안 검사 워크플로우](images/week9/security-workflow.png)

![보안 리포트 Artifact](images/week9/security-artifact.png)

![보안 검사 결과](images/week9/security-audit-result.png)

## 7. 트러블슈팅

### 7.1 Git 브랜치 이름 충돌

Windows 환경에서 Feature 브랜치와 feature/ 하위 브랜치의
참조 경로가 충돌하여 git fetch 과정에서 오류가 발생하였다.

기존 브랜치의 병합 여부와 파일 변경사항을 확인하고
불필요한 브랜치를 정리하여 해결하였다.

### 7.2 GHCR 이미지 배포 실패

Docker 이미지 빌드 및 테스트는 정상적으로 수행되었으나,
이미지 Push 과정에서 registry denied 오류가 발생하였다.

다음과 같은 해결 과정을 수행하였다.

1. Docker 이미지 이름 변경
2. Dockerfile에 저장소 연결 LABEL 추가
3. GitHub Packages 접근 권한 확인
4. GITHUB_TOKEN의 Packages 쓰기 권한 확인
5. Docker Buildx 기반 배포 방식으로 변경
6. 단일 플랫폼 지정 및 추가 이미지 메타데이터 비활성화

Buildx 방식으로 변경한 이후 이미지 배포에 성공하였다.

여러 설정을 함께 변경하였기 때문에 정확한 단일 장애 원인까지
확정하지는 못하였다.

### 7.3 Docker Desktop 엔진 오류

Docker Desktop에서 엔진 연결 오류와 명령어 응답 지연이 발생하였다.

Docker Desktop 종료 및 WSL 실행 환경 종료 후
Docker Desktop을 다시 실행하여 정상 작동을 확인하였다.

이후 GHCR 이미지의 로컬 Pull 및 Run에 성공하였다.

## 8. 협업 및 저장소 관리

이전 주차에서 구성한 GitHub Flow와 PR 템플릿을 활용하였다.

- 기능별 작업 브랜치 생성
- Conventional Commits 적용
- 변경 목적에 따른 커밋 분리
- Pull Request 기반 변경사항 자체 검토
- CI 검사 결과 확인 후 main 병합
- 원격 작업 브랜치 자동 삭제 설정
- 병합 완료 후 로컬 작업 브랜치 삭제

## 9. 실습 결과 및 회고

이번 실습을 통해 npm 패키지의 버전 관리와 배포 자동화,
Docker 이미지의 빌드 및 배포 과정, 의존성 보안 관리 방법을
학습하였다.

특히 Docker 이미지의 빌드 성공과 원격 저장소 배포 성공이
서로 다른 검증 과정이라는 점을 실제 오류 해결 과정에서
확인할 수 있었다.

Dependabot과 npm audit을 함께 활용하여
의존성 업데이트와 보안 검사를 자동화할 수 있었으며,
필수 CI 검사와 조건부 자동 머지 정책을 연계하였다.

## 10. 참고 자료

- [GitHub Packages 공식 문서](https://docs.github.com/en/packages)
- [GitHub Actions 공식 문서](https://docs.github.com/en/actions)
- [Dependabot 공식 문서](https://docs.github.com/en/code-security/dependabot)
- [Docker 공식 문서](https://docs.docker.com/)
- [npm audit 공식 문서](https://docs.npmjs.com/cli/commands/npm-audit)

## 11. AI 활용 내역

ChatGPT를 활용하여 설정 파일 작성, 명령어 및 개념 이해,
오류 로그 분석, 해결 방법 검토, 실습 결과 보고서 정리에
도움을 받았다.

명령어 실행, GitHub 설정 변경, PR 생성 및 병합,
실행 결과 확인과 증빙 자료 확보는 직접 수행하였다.
