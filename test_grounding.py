import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from grounding import check_grounding


EXAMPLES = Path(__file__).with_name("examples")


class GroundingTests(unittest.TestCase):
    def test_policy_cases(self):
        reference = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
        cases = {
            "supported.txt": ["supported", "supported"],
            "unsupported.txt": ["unsupported"],
            "mixed.txt": ["unclear", "supported"],
        }

        for filename, expected in cases.items():
            with self.subTest(answer=filename):
                answer = (EXAMPLES / filename).read_text(encoding="utf-8")
                results = check_grounding(reference, answer)
                self.assertEqual([result["verdict"] for result in results], expected)

    def test_cli_redirects_unicode_as_utf8(self):
        claim = "Contact the 東京 team for a return."
        script = EXAMPLES.parent / "grounding.py"
        with TemporaryDirectory() as folder:
            reference = Path(folder) / "reference.txt"
            answer = Path(folder) / "answer.txt"
            reference.write_text(claim, encoding="utf-8")
            answer.write_text(claim, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(script), str(reference), str(answer)],
                capture_output=True,
                env=dict(os.environ, PYTHONIOENCODING="ascii"),
            )

        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        self.assertEqual(
            result.stdout.decode("utf-8").splitlines(),
            [f"[supported] {claim}", f"  Reference: {claim}"],
        )
