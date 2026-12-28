"""End-to-end checks on the frozen public four-condition experiment."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest

EXP = Path(__file__).resolve().parents[1] / "experiments" / "all-items"
ARMS = ("sa", "sb", "la", "lb")


def records(name):
    with (EXP / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class AllItemExperiment(unittest.TestCase):
    def test_release_manifest_and_grade_constraints(self):
        subprocess.run([sys.executable, "-B", "verify.py"], cwd=EXP, check=True)

    def test_partitions_and_paired_changes(self):
        detail = records("detail.csv")
        self.assertEqual(len(detail), 1000)
        self.assertEqual(len({x["item_id"] for x in detail}), 1000)
        self.assertEqual(len({x["family"] for x in detail}), 709)
        for row in detail:
            for model, a, b in (("sol", "sa", "sb"), ("luna", "la", "lb")):
                self.assertEqual(int(row[model+"_delta"]), int(row[b])-int(row[a]))
        for key, n in [("area",6), ("level",5), ("topic",137), ("competency",490), ("decision",5)]:
            summary = records("by_"+key+".csv")
            self.assertEqual(len(summary), n)
            self.assertEqual({x[key] for x in summary}, {x[key] for x in detail})
            for r in summary:
                group = [x for x in detail if x[key]==r[key]]
                self.check_row(r,group)
        summary = {r["subset"]:r for r in records("summary.csv")}
        self.check_row(summary["all"], detail)
        for part, n in [("new900",900), ("prior100",100)]:
            subset = [r for r in detail if r["subset"]==part]
            self.assertEqual(len(subset), n)
            self.check_row(summary[part], subset)
        self.check_row(summary["other_el5"], [r for r in detail if r["level"]=="EL5" and r["subset"]=="new900"])

    def check_row(self, row, members):
        self.assertEqual(int(row["n"]), len(members))
        self.assertEqual(int(row["families"]), len({x["family"] for x in members}))
        for a in ARMS:
            scores = [int(x[a]) for x in members]
            self.assertAlmostEqual(float(row[a]), sum(scores)/len(scores), delta=0.000006)
            self.assertEqual(int(row[a+"_full"]), scores.count(10))
            for tag in ("_critical", "_titles"):
                self.assertEqual(int(row[a+tag]), sum(int(x[a+tag]) for x in members))
        for m in ("sol", "luna"):
            changes = [int(x[m+"_delta"]) for x in members]
            self.assertEqual(int(row[m+"_up"]), sum(v>0 for v in changes))
            self.assertEqual(int(row[m+"_down"]), sum(v<0 for v in changes))
            self.assertEqual(int(row[m+"_same"]), changes.count(0))
            self.assertAlmostEqual(float(row[m+"_delta"]), sum(changes)/len(changes), delta=0.000006)

    def test_independent_repeat_and_main_results(self):
        def load(name):
            return [json.loads(x) for x in (EXP/name).read_text().splitlines()]
        primary = {(x["item_id"],x["arm"]):x for x in load("grades.jsonl")}
        repeat = load("repeat.jsonl")
        self.assertEqual(len(repeat),240)
        self.assertEqual(len({(x["item_id"],x["arm"]) for x in repeat}),240)
        self.assertEqual(len({x["item_id"] for x in repeat}),60)
        self.assertEqual(len(primary),4000)
        for r in repeat:
            old = primary[r["item_id"],r["arm"]]
            self.assertNotEqual(r["blind_key"][-1],old["blind_key"][-1])
        for row in records("detail.csv"):
            for a in ARMS:
                g = primary[row["item_id"],a]
                self.assertEqual(int(row[a]),g["score"])
                self.assertEqual(int(row[a+"_critical"]),int(bool(g["ce"])))

    def test_html_question_and_answer_integrity(self):
        import base64
        import gzip
        import re
        data = EXP.parents[1]/"dataset"/"pilot"
        def rows(path):
            return [json.loads(x) for x in path.read_text().splitlines()]
        def keyed(name, key="item_id"):
            return {x[key]:x for x in rows(data/(name+".jsonl"))}
        question, answer = keyed("questions"), keyed("answers")
        evidence, sources = keyed("evidence","evidence_id"), keyed("sources","source_id")
        grades = {(r["item_id"],r["arm"]):r for r in rows(EXP/"grades.jsonl")}
        reports = [r for a in ARMS for r in rows(EXP/("responses_"+a+".jsonl"))]
        reports.extend(rows(EXP.parent/"incident-review"/"responses.jsonl"))
        original = {(x["item_id"],x["packet"][:2]):x["response"] for x in reports}
        html = (EXP/"baseline.html").read_text()
        raw = re.search(r"atob\('([A-Za-z0-9+/=]+)'\)",html).group(1)
        self.assertEqual(html.replace(raw, "__GZIP__"),(EXP/"viewer.html.in").read_text())
        areas, payload, refs, links = json.loads(gzip.decompress(base64.b64decode(raw)))
        self.assertEqual(len(areas), 6)
        self.assertEqual(len(payload), 1000)
        self.assertEqual({x[0] for x in payload}, set(question))
        self.assertEqual(len(links), 505)
        for source, fields in links.items():
            self.assertEqual(fields[1],sources[source]["url"])
            self.assertTrue(fields[1].startswith("https://"))
        for eid, fields in refs.items():
            self.assertEqual(fields[0],evidence[eid]["statement"])
            self.assertEqual(fields[1],evidence[eid].get("source_id"))
        for item in payload:
            key=item[0]
            self.assertEqual(item[9],question[key]["question"])
            self.assertEqual(item[10],question[key]["scenario"])
            self.assertEqual(item[11],answer[key]["reference_answer"])
            self.assertEqual(item[12],[c["description"] for c in answer[key]["criteria"]])
            self.assertEqual(item[13],answer[key]["critical_errors"])
            self.assertTrue(item[19] and item[21] and item[22] and item[25])
            self.assertEqual({refs[e][1] for e in item[21]},set(item[22]))
            self.assertTrue(all(s in links for s in item[22]))
            for i,arm in enumerate(ARMS):
                candidate=item[14+i]
                judge=grades[key,arm]
                self.assertEqual(candidate[0], judge["score"])
                self.assertEqual(candidate[2:5], [judge["ce"],judge["criteria"],judge["note"]])
                self.assertEqual(candidate[5],original[key,arm])
