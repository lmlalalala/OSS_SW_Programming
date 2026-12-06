# OSS 기반 SW 프로그래밍

OSS 기반 SW 프로그래밍 수업에서 수행한 주차별 과제를 정리한 저장소입니다.

## 과제 목록

| 주차 | 과제 | 제출 문서 |
|---|---|---|
| 1주차 | 개발 환경 설정 및 프로젝트 제안 | [WEEK1_SETUP_AND_PROPOSAL.md](WEEK1_SETUP_AND_PROPOSAL.md) |
| 2주차 | DORA 메트릭 수집 자동화 | [WEEK2_DORA_METRICS.md](WEEK2_DORA_METRICS.md) |
| 3주차 | GitHub Projects 계획·추적 체계 구축 | [WEEK3_PROJECT_MANAGEMENT.md](WEEK3_PROJECT_MANAGEMENT.md) |
| 4주차 | GitHub Flow 및 코드 리뷰 | [WEEK4_GITHUB_FLOW_AND_CODE_REVIEW.md](WEEK4_GITHUB_FLOW_AND_CODE_REVIEW.md) |
| 5주차 | 비동기 협업 체계 구축 | [WEEK5_ASYNC_COLLABORATION.md](WEEK5_ASYNC_COLLABORATION.md) |
| 6주차 | OSS 기본 구조 및 Inner Source 계획 | [WEEK6_OPEN_SOURCE_AND_INNER_SOURCE.md](WEEK6_OPEN_SOURCE_AND_INNER_SOURCE.md) |
| 7주차 | GitHub Actions 기반 CI/CD 실습 | [WEEK7_CI_CD.md](WEEK7_CI_CD.md) |
| 8주차 | 워크플로우 실행 최적화 (재사용·캐싱·조건부 배포) | [WEEK8_WORKFLOW_OPTIMIZATION.md](WEEK8_WORKFLOW_OPTIMIZATION.md) |

## 기타 과제. BML 기반 Lean PRD Skill 구축

Build–Measure–Learn(BML) 기반으로 제품 아이디어를 검증하는 재사용 가능한 Lean PRD Skill을 구축하고, 취업 준비생의 자격증·시험 일정과 증명서 발급처 안내를 돕는 CareerDocs에 적용한 과제입니다. CareerDocs의 초기 MVP는 정보를 수동으로 제공하는 Concierge 방식입니다.

- **Part A — Skill 구축:** [Skill 구현](.claude/skills/lean-prd/SKILL.md), [Codex 실행용 Skill](.agents/skills/lean-prd/SKILL.md), [참조 자료와 템플릿](.claude/skills/lean-prd/).
- **Part B — PRD 작성 및 개선:** CareerDocs PRD 12개를 작성하고 사용자 검토에 따라 기획을 수정했습니다. [호출 및 검토 기록](docs/skill-session.md)과 [개선 전후 독립 재생성 비교](experiments/independent-skill-run/COMPARISON.md)를 확인할 수 있습니다.
- **Part C — BML 사이클:** Concierge 안내문을 제작하고 가상 참가자 10명의 데이터를 사용해 시뮬레이션했습니다. 계획 반영은 4명(40%)으로 사전 기준의 회색 지대에 해당해 가상 시나리오에서 변수를 줄여 재실험하는 Persevere를 기록했습니다. 이는 실제 고객 조사나 시장 검증 결과가 아닙니다. [실험 분석](experiments/cycle-1/analysis.md), [안내문](experiments/cycle-1/concierge-guide.md), [가상 데이터](experiments/cycle-1/synthetic-responses.csv), [생성 방법](experiments/cycle-1/generation-method.md).
- **Part D — 회고:** 산출물 검토, Skill 개선과 실험의 한계를 [회고 보고서](RETROSPECTIVE.md)에 정리했습니다.

### CareerDocs PRD 문서

1. [00. 개요](docs/prd/00-overview.md)
2. [01. 문제와 가설](docs/prd/01-problem-and-hypotheses.md)
3. [02. 대상 고객](docs/prd/02-target-customer.md)
4. [03. 솔루션과 MVP](docs/prd/03-solution-and-mvp.md)
5. [04. 요구사항](docs/prd/04-requirements.md)
6. [05. 지표](docs/prd/05-metrics.md)
7. [06. 실험 계획](docs/prd/06-experiment-plan.md)
8. [07. 팀](docs/prd/07-team.md)
9. [08. 기술 스택](docs/prd/08-tech-stack.md)
10. [09. 마일스톤](docs/prd/09-milestones.md)
11. [10. 위험과 Pivot](docs/prd/10-risks-and-pivot.md)
12. [11. BML 로그](docs/prd/11-bml-log.md)

### 검증 및 작업 기록

- [PRD 검증 스크립트](.claude/skills/lean-prd/scripts/validate_prd.py) · [단위 테스트](.claude/skills/lean-prd/scripts/test_validate_prd.py) · [저장된 검증 결과](docs/prd/VALIDATION.txt): FAIL 0, WARN 0.
- [Skill 호출 기록](docs/skill-session.md) · [개선 전후 비교](experiments/independent-skill-run/COMPARISON.md) · [Pull Request #31](https://github.com/lmlalalala/OSS_SW_Programming/pull/31).

## Repository

이 저장소에서 수업 과제를 주차별로 지속적으로 관리하고 있습니다.

## 시작하기

```bash
git clone https://github.com/lmlalalala/OSS_SW_Programming.git
cd OSS_SW_Programming
```

문서는 Markdown으로 읽을 수 있습니다. `dashboard/index.html`은 브라우저에서 열어 확인합니다.
`scripts/`에는 기존 DORA 지표 및 주간 보고서 스크립트가 있고, `.github/`에는 협업 템플릿과 자동화 설정이 있습니다.

## 참여 및 운영

- 오류·개선 제안은 [Issues](https://github.com/lmlalalala/OSS_SW_Programming/issues)에 목적과 재현 방법을 작성해 주세요.
- 기여 절차는 [CONTRIBUTING.md](CONTRIBUTING.md), 참여자 행동 기준은 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)를 확인해 주세요.
- 선택과제: [라이선스 비교](docs/week6/LICENSE_COMPARISON.md), [Inner Source 도입 로드맵](docs/week6/INNER_SOURCE_ROADMAP.md).

## 라이선스

저장소 소유자가 작성한 코드 및 문서는 [MIT License](LICENSE)를 적용합니다.
`강의자료/`의 PDF 등 제3자 자료는 이 MIT 적용 대상에서 제외하며, 원저작자의 권리와 별도 이용 조건을 따릅니다.
외부 코드·이미지·문서를 추가할 때는 출처 및 원래 라이선스를 유지해야 합니다.
