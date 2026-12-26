"""Mechanical quality checks. Passing does not establish semantic correctness."""
import re
from difflib import SequenceMatcher

# Partial credit is written as "label N점, label N점; 미충족 ... 0점."
# A "...하면 N점" segment is a lower alternative score, not an additional part.
PART = re.compile(r"(\d+)점(?!\s*:)")
SHORTHAND = re.compile(r"(?<![가-힣])각각?\s*\d+점")
PLACEHOLDER = re.compile(r"\b(?:PENDING|TODO|TBD)\b|검토 예정|검토 필요")
CIRCULAR_RATIO = 0.9
# Headings that name an answer section instead of the technical point at issue.
GENERIC_HEADING = re.compile(
    r"^#{1,6}\s*(?:최종\s*|종합\s*)?(?:결론|판단|판정|근거|조사|한계|분석|원리|해석|기술적 (?:원리|근거|해석)|판단 한계|추가 (?:조사|확인))\s*$", re.M)

def _parts(description):
    segments = description.split("미충족")[0].split(";")
    return [int(n) for s in segments if "하면" not in s for n in PART.findall(s) if int(n)]

def allowed_scores(criterion):
    """Return additive scores for explicit rubrics, retaining legacy free ranges."""
    maximum = criterion["points"]
    description = criterion.get("description", "")
    parts = _parts(description)
    if not parts or sum(parts) != maximum:
        return range(maximum + 1)
    totals = {0}
    for points in parts:
        totals |= {n + points for n in totals}
    # An explicit alternative is a lower total, never a new additive part.
    for segment in description.split("미충족")[0].split(";"):
        if "하면" in segment:
            totals.update(int(n) for n in PART.findall(segment) if int(n) <= maximum)
    return sorted(totals)

def rubric_errors(answers):
    """Contradictory partial credit; always an error, drafts included."""
    errors = []
    for row in answers:
        for c in row["criteria"]:
            label = f"{row['item_id']}/{c['criterion_id']}"
            if SHORTHAND.search(c["description"]):
                errors.append(f"shorthand partial credit: {label}")
                continue
            parts = _parts(c["description"])
            if parts and sum(parts) != c["points"]:
                errors.append(f"partial credit sum {sum(parts)} != {c['points']}: {label}")
    return errors

def quality_issues(answers, evidence):
    """Unfinished authoring: tolerated in tracked drafts, rejected in release mode."""
    issues = []
    by_id = {r["evidence_id"]: r for r in evidence}
    for r in evidence:
        # Scenario facts quote case data, where such words are ordinary content.
        if r["kind"] == "scenario_fact":
            continue
        if PLACEHOLDER.search(r.get("quote", "")) or PLACEHOLDER.search(r["statement"]):
            issues.append(f"placeholder evidence: {r['evidence_id']}")
    for row in answers:
        for c in row["criteria"]:
            if not _parts(c["description"]):
                issues.append(f"vague rubric: {row['item_id']}/{c['criterion_id']}")
        answer = " ".join(row["reference_answer"].split())
        for ref in sorted({ref for c in row["criteria"] for ref in c["evidence_ids"]}):
            record = by_id.get(ref)
            if not record or record["kind"] != "derived_inference":
                continue
            statement = " ".join(record["statement"].split())
            if statement == answer or (
                "\n" in record["statement"]
                and SequenceMatcher(None, answer, statement, autojunk=False).ratio() >= CIRCULAR_RATIO
            ):
                issues.append(f"circular inference: {row['item_id']}/{ref}")
    return sorted(set(issues + style_issues(answers, evidence)))

PLAIN_ENDING = re.compile(r"(?<!니)다(?:\*\*)?(?:\.(?!\w)|\s*\||\s*$)", re.M)

def style_issues(answers, evidence):
    """House style from docs/reference-answer-standard.md that a machine can check."""
    issues = []
    for row in answers:
        texts = [row["reference_answer"], *row.get("critical_errors", []), *(c["description"] for c in row["criteria"])]
        if any("·" in t for t in texts):
            issues.append(f"middle dot: {row['item_id']}")
        if GENERIC_HEADING.search(row["reference_answer"]):
            issues.append(f"generic heading: {row['item_id']}")
        if PLAIN_ENDING.search(re.sub(r"```.*?```", "", row["reference_answer"], flags=re.S)):
            issues.append(f"plain sentence ending: {row['item_id']}")
    # Scenario facts repeat the scenario, so this covers the scenario text too.
    issues += [f"middle dot: {r['evidence_id']}" for r in evidence if "·" in r["statement"]]
    return issues

def compare_known(issues, known):
    """Ratchet: new issues fail, and resolved ones must leave the known list."""
    return ([f"new quality issue: {i}" for i in sorted(set(issues) - set(known))]
            + [f"resolved issue still listed: {i}" for i in sorted(set(known) - set(issues))])
