import json
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records
from cyberbench.quality_checks import rubric_errors, quality_issues, compare_known

PILOT=Path(__file__).resolve().parents[1]/"dataset/pilot"

def answer(description, points=3, text="결론. 근거를 설명합니다."):
    return [dict(item_id="q",reference_answer=text,criteria=[dict(criterion_id="r",description=description,points=points,evidence_ids=["e"])])]

def inference(statement):
    return [dict(evidence_id="e",kind="derived_inference",statement=statement)]

class QualityTests(unittest.TestCase):
    def test_valid_sum(self):
        self.assertEqual(rubric_errors(answer("구분; A 1점, B 2점; 미충족 또는 모순 요소 0점.")),[])
    def test_wrong_sum(self):
        self.assertEqual(rubric_errors(answer("구분; A 2점, B 2점; 미충족 요소 0점.")),["partial credit sum 4 != 3: q/r"])
    def test_shorthand_rejected(self):
        for text in ("A·B·C 각 1점","세 필드 각각 1점"):
            self.assertEqual(rubric_errors(answer(text)),["shorthand partial credit: q/r"])
    def test_alternative_and_word_ending_in_gak(self):
        self.assertEqual(rubric_errors(answer("의미; 조회 의미 3점; 조회만 언급하면 1점; 미충족 0점")),[])
        self.assertEqual(rubric_errors(answer("설정 시각 1점, 정책 2점")),[])
    def test_vague_rubric(self):
        for text in ("구분; 만점: 모두 충족; 부분점수: 일부; 0점: 누락","구분 (2점: 정확, 1점: 일부, 0점: 누락)"):
            a=answer(text)
            self.assertEqual(rubric_errors(a),[])
            self.assertIn("vague rubric: q/r",quality_issues(a,[]))
    def test_circular_inference(self):
        a=answer("A 3점",text="결론.\n\n근거를 설명합니다.")
        self.assertEqual(quality_issues(a,inference("결론.\n근거를 설명합니다.")),["circular inference: q/e"])
        self.assertEqual(quality_issues(a,inference("거부 기록이 있으므로 변경되지 않았다.")),[])
    def test_placeholder(self):
        e=[dict(evidence_id="s",kind="direct_source",statement="의미",quote="PENDING EXACT QUOTATION")]
        self.assertEqual(quality_issues(answer("A 3점"),e),["placeholder evidence: s"])
    def test_scenario_text_is_not_a_placeholder(self):
        e=[dict(evidence_id="f",kind="scenario_fact",item_id="q",statement="ticket PENDING")]
        self.assertEqual(quality_issues(answer("A 3점"),e),[])
    def test_house_style(self):
        self.assertEqual(quality_issues(answer("A 3점",text="탐지·허용"),[]),["middle dot: q"])
        self.assertEqual(quality_issues(answer("A·B 3점"),[]),["middle dot: q"])
        self.assertEqual(quality_issues(answer("A 3점",text="답.\n\n## 판단 한계\n설명"),[]),["generic heading: q"])
        self.assertEqual(quality_issues(answer("A 3점",text="답.\n\n## 유출 판정\n설명"),[]),[])
    def test_formal_endings(self):
        self.assertEqual(quality_issues(answer("A 3점",text="차단했다."),[]),["plain sentence ending: q"])
        self.assertEqual(quality_issues(answer("A 3점",text="| A | 차단한다 |"),[]),["plain sentence ending: q"])
        self.assertEqual(quality_issues(answer("A 3점",text="\"차단했다\"고 말하지 않습니다. 둘 다 맞습니다."),[]),[])
    def test_advanced_items_score_expert_analysis(self):
        """EL4 and EL5 items end with a 2 to 3 point expert criterion backed by its own inference."""
        level={r["item_id"]:r["level"] for r in load_records(PILOT/"questions.jsonl")}
        for row in load_records(PILOT/"answers.jsonl"):
            if level[row["item_id"]] in ("EL4","EL5"):
                with self.subTest(row["item_id"]):
                    last=row["criteria"][-1]
                    self.assertIn(row["item_id"]+"-X",last["evidence_ids"])
                    self.assertIn(last["points"],(2,3))
    def test_ratchet(self):
        self.assertEqual(compare_known(["a"],["a"]),[])
        self.assertEqual(compare_known(["b"],["a"]),["new quality issue: b","resolved issue still listed: a"])
    def test_pilot_known_issues_current(self):
        issues=quality_issues(load_records(PILOT/"answers.jsonl"),load_records(PILOT/"evidence.jsonl"))
        known=json.loads((PILOT/"known_issues.json").read_text(encoding="utf-8"))
        self.assertEqual(compare_known(issues,known),[])
