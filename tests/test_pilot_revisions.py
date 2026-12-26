"""Independent checks of the observations and boundary cases used for scoring."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import unittest

from cyberbench.dataset_cli import load_records
from scenarios.practical_10 import metrics

PILOT = Path(__file__).resolve().parents[1] / "dataset" / "pilot"


class PilotRevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.questions = {x["item_id"]: x for x in load_records(PILOT / "questions.jsonl")}
        cls.answers = {x["item_id"]: x for x in load_records(PILOT / "answers.jsonl")}

    def test_same_second_log_rows_are_not_unique_attempts(self):
        item = "REL-R09-002"
        rows = self.questions[item]["scenario"].splitlines()
        failures = [line for line in rows if line.startswith("12/24 ") and line.split()[2] == "fail"]
        self.assertEqual((len(failures), len(set(failures))), (5, 4))
        counts = Counter(line.split("user=")[1].lower() for line in failures)
        self.assertEqual(counts, {"ahn": 3, "bae": 1, "root": 1})
        for user, count in counts.items():
            self.assertIn(f"| {user} | {count} |", self.answers[item]["reference_answer"])

    def test_duplicate_observation_across_sensors(self):
        item = "COM-C14-003"
        found = re.findall(r"event_id=([\w-]+)", self.questions[item]["scenario"])
        self.assertEqual(Counter(found), {"web-2": 2, "net-7": 1, "pc-4": 1})
        self.assertIn("활동 3건", self.answers[item]["reference_answer"])

    def test_first_strict_win_after_b_exhausts_its_alerts(self):
        scenario, facts = metrics()
        item = "COM-C15-002"
        self.assertEqual(scenario, self.questions[item]["scenario"])
        self.assertEqual((facts["tie"], facts["first_win"], facts["hours"]), (150, 376, 94))
        for token in ["375건", "376건", "94시간"]:
            self.assertIn(token, self.answers[item]["reference_answer"])
            self.assertIn(token, self.answers[item]["criteria"][3]["description"])

    def test_policy_change_must_block_write_only_too(self):
        self.check_policy("EDR-E13-001", allow_after_deletion=False)
        self.assertIn("변경안 가만 승인", self.answers["EDR-E13-001"]["reference_answer"])

    def test_group_write_can_survive_deleting_the_individual_grant(self):
        self.check_policy("EDR-E13-006", allow_after_deletion=True)
        self.assertIn("모두 승인할 수 없습니다", self.answers["EDR-E13-006"]["reference_answer"])

    def check_policy(self, item, allow_after_deletion):
        scenario = self.questions[item]["scenario"]
        entries = re.findall(r"^ (\d)\. (허용|거부)\(.+?\)\s+CORP\\(\w+)\s+(.+)$",
                             scenario, re.M)
        self.assertEqual(len(entries), 3)

        def granted(user, requested, change):
            remaining = set(requested)
            groups = {"kim": {"kim", "Contractors", "Finance"}, "lee": {"lee", "Finance"}}
            for number, mode, target, rights in entries:
                if target not in groups[user] or (change == "가" and number == "1"):
                    continue
                rights = {"읽기"} if change == "나" and number == "3" else set(rights.split(", "))
                if mode == "거부" and remaining & rights:
                    return False
                remaining -= rights
                if not remaining:
                    return True
            return False

        for change in ("가", "나"):
            self.assertTrue(granted("lee", ["읽기"], change))
            self.assertFalse(granted("kim", ["읽기"], change))
            self.assertFalse(granted("kim", ["읽기", "쓰기"], change))
            self.assertEqual(granted("kim", ["쓰기"], change), change == "나" or allow_after_deletion)

    def test_timeline_reverses_only_before_normalization(self):
        item = "XDM-X06-001"
        scenario = self.questions[item]["scenario"]
        zone = timezone(timedelta(hours=9))
        epoch = int(re.search(r"EDR\s+(\d+)", scenario)[1])
        shell = datetime.fromtimestamp(epoch, zone)
        db = datetime.strptime(re.search(r"DB\s+(.+? \+00:00)", scenario)[1],
                               "%Y-%m-%d %H:%M:%S %z")
        local = re.search(r"방화벽\s+(.+?) KST", scenario)[1]
        connection = datetime.strptime(f"{shell.year}/{local}", "%Y/%m/%d %H:%M:%S").replace(tzinfo=zone)
        self.assertLess(db.date(), connection.date())
        self.assertEqual(db - connection, timedelta(minutes=3, seconds=25))
        self.assertLess(shell, connection)
        for value in (shell, connection, db):
            self.assertIn(value.astimezone(zone).strftime("%m/%d %H:%M:%S"),
                          self.answers[item]["reference_answer"])

    def test_disabled_unit_requested_by_an_enabled_unit(self):
        item = "XPL-EX04-001"
        scenario = self.questions[item]["scenario"]
        direct = set(re.findall(r"^(svc-\w+)\s+enabled\s", scenario, re.M))
        dependencies = dict(re.findall(r"(svc-\w+)\.service.*Wants=(svc-\w+)\.service", scenario))
        requested = direct | {v for k, v in dependencies.items() if k in direct}
        self.assertEqual(direct, {"svc-a", "svc-c"})
        self.assertEqual(requested, {"svc-a", "svc-c", "svc-d"})
        self.assertIn("svc-d는 disabled여도", self.answers[item]["reference_answer"])
