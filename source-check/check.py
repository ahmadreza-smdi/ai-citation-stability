"""Two citations, one experiment? Counts and review rules. Python 3.10+."""
import csv
import hashlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "observations.csv"
SHA = "db59e265f82957bf24bdf52626c6325283f7fac85970d43aeef86d8be398d225"
FIELDS = ["case", "link", "host", "supplier", "timing", "stat", "funding", "team", "records"]
TARGET = {"supplier": "A", "timing": "first_reply", "stat": "median", "funding": "independent"}
OPTIONS = {"supplier": {"A", "B"}, "timing": {"first_reply", "resolution"},
           "stat": {"median", "mean"}, "funding": {"independent", "supplier"}}


def read(text):
    return list(csv.DictReader(io.StringIO(text)))


def encode(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def recount(data):
    """One row per reply. Codes are meaningful only within one question."""
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Use the original observations.csv, unchanged.")
    raw = read(data.decode("utf-8-sig"))
    result = []
    for q in sorted({r["pair"] for r in raw}):
        for side in "ab":
            col = "answer_" + side
            cited = [r for r in raw if r["pair"] == q and int(r[col])]
            result.append(dict(question=q, answer=side.upper(),
                               appearances=sum(int(r[col]) for r in cited),
                               urls=len({r["exact"] for r in cited}),
                               hosts=len({r["host"] for r in cited})))
    return result


def decide(pair):
    """Evaluate two manually checked reports. Both report ten minutes."""
    if len(pair) != 2 or {r["link"] for r in pair} != {"1", "2"}:
        raise ValueError("Expected links 1 and 2 exactly once.")
    if not pair[0]["case"] or pair[0]["case"] != pair[1]["case"]:
        raise ValueError("Expected one case.")
    failed, missing = [], []
    for field in [*TARGET, "team", "records"]:
        values = [r[field] for r in pair]
        choices = OPTIONS.get(field, {"1", "2"})
        if any(v not in choices | {"?"} for v in values):
            raise ValueError("Unexpected value for " + field)
        if "?" in values:
            missing.append(field)
        if field in TARGET:
            if any(v != TARGET[field] and v != "?" for v in values):
                failed.append(field)
        elif values[0] == values[1] != "?":
            failed.append(field)
    return ("no" if failed else "unknown" if missing else "yes", failed, missing)


def evaluate(text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != FIELDS:
        raise ValueError("Column names or order changed.")
    groups = {}
    for r in reader:
        if None in r or None in r.values() or r["host"] not in ("1", "2"):
            raise ValueError("Invalid row or host.")
        groups.setdefault(r["case"], []).append(r)
    if not groups:
        raise ValueError("No cases.")
    for case, pair in groups.items():
        outcome, failed, missing = decide(pair)
        yield dict(case=case, decision=outcome, failed=" ".join(failed), missing=" ".join(missing))


if __name__ == "__main__":
    if sys.argv[1:] == ["--answers"]:
        print(encode(recount(DATA.read_bytes())), end="")
    elif sys.argv[1:] in ([], ["--cases"]):
        print(encode(list(evaluate((HERE / "cases.csv").read_text(encoding="utf-8-sig")))), end="")
    else:
        raise SystemExit("Use --answers or --cases")
