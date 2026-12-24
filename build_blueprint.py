"""Validate the provisional blueprint without overwriting it."""
import json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
rows = json.loads((root / "blueprint/taxonomy.json").read_text(encoding="utf-8"))
alloc = json.loads((root / "blueprint/allocation.json").read_text(encoding="utf-8"))
assert len(rows) == len({r["topic_id"] for r in rows}) == 149
assert Counter(r["suite"] for r in rows) == {"C":25,"E":40,"W":40,"EX":10,"X":10,"R":12,"J":12}
assert sum(v for k,v in alloc["counts"].items() if k != "J") == alloc["target_total"] == 2300
assert alloc["counts"]["J"] == alloc["judge_records"] == 500
print("149 unique topics; 2300 target + 500 judge records (provisional)")
