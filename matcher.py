"""Eligibility checks for Haq Dost. Plain Python: no LLM decides eligibility."""
import json
import operator
from collections import Counter
from datetime import date
from pathlib import Path

OPS = {
    "eq": operator.eq,
    "lt": operator.lt,
    "lte": operator.le,
    "gte": operator.ge,
    "in": lambda actual, allowed: actual in allowed,
}


def load_schemes(path=Path(__file__).parent / "data" / "schemes.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(rule, facts):
    """Return (result, missing_fields, failed_rules). result None means unknown."""
    if "field" in rule:
        value = facts.get(rule["field"])
        if value is None:
            return None, {rule["field"]}, []
        passed = OPS[rule["op"]](value, rule["value"])
        return passed, set(), [] if passed else [rule]

    kind = "all" if "all" in rule else "any"
    parts = [evaluate(child, facts) for child in rule[kind]]
    results = [part[0] for part in parts]
    failed = [item for part in parts for item in part[2]]
    missing = set().union(*(part[1] for part in parts if part[0] is None))

    if kind == "all":
        if False in results:
            return False, set(), failed
        return (None, missing, []) if None in results else (True, set(), [])
    if True in results:
        return True, set(), []
    return (None, missing, []) if None in results else (False, set(), failed)


def build_facts(household, member):
    member = dict(member)
    # Months only matter for babies, so do not ask for them from age 2 upwards.
    if member.get("age_months") is None and (member.get("age") or 0) >= 2:
        member["age_months"] = member["age"] * 12
    facts = {f"household.{key}": value for key, value in household.items()}
    facts.update({f"member.{key}": value for key, value in member.items()})
    return facts


def match_family(family, schemes, today=None):
    today = today or date.today()
    matches = []
    for scheme in schemes:
        for member in family["members"]:
            facts = build_facts(family["household"], member)
            result, missing, failed = evaluate(scheme["rules"], facts)
            deadline = scheme["deadline"]
            if result is False:
                status = "not_match"
            elif deadline and date.fromisoformat(deadline) < today:
                status, missing = "closed", set()
            elif result is None:
                status = "need_info"
            else:
                status = "check_official" if scheme["needs_official_check"] else "may_qualify"
            matches.append({
                "scheme_id": scheme["id"],
                "member_id": member["id"],
                "status": status,
                "missing": sorted(missing),
                "failed_rules": failed,
            })
    return matches


def next_questions(matches, limit=3):
    """Missing (member_id, field) pairs that affect the most schemes.

    member_id is None for household questions.
    """
    counts = Counter()
    for match in matches:
        for field in match["missing"]:
            member = match["member_id"] if field.startswith("member.") else None
            counts[(member, field)] += 1
    return [pair for pair, _ in counts.most_common(limit)]
