"""Preserve the original input-only contract for the question authoring tools."""
import sys,subprocess,unittest
from pathlib import Path
EXP=Path(__file__).resolve().parents[1]/"experiments"/"by-type"
class TypedPrompts(unittest.TestCase):
    def test_message_order_and_no_hidden_answer_fields(self):
        subprocess.run([sys.executable,'-B','-c',"""
from prompts import *
tags=labels()
assert set(tags)==set(Q) and len(tags)==1000 and set(tags.values())==set(TYPES)
with (HERE/'classification.csv').open(encoding='utf-8-sig') as f:
 for x in csv.DictReader(f):
    assert sha(Q[x['item_id']]['question'])==x['question_sha256']
for k,t in tags.items():
    question=Q[k]
    text=user_input(k,t)
    assert text.startswith('[답변 형식]') and text.index('[답변 규칙]')<text.index('[질문]')
    assert text.endswith('[질문]\\n'+question['question']+'\\n\\n[분석 자료]\\n'+question['scenario'])
    assert messages(k,t)==[dict(role='system',content=SYSTEM),dict(role='user',content=text)]
    Q[k]={key:question[key] for key in ('question','scenario')}
    assert text==user_input(k,t)
"""],cwd=EXP,check=True)
