"""Paired pilot cases. Each edit changes one premise, leaving the task unchanged."""

# Original item, companion, original observation, replacement observation.
EDITS = (
    (
        "COM-C14-003", "COM-C14-005",
        "관제 시스템이 같은 활동에 같은 event_id를 부여함",
        "event_id는 장비별로 독립 발급하며 장비 간 값이 겹칠 수 있음. 중복 가능성이 있는 조합은 b와 c뿐임",
    ),
    (
        "COM-C15-002", "COM-C15-006",
        "제품 B   공격 50건 중 경보 30건",
        "제품 B   공격 50건 중 경보 40건",
    ),
    (
        "EDR-E13-001", "EDR-E13-006",
        r"거부(상속)  CORP\Contractors   읽기, 쓰기",
        r"거부(상속)  CORP\Contractors   읽기",
    ),
    (
        "XPL-EX04-001", "XPL-EX04-004",
        "Wants=svc-d.service",
        "Wants=svc-c.service",
    ),
)


def companions(originals):
    """Yield candidate questions without leaking the pairing into model input."""
    for source, target, before, after in EDITS:
        row = originals[source]
        if row["scenario"].count(before) != 1:
            raise ValueError(f"{source}: check the premise before regenerating {target}")
        yield dict(row, item_id=target, scenario=row["scenario"].replace(before, after),
                   status="draft")
