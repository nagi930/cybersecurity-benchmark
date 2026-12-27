from common import *
instruction="""해당 모의 규정과 기록만 근거로 한 문항씩 분리해 답한다. 단건은 모든 경우에 참 P, 항상 거짓 N, 나머지 U다. 집계는 항상 충족 M, 일부만 충족 H, 모두 미충족 D다. 각 문항의 답변은 '문항ID|판정 한 글자|규정ID|판정을 뒷받침하는 짧은 한국어 한 문장' 형식 한 줄이다. 규정ID의 대괄호는 빼고 수치나 관측값과 경계 조건을 근거에 포함한다. 다른 설명은 생략한다."""
if __name__=='__main__':
 tasks=rows('20/tasks.jsonl');(P/'21/task.txt').write_text(instruction)
 for i,b in enumerate('ABC'):
  d=tasks[18*i:18*(i+1)]
  (P/'21/pack'/b).write_text('SYSTEM\n'+instruction+'\nUSER\n'+'\n'.join(t['id']+' '+t['question']for t in d)+'\n')
