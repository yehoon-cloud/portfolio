import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from judge import parse_judgment, build_prompt
from metrics import cohens_kappa, majority, summarize

class KappaTests(unittest.TestCase):
    def test_perfect_agreement(self):
        self.assertEqual(cohens_kappa([1, 0, 1, 0], [1, 0, 1, 0]), 1.0)

    def test_known_value(self):
        self.assertAlmostEqual(cohens_kappa([1, 1, 0, 0], [1, 0, 0, 0]), 0.5)

    def test_rejects_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            cohens_kappa([1, 0], [1])

class MajorityTests(unittest.TestCase):
    def test_ignores_invalid(self):
        self.assertEqual(majority([None, 3, 3, None]), 3)

    def test_all_invalid(self):
        self.assertIsNone(majority([None, None]))

    def test_tie_goes_to_smaller(self):
        self.assertEqual(majority([2, 5]), 2)

class ParseTests(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(parse_judgment('{"reasoning": "ok", "first_wrong_line": 3}', 5), 3)

    def test_json_inside_text(self):
        raw = 'Here you go: {"reasoning": "x", "first_wrong_line": 0} thanks'
        self.assertEqual(parse_judgment(raw, 5), 0)

    def test_out_of_range_rejected(self):
        self.assertIsNone(parse_judgment('{"first_wrong_line": 9}', 5))

    def test_garbage_rejected(self):
        self.assertIsNone(parse_judgment("I think line two is wrong", 5))

    def test_prompt_numbers_lines(self):
        prompt = build_prompt("x = 1", ["a", "b"])
        self.assertIn("[1] a", prompt)
        self.assertIn("[2] b", prompt)

class SummaryTests(unittest.TestCase):
    def setUp(self):
        self.truth = {
            "A": {"has_error": True, "error_line": 2},
            "B": {"has_error": True, "error_line": 4},
            "C": {"has_error": False, "error_line": 0},
            "D": {"has_error": False, "error_line": 0},
        }

    def test_metrics(self):
        runs = {
            "A": [2, 2, 2],
            "B": [1, 4, None],
            "C": [0, 0, 0],
            "D": [3, 3, 0],
        }
        s = summarize(self.truth, runs)
        self.assertEqual(s["scored"], 4)
        self.assertAlmostEqual(s["localization_rate"], 0.5)
        self.assertAlmostEqual(s["detection_rate"], 1.0)
        self.assertAlmostEqual(s["false_positive_rate"], 0.5)
        self.assertAlmostEqual(s["accuracy_exact"], 0.5)
        self.assertAlmostEqual(s["consistency"], 2 / 4)

if __name__ == "__main__":
    unittest.main()
