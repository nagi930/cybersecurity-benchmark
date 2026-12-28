"""Check the public dataset and offline HTML share the same reviewed records."""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import unittest,base64,gzip,json,hashlib,re

SOC = Path(__file__).resolve().parents[1] / "dataset" / "soc3000"

class Soc3000Tests(unittest.TestCase):
    def test_distribution_and_downloads(self):
        for entry in (SOC / "SHA256SUMS").read_text(encoding="utf8").splitlines():
            sha, path = entry.split("  ", 1)
            self.assertEqual(hashlib.sha256((SOC / path).read_bytes()).hexdigest(), sha)
        raw = gzip.decompress((SOC / "benchmark.jsonl.gz").read_bytes())
        with ZipFile(SOC / "SOC-3000.zip") as bundle:
            self.assertEqual(bundle.read("benchmark.jsonl"), raw)
            for file in ("sources.jsonl", "evidence.jsonl", "system-v4.2.txt", "rules.jsonl"):
                self.assertEqual(bundle.read(file), (SOC / file).read_bytes())
        rows = [json.loads(line) for line in raw.splitlines()]
        self.assertEqual(len(rows), 3000)
        self.assertEqual(len({r["item_id"] for r in rows}), 3000)
        self.assertEqual(len({r["scenario"] for r in rows}), 3000)
        self.assertEqual(len({r["reference_answer"] for r in rows}), 3000)
        self.assertTrue(all(sum(c["points"] for c in r["criteria"]) == 10 for r in rows))
        for field, expected in (("topic", 271), ("type_id", 28), ("track", 3)):
            counts = Counter(r[field] for r in rows)
            self.assertEqual(len(counts), expected)
            self.assertGreaterEqual(min(counts.values()), 10)
        page = (SOC / "SOC-3000.html").read_text(encoding="utf8")
        binary = re.search(r'id="payload">([A-Za-z0-9+/=]+)</script>', page).group(1)
        site = json.loads(gzip.decompress(base64.b64decode(binary)))
        self.assertEqual(len(site["items"]), len(rows))
        for item, web in zip(rows, site["items"]):
            for key in ("item_id", "question", "scenario", "reference_answer", "criteria", "references", "track"):
                self.assertEqual(item[key], web[key])
            self.assertTrue(set(item["references"]).issubset(site["ev"]))

