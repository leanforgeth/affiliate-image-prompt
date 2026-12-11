#!/usr/bin/env python3
"""Unit tests for affiliate-image-prompt validator, token estimator, and package scripts."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "affiliate-image-prompt" / "scripts"
FIXTURES_PATH = ROOT / "tests" / "fixtures" / "cases.json"

sys.path.insert(0, str(SCRIPTS_DIR))
import check_image_prompt as checker  # noqa: E402


class TestCheckImagePromptFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))

    def test_minimum_fixture_count(self) -> None:
        self.assertGreaterEqual(len(self.cases), 20)

    def test_all_fixture_cases(self) -> None:
        for case in self.cases:
            with self.subTest(case=case["id"]):
                res = checker.check_document(
                    case["text"],
                    preset=case.get("preset"),
                    aspect_ratio=case.get("aspect_ratio"),
                    target=case.get("target", "auto"),
                    form_factor=case.get("form_factor"),
                    raw=case.get("raw", False),
                    strict=case.get("strict", False),
                    expect_stop=case.get("expect_stop", "none"),
                )
                self.assertEqual(
                    res["exit_code"],
                    case["expected_exit"],
                    f"{case['id']}: got exit={res['exit_code']} findings={res['findings']}",
                )
                if "expected_kind" in case:
                    self.assertEqual(res["response_kind"], case["expected_kind"], case["id"])
                if "expected_codes" in case:
                    got_codes = {f["code"] for f in res["findings"]}
                    for code in case["expected_codes"]:
                        self.assertIn(code, got_codes, f"{case['id']}: missing {code} in {got_codes}")


class TestCatalogAndTokenEstimator(unittest.TestCase):
    def test_styles_meta_has_22_presets(self) -> None:
        self.assertEqual(len(checker.STYLES_META), 22)

    def test_bpe_estimator_disjoint(self) -> None:
        self.assertEqual(checker.estimate_bpe_tokens("{}"), 2)
        self.assertEqual(checker.estimate_bpe_tokens("สวัสดีครับ"), 7)

    def test_package_validation_and_gemini_zip_check(self) -> None:
        for script in ("scripts/validate_package.py", "scripts/export_gemini_skill.py"):
            cmd = [sys.executable, "-B", str(ROOT / script)]
            if script.endswith("export_gemini_skill.py"):
                cmd.append("--check")
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"{script} failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
