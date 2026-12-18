"""Count exact search text and site filters beside citation overlap. Python 3.10+."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import score

ROOT = Path(__file__).resolve().parent
DOCUMENTS = {"Q01", "Q02", "Q03", "Q13", "Q14", "Q15"}
SOURCES = ("A", "B")


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def overlap(a, b):
    if not (a and b):
        raise ValueError("An empty list is not a comparable search or answer.")
    return "same" if a == b else "partial" if a & b else "none"


def scope(a, b):
    if a == b == {"none"}:
        return "unfiltered"
    if "none" not in a | b:
        return "same_sites" if a == b else "different_sites"
    return "remaining"


def analyze():
    grouped = defaultdict(list)
    for r in read("queries.csv"):
        grouped[r["pair"], r["answer"]].append(r)
    questions = read("questions.csv")
    if set(grouped) != {(q["pair"], a) for q in questions for a in SOURCES}:
        raise ValueError("Every question needs exactly two runs.")
    observed = score.read_data(ROOT / "observations.csv")
    details = {}
    counts = {}
    for question in questions:
        pair = question["pair"]
        left, right = (grouped[pair, a] for a in SOURCES)
        for answer, batch in zip(SOURCES, [left, right]):
            jobs = int(question["searches_" + answer.lower()])
            if {int(r["action"]) for r in batch} != set(range(1, jobs + 1)):
                raise ValueError(f"Unexpected search actions in {pair} {answer}")
            for n in range(1, jobs + 1):
                indexes = sorted(int(r["position"]) for r in batch if int(r["action"]) == n)
                if indexes != list(range(1, len(indexes)+1)):
                    raise ValueError(f"Query positions disagree in {pair} {answer}")
        a, b = ({r["query"] for r in batch} for batch in (left, right))
        sa, sb = ({r["site"] for r in batch} for batch in (left, right))
        x, y = ({r["exact"] for r in observed[pair] if r[key]}
                for key in ("answer_a", "answer_b"))
        kind = overlap(x, y)
        details[pair] = dict(
            topic="document" if pair in DOCUMENTS else "other",
            strings=overlap(a, b), scope=scope(sa, sb), citations=kind,
            query_a=len(a), query_b=len(b), overlap=len(a & b)
        )
        for key in ("topic", "strings", "scope"):
            label = details[pair][key]
            bucket = counts.setdefault(label, {"none": 0, "partial": 0, "same": 0})
            bucket[kind] += 1
    return {"counts": counts, "details": details}


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
