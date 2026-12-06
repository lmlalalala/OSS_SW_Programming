"""CLI regression tests for Part A-3 (RED; no new rules implemented here).

Run: python -B -m unittest discover -s starter-kit/.claude/skills/lean-prd/scripts -p test_validate_prd.py -v
All documents are synthetic test fixtures, never actual experiment evidence.
"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parent.parent
VALIDATOR = SKILL / "scripts" / "validate_prd.py"
TEMPLATES = SKILL / "assets" / "prd-templates"


class ValidatePrdNewRulesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="lean-prd-red-")
        self.addCleanup(temporary.cleanup)
        self.prd = Path(temporary.name)
        self.assertTrue(VALIDATOR.is_file(), "Validator path must exist")
        templates = sorted(TEMPLATES.glob("*.md"))
        self.assertEqual(len(templates), 12, "Expected the actual 12 PRD templates")
        for source in templates:
            text = source.read_text(encoding="utf-8")
            # Fill template scaffolding only inside the disposable directory.
            for prefix in ("H", "M", "E", "P", "T"):
                text = re.sub(prefix + r"\{\{.*?\}\}", prefix + "1", text)
            text = re.sub(r"\{\{.*?\}\}", "테스트", text)
            self.write(source.name, text)

        self.hypothesis_rows = [
            f"| H{i} | {'성장' if i == 3 else '가치'} | 테스트 가설 | M{i} | 3 | 4 | 12 | {i} |"
            for i in range(1, 4)
        ]
        self.replace_section("01-problem-and-hypotheses.md", "## 3. 가설 목록", "\n".join([
            "| ID | 유형 | 가설 문장 | 검증 지표 | 불확실성 (1~5) | 치명도 (1~5) | 점수 | 우선순위 |",
            "|---|---|---|---|---|---|---|---|", *self.hypothesis_rows,
        ]))
        self.metric_rows = [
            f"| M{i} | {stage} | 테스트 지표 | 행동 수 / 사용자 수 | 0% | 40% | 임의-보정예정 | H{i} |"
            for i, stage in enumerate(("Acquisition", "Activation", "Retention"), 1)
        ]
        self.replace_section("05-metrics.md", "## 2. AARRR 지표", "\n".join([
            "| ID | 단계 | 지표 | 정의 (계산식) | 기준값 | 목표 (MVP) | 목표 근거 | 검증 가설 |",
            "|---|---|---|---|---|---|---|---|", *self.metric_rows,
        ]))
        self.append("06-experiment-plan.md", "대상 가설: H1, H2, H3. 측정 지표: M1, M2, M3.")
        self.replace_section("08-tech-stack.md", "## 2. 계층별 스택", "\n".join([
            "| 계층 | 선택 | 선택 근거(MVP 관점) | 검토한 대안 | 월 비용(예상) | 리스크 / 전환 조건 |",
            "|---|---|---|---|---|---|",
            *[f"| {layer} | 테스트 도구 | 기존 경험 | 수동 대안 | 미확인 | 실험 후 재검토 |"
              for layer in ("프론트엔드", "백엔드", "데이터", "인증", "호스팅", "분석", "CI/CD")],
        ]))
        self.replace_section("08-tech-stack.md", "## 4. 지금 하지 않을 것", "\n".join([
            "| 하지 않을 것 | 다시 검토할 조건 |", "|---|---|",
            "| 확장 | 검증 후 |", "| 추가 채널 | 수요 확인 후 |", "| 자동화 | 운영 시간 초과 시 |",
        ]))
        self.append("08-tech-stack.md", "### ADR-1: 테스트 구성\n- 결정: 임시 테스트 전용")
        blocks = []
        for i in range(4):
            blocks.append(
                f"### MS{i} — 테스트 검증\n- 검증 가설: H1, H2, H3\n"
                "- 종료 조건: M1 ≥ 40%\n- No-Go: M1 < 20% → P1\n- 담당: 테스트 담당"
            )
        self.replace_section("09-milestones.md", "## 2. 마일스톤 상세", "\n\n".join(blocks))
        self.replace_section("10-risks-and-pivot.md", "## 2. Pivot 트리거", "\n".join([
            "| 트리거 | 조건 | 연결 옵션 |", "|---|---|---|",
            "| T1 | M1 < 20%가 2사이클 연속 | P1 |",
        ]))

        # Establish a valid CLI baseline before every mutation. Existing failures,
        # syntax errors and missing files must never masquerade as intended RED.
        self.assert_cli_passes(self.run_validator())

    def write(self, name, text):
        (self.prd / name).write_text(text, encoding="utf-8")

    def append(self, name, text):
        path = self.prd / name
        self.write(name, path.read_text(encoding="utf-8") + "\n" + text + "\n")

    def replace_section(self, name, heading, body):
        text = (self.prd / name).read_text(encoding="utf-8")
        pattern = re.compile(r"^" + re.escape(heading) + r"\s*\n.*?(?=^## |\Z)", re.M | re.S)
        text, count = pattern.subn(lambda _: heading + "\n\n" + body + "\n\n", text)
        self.assertEqual(count, 1, f"Missing or duplicated fixture heading: {name}: {heading}")
        self.write(name, text)

    def run_validator(self):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(VALIDATOR), str(self.prd)],
            capture_output=True, text=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.stderr, "", result.stderr)
        self.assertIn("결과: FAIL", result.stdout, result.stdout)
        self.assertNotIn("[internal]", result.stdout, result.stdout)
        self.assertIn(result.returncode, (0, 1), result.stdout)
        return result

    def assert_cli_passes(self, result):
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertRegex(result.stdout, r"결과: FAIL 0\b")
        self.assertIn("=> 통과", result.stdout)

    def assert_cli_rejects_id(self, result, identifier):
        self.assertEqual(result.returncode, 1, result.stdout)
        fail_lines = [line for line in result.stdout.splitlines() if line.startswith("FAIL ")]
        self.assertTrue(any(re.search(r"\b" + identifier + r"\b", line) for line in fail_lines),
                        f"Expected FAIL diagnostic naming {identifier}:\n{result.stdout}")

    def test_01_unique_hypothesis_ids_pass(self):
        self.assert_cli_passes(self.run_validator())

    def test_02_duplicate_hypothesis_definition_fails(self):
        path = self.prd / "01-problem-and-hypotheses.md"
        text = path.read_text(encoding="utf-8")
        row = self.hypothesis_rows[0]
        self.write(path.name, text.replace(row, row + "\n" + row, 1))
        self.assert_cli_rejects_id(self.run_validator(), "H1")

    def test_03_duplicate_metric_definition_fails(self):
        path = self.prd / "05-metrics.md"
        text = path.read_text(encoding="utf-8")
        row = self.metric_rows[0]
        self.write(path.name, text.replace(row, row + "\n" + row, 1))
        self.assert_cli_rejects_id(self.run_validator(), "M1")

    def test_04_repeated_body_references_are_not_definitions(self):
        self.append("01-problem-and-hypotheses.md", "H1, H1 / M1, M1: 반복 참조")
        self.append("05-metrics.md", "H1, H1 및 M1, M1: 반복 참조")
        self.assert_cli_passes(self.run_validator())

    def test_05_defined_metric_references_pass(self):
        self.append("03-solution-and-mvp.md", "M1, M2, M3 목표를 참조한다.")
        self.assert_cli_passes(self.run_validator())

    def test_06_undefined_metric_reference_fails(self):
        self.append("03-solution-and-mvp.md", "추가 성공 기준: M99 ≥ 40%")
        self.assert_cli_rejects_id(self.run_validator(), "M99")

    def test_07_milestone_id_is_not_metric_id(self):
        self.append("03-solution-and-mvp.md", "MS1, MS2, MS3, MS99는 지표 참조가 아니다.")
        self.assert_cli_passes(self.run_validator())

    def test_08_html_comment_metric_references_are_ignored(self):
        self.append("03-solution-and-mvp.md", "<!-- M99: 설명용 과거 예시 -->")
        self.append("05-metrics.md", "<!--\nM98: 주석 속 예시\n-->")
        self.assert_cli_passes(self.run_validator())

    def test_09_historical_log_metric_references_are_ignored(self):
        self.append("11-bml-log.md", "## Cycle 1 — 테스트 이력\n- Measure: M99 / 과거 지표")
        self.assert_cli_passes(self.run_validator())

    def add_metric_section_notes(self, notes):
        """Insert notes after the real definition table, within the same section."""
        name = "05-metrics.md"
        text = (self.prd / name).read_text(encoding="utf-8")
        next_heading = "## 3. Actionable vs Vanity"
        self.assertEqual(text.count(next_heading), 1)
        self.write(name, text.replace(next_heading, notes + "\n\n" + next_heading, 1))

    def test_10_auxiliary_table_reference_is_not_duplicate_definition(self):
        self.add_metric_section_notes(
            "### 지표 참조 메모\n\n"
            "| 참조 지표 | 설명 |\n|---|---|\n| M1 | 기존 지표 재참조 |"
        )
        self.assert_cli_passes(self.run_validator())

    def test_11_auxiliary_table_does_not_define_unknown_metric(self):
        self.add_metric_section_notes(
            "### 지표 참조 메모\n\n"
            "| 참조 지표 | 설명 |\n|---|---|\n| M99 | 정의되지 않은 지표 참조 |"
        )
        # A separate consumer ensures M99 cannot be accepted as a definition
        # merely because it appears in the auxiliary table's first column.
        self.append("03-solution-and-mvp.md", "추가 성공 기준: M99 ≥ 40%")
        result = self.run_validator()
        self.assert_cli_rejects_id(result, "M99")
        self.assertTrue(any(
            line.startswith("FAIL ") and "03-solution-and-mvp.md" in line
            and re.search(r"\bM99\b", line)
            for line in result.stdout.splitlines()
        ), result.stdout)

    def test_12_unknown_metric_with_object_particle_fails(self):
        self.append("03-solution-and-mvp.md", "M99를 성공 판단에 사용한다.")
        self.assert_cli_rejects_id(self.run_validator(), "M99")

    def test_13_unknown_metric_with_possessive_particle_fails(self):
        self.append("03-solution-and-mvp.md", "M99의 목표치를 인용한다.")
        self.assert_cli_rejects_id(self.run_validator(), "M99")

    def test_14_other_namespaces_and_english_identifiers_pass(self):
        self.append(
            "03-solution-and-mvp.md",
            "식별자 예시: MS99, AM99, M99suffix, prefixM99suffix, "
            "metric_M99, M99_value, _M99. 모두 독립된 지표 ID가 아니다.",
        )
        self.assert_cli_passes(self.run_validator())

    def test_15_html_comment_example_table_is_not_definition(self):
        self.add_metric_section_notes(
            "<!--\n### 예시 표\n\n"
            "| ID | 단계 | 지표 | 정의 (계산식) | 기준값 | 목표 (MVP) | 목표 근거 | 검증 가설 |\n"
            "|---|---|---|---|---|---|---|---|\n"
            + self.metric_rows[0] + "\n-->"
        )
        self.assert_cli_passes(self.run_validator())

    def test_16_fenced_code_example_table_is_not_definition(self):
        self.add_metric_section_notes(
            "### 예시 표\n\n```markdown\n"
            "| ID | 단계 | 지표 | 정의 (계산식) | 기준값 | 목표 (MVP) | 목표 근거 | 검증 가설 |\n"
            "|---|---|---|---|---|---|---|---|\n"
            + self.metric_rows[0] + "\n```"
        )
        self.assert_cli_passes(self.run_validator())


if __name__ == "__main__":
    unittest.main(verbosity=2)
