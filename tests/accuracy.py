"""Scores how well the AI reads 20 made-up messages. Uses the real Gemini key.

Run: python tests/accuracy.py
"""
import json
import sys
import time
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import agents
import llm
from matcher import match_family
from models import Family

# Fields that may fairly be read from the wording even though no answer lists them.
OPTIONAL = {"gender"}


def facts(data):
    return {key: value for key, value in data.items() if key != "id" and value is not None}


def pair_members(expected, found):
    """Match found people to expected people by shared values, whatever ids the AI chose."""
    names = list(expected)
    slots = names + [None] * len(found)
    best = max(permutations(slots, len(found)), key=lambda order: sum(
        sum((1 if k == "gender" else 3) for k, v in facts(member).items() if expected[name].get(k) == v)
        for name, member in zip(order, found) if name), default=())
    return dict(zip([m["id"] for m in found], best))


def likely(family, schemes):
    return {(m["member_id"], m["scheme_id"]) for m in match_family(family.model_dump(), schemes)
            if m["status"] in ("may_qualify", "check_official")}


def score(case, family, schemes):
    found = family.model_dump(exclude_none=True)
    names = pair_members(case["members"], found["members"])
    people = [("household", case["household"], found["household"])]
    people += [(name, want, next((facts(m) for m in found["members"] if names[m["id"]] == name), {}))
               for name, want in case["members"].items()]
    people += [(m["id"], {}, facts(m)) for m in found["members"] if not names[m["id"]]]
    result = {"expected": 0, "correct": 0, "missed": [], "wrong": [], "invented": []}
    for who, want, got in people:
        for field, value in want.items():
            result["expected"] += 1
            if field not in got:
                result["missed"].append(f"{who}.{field}")
            elif got[field] != value:
                result["wrong"].append(f"{who}.{field}: {got[field]} (should be {value})")
            else:
                result["correct"] += 1
        result["invented"] += [f"{who}.{k}={v}" for k, v in facts(got).items()
                               if k not in want and k not in OPTIONAL]
    truth = Family.model_validate({"household": case["household"],
                                   "members": [{"id": n, **v} for n, v in case["members"].items()]})
    renamed = family.model_dump()
    for member in renamed["members"]:
        member["id"] = names[member["id"]] or "extra_" + member["id"]
    want, got = likely(truth, schemes), likely(Family.model_validate(renamed), schemes)
    result.update(schemes_expected=len(want), schemes_found=len(want & got),
                  schemes_extra=sorted(f"{m}:{s}" for m, s in got - want))
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cases = json.loads((ROOT / "tests" / "accuracy_messages.json").read_text(encoding="utf-8"))
    schemes = json.loads((ROOT / "data" / "schemes.json").read_text(encoding="utf-8"))
    results = []
    for case in cases:
        for attempt in (1, 2, 3):
            try:
                family = agents.interview(Family(), case["text"])
                break
            except llm.LLMError as error:
                print(case["id"], "attempt", attempt, "failed:", error)
                family = None
                time.sleep(30)
        if family is None:
            continue
        result = {"id": case["id"], **score(case, family, schemes)}
        results.append(result)
        print(json.dumps(result, ensure_ascii=False))
        time.sleep(5)  # Stay inside the free plan's limit per minute.

    total = {k: sum(r[k] for r in results) for k in ("expected", "correct", "schemes_expected", "schemes_found")}
    total.update({k: sum(len(r[k]) for r in results) for k in ("missed", "wrong", "invented", "schemes_extra")})
    total["messages"] = len(results)
    total["fully_correct_messages"] = sum(not (r["missed"] or r["wrong"] or r["invented"]) for r in results)
    print(json.dumps(total))
    (ROOT / "tests" / "accuracy_results.json").write_text(
        json.dumps({"total": total, "messages": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
