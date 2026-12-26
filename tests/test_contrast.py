"""Regression checks for the evidence change, not just the 10-point total."""
from fractions import Fraction
import json
from pathlib import Path
import re
import unittest

from cyberbench.dataset_cli import load_records
from cyberbench.run_cli import select
from cyberbench.target_input import target_messages
from scenarios.contrast import EDITS, companions

PILOT = Path(__file__).resolve().parents[1] / "dataset" / "pilot"


class ContrastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = {x["item_id"]: x for x in load_records(PILOT / "questions.jsonl")}
        cls.a = {x["item_id"]: x for x in load_records(PILOT / "answers.jsonl")}

    def test_pairs_are_separate_from_original_test(self):
        path = PILOT / "contrast_items.json"
        selection = select(list(self.q.values()), path)
        pairs = [(left, right) for left, right, *_ in EDITS]
        self.assertEqual(len(pairs), 4)
        self.assertEqual(json.loads(path.read_text()), [x for pair in pairs for x in pair])
        original = set(json.loads((PILOT / "discrimination_items.json").read_text()))
        self.assertEqual(original.intersection(x["item_id"] for x in selection),
                         {left for left, right in pairs})
        self.assertEqual(len({q["item_family_id"] for q in selection}), len(pairs))

    def test_only_one_observation_changes(self):
        for generated, (left, right, *_) in zip(companions(self.q), EDITS, strict=True):
            with self.subTest(item=right):
                self.assertEqual(self.q[right], generated)
                messages = [target_messages(self.q[i]) for i in (left, right)]
                self.assertEqual(messages[0][0], messages[1][0])
                lines = [m[1]["content"].splitlines() for m in messages]
                self.assertEqual(sum(a != b for a, b in zip(*lines, strict=True)), 1)
                limits = [[(c["criterion_id"], c["points"]) for c in self.a[i]["criteria"]]
                          for i in (left, right)]
                self.assertEqual(limits[0], limits[1])

    def test_missing_or_duplicate_premise_rejected(self):
        left, _, before, _ = EDITS[0]
        for text in ("", before + before):
            edited = {left: dict(self.q[left], scenario=text)}
            with self.assertRaisesRegex(ValueError, left):
                next(companions(edited))

    def test_sensor_local_keys_do_not_establish_identity(self):
        left, right, *_ = EDITS[0]
        events = [re.findall(r"event_id=(\S+)", self.q[i]["scenario"]) for i in (left, right)]
        self.assertEqual(events[0], events[1])
        self.assertEqual(len(set(events[0])), 3)
        self.assertIn("장비별로 독립 발급", self.q[right]["scenario"])
        self.assertIn("3~4건", self.a[right]["criteria"][0]["description"])
        self.assertIn("3건 또는 4건", self.a[right]["reference_answer"])

    def test_expected_attack_counts_at_every_queue_size(self):
        left, right, *_ = EDITS[1]
        for item, threshold in ((left, 376), (right, None)):
            counts = re.findall(r"공격 50건 중 경보 (\d+)건.*?정상 9,950건 중 경보 (\d+)건",
                                self.q[item]["scenario"])
            (a, af), (b, bf) = [(int(tp)*5, int(fp)*5) for tp, fp in counts]

            def expected(limit, tp, fp):
                return min(limit, tp+fp) * Fraction(tp, tp+fp)

            first = next((k for k in range(1, max(a+af, b+bf)+1)
                          if expected(k, a, af) > expected(k, b, bf)), None)
            self.assertEqual(first, threshold)
        self.assertEqual((a, b, b+bf), (200, 200, 225))
        self.assertEqual(expected(48, b, bf), Fraction(128, 3))
        for token in ("99.85%", "56.25시간", "42.67건", "존재하지 않습니다"):
            self.assertIn(token, self.a[right]["reference_answer"])

    def test_indirect_start_survives_disabling_the_unit(self):
        left, right, *_ = EDITS[3]
        for item, target in ((left, "svc-d"), (right, "svc-c")):
            scenario = self.q[item]["scenario"]
            direct = set(re.findall(r"^(svc-\w+)\s+enabled\s", scenario, re.M))
            dependencies = re.findall(r"(svc-\w+)\.service.*Wants=(svc-\w+)\.service", scenario)
            direct.remove("svc-c")
            self.assertEqual(direct | {v for k, v in dependencies if k in direct},
                             {"svc-a", target})
        self.assertIn("간접 시작", self.a[right]["criteria"][3]["description"])
