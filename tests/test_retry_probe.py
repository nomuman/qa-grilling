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
