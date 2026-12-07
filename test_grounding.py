import unittest
from pathlib import Path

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
