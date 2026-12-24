"""Source registry checks; rights status is a recorded review, not legal proof."""
from collections import Counter

def check_sources(sources, evidence, release=False):
    errors=[]
    counts=Counter(r["source_id"] for r in sources)
    errors.extend(f"duplicate source: {k}" for k,v in counts.items() if v>1)
    registry={r["source_id"]:r for r in sources}
    for row in evidence:
        if row["kind"]!="direct_source":
            continue
        ref=row.get("source_id")
        if ref not in registry:
            errors.append(f"unknown source: {row['evidence_id']}/{ref}")
            continue
        source=registry[ref]
        if release and (source["status"]!="verified" or source["rights_status"]!="approved"):
            errors.append(f"source not approved for release: {ref}")
    return errors
