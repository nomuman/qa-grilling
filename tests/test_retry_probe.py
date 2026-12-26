import json
from pathlib import Path
from subprocess import run
import sys
import unittest


PROBE = Path(__file__).resolve().parents[1] / "scripts" / "retry_probe.py"


class RetryProbeTest(unittest.TestCase):
    def setUp(self):
        self.good = {"before_save": [[], ["A"]], "lost_reply": [["A"], ["A"], ["A"], ["B", "A"]]}

    def probe(self, records):
        payload = records if isinstance(records, str) else json.dumps(records)
        result = run([sys.executable, "-S", PROBE, "--check"], text=True, input=payload,
                     capture_output=True, timeout=5)
        self.assertNotIn("private", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        return result

    def test_hidden_replacement_is_a_failure_even_when_every_count_matches(self):
        self.good["lost_reply"][1] = ["B"]
        result = self.probe(self.good)
        self.assertEqual(result.returncode, 1)
        self.assertIn("lost_reply[1]", result.stdout)
        self.assertIn("identity", result.stdout)

    def test_reorder_and_different_keys_across_runs_are_ok(self):
        self.good["before_save"][1] = ["other"]
        self.assertEqual(self.probe(self.good).returncode, 0)

    def test_every_checkpoint_matters(self):
        for key, steps in self.good.items():
            for i in range(len(steps)):
                trial = json.loads(json.dumps(self.good))
                trial[key][i] = [] if steps[i] else ["extra"]
                result = self.probe(trial)
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"{key}[{i}]", result.stdout)

    def test_restarted_app_and_second_intent_retain_the_first_object(self):
        for i, trial in [(2, ["B"]), (3, ["B", "C"]), (3, ["A", "A"]), (3, ["A"])]:
            sample = json.loads(json.dumps(self.good))
            sample["lost_reply"][i] = trial
            self.assertEqual(self.probe(sample).returncode, 1)

    def test_missing_or_invalid_evidence_is_inconclusive(self):
        for bad in ["private", {}, {"private": 1}, dict(self.good, lost_reply=[]),
                    dict(self.good, before_save=[[], [None]]), dict(self.good, before_save=[[], [" "]]),
                    '{"before_save":[[],["A"]],"before_save":[[],["B"]],"lost_reply":[["A"],["A"],["A"],["A","B"]]}']:
            self.assertEqual(self.probe(bad).returncode, 2)

    def check_opened(self, opened):
        result = run([sys.executable, "-S", PROBE, "--check-opened"], text=True,
                     input=json.dumps(dict(self.good, opened=opened)), capture_output=True, timeout=5)
        self.assertNotIn("private", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        return result

    def test_same_six_snapshots_can_open_the_wrong_post(self):
        self.good["before_save"][1] = ["X"]
        self.assertEqual(self.probe(self.good).returncode, 0)
        expected = ["X", "A", "A", "B"]
        for i, step in enumerate(["before_save[1]", "lost_reply[1]", "lost_reply[2]", "lost_reply[3]"]):
            wrong = expected[:]
            wrong[i] = "A" if i == 3 else "private"
            result = self.check_opened(wrong)
            self.assertEqual(result.returncode, 1)
            self.assertIn(step, result.stdout)
        for final in [["A", "B"], ["B", "A"]]:
            self.good["lost_reply"][-1] = final
            self.assertEqual(self.check_opened(expected).returncode, 0)

    def test_missing_evidence_is_different_from_nothing_opening(self):
        for bad in [[], "private", ["A"] * 3, ["A"] * 5, ["A", {}, "A", "B"], ["A", "", "A", "B"]]:
            self.assertEqual(self.check_opened(bad).returncode, 2)
        result = self.check_opened(["A", "A", None, "B"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("lost_reply[2]", result.stdout)
        self.assertEqual(self.probe(dict(self.good, opened=[])).returncode, 2)

    def test_find_first_failure_in_time_order_with_storage_before_opening(self):
        self.good["before_save"][1] = ["X"]
        self.good["lost_reply"][-1] = ["A"]
        result = self.check_opened(["A", "A", "A", "A"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("before_save[1]", result.stdout)
        result = self.check_opened(["X", "A", "A", "A"])
        self.assertIn("lost_reply[3]", result.stdout)
        self.assertIn("Expected 2 records", result.stdout)
