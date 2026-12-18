"""Recompute the paired citation audit. Python 3.10+ with no dependencies."""
import argparse
import csv
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = ("exact", "fragment", "slash", "path", "host")
COUNTS = ("answer_a", "results_a", "answer_b", "results_b")
BUCKETS = ("both", "citing_only", "opposite_only", "neither")


def compare(a, b, ra=None, rb=None):
    """Inputs are lists of identifiers. None means an unavailable log."""
    a, b = list(a), list(b)
    if not (a and b):
        raise ValueError("Both answers need at least one link for this comparison.")
    x, y = set(a), set(b)
    result = dict(links_a=len(x), links_b=len(y), shared=len(x & y),
                  union=len(x | y), changed=len(x ^ y))
    if ra is None or rb is None:
        return result
    r, s = set(ra), set(rb)
    counts = Counter()
    for unique, own, other, side in [(x-y, r, s, "a"), (y-x, s, r, "b")]:
        for u in unique:
            bucket = {
                (True, True): "both", (True, False): "citing_only",
                (False, True): "opposite_only", (False, False): "neither"
            }[u in own, u in other]
            counts[bucket] += 1
            if bucket == "both":
                counts["both_" + side] += 1
    result.update({k: counts[k] for k in (*BUCKETS, "both_a", "both_b")})
    result.update(results_shared=len(r & s), results_union=len(r | s),
                  occurrences=len(a) + len(b),
                  matched=sum(u in r for u in a) + sum(u in s for u in b))
    return result


def read_data(path):
    groups = defaultdict(list)
    seen = set()
    lookup = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["pair", *KEYS, *COUNTS]:
            raise ValueError("Unexpected columns")
        for row in reader:
            pair = row["pair"]
            if None in row or None in row.values() or not re.fullmatch(r"Q\d{2}", pair):
                raise ValueError(f"Invalid row at line {reader.line_num}")
            for key in KEYS:
                if not re.fullmatch(key[0].upper() + r"\d{2}", row[key]):
                    raise ValueError(f"Invalid code for {key}")
            ident = pair, row["exact"]
            if ident in seen:
                raise ValueError(f"Duplicate {ident}")
            seen.add(ident)
            for left, right in zip(KEYS, KEYS[1:]):
                key = pair, row[left]
                if lookup.setdefault(key, row[right]) != row[right]:
                    raise ValueError(f"Inconsistent grouping for {key}")
            for k in COUNTS:
                if not re.fullmatch(r"0|[1-9][0-9]?", row[k]):
                    raise ValueError(f"Invalid observation count for {k}")
                row[k] = int(row[k])
            if not any(row[k] for k in COUNTS):
                raise ValueError("Row has no observations")
            groups[pair].append(row)
    if sorted(groups) != [f"Q{n:02}" for n in range(1, 25)]:
        raise ValueError("Expected all 24 pairs")
    return groups


def score(groups, key):
    rows = []
    for pair, items in sorted(groups.items()):
        a, ra, b, rb = ([r[key] for r in items for _ in range(r[k])] for k in COUNTS)
        rows.append(dict(pair=pair, **compare(a, b, ra, rb)))
    counts = {k: sum(r[k] for r in rows) for k in rows[0] if k != "pair"}
    counts.update(
        pairs=len(rows), identical=sum(r["changed"] == 0 for r in rows),
        disjoint=sum(r["shared"] == 0 for r in rows),
        partial=sum(0 < r["shared"] < r["union"] for r in rows),
        pairs_with_both=sum(r["both"] > 0 for r in rows),
        pairs_with_citing_only=sum(r["citing_only"] > 0 for r in rows),
        disjoint_results=sum(r["results_shared"] == 0 for r in rows)
    )
    return rows, counts


def report(groups):
    buffer = io.StringIO(newline="")
    writer = None
    for key in KEYS:
        rows, _ = score(groups, key)
        if writer is None:
            writer = csv.DictWriter(buffer, ["key", *rows[0]], lineterminator="\n")
            writer.writeheader()
        for row in rows:
            writer.writerow(dict(key=key, **row))
    return buffer.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", action="store_true", help="Print the per-pair CSV")
    args = parser.parse_args()
    data = read_data(HERE / "observations.csv")
    if args.pairs:
        print(report(data), end="")
    else:
        print(json.dumps({k: score(data, k)[1] for k in KEYS}, indent=2))
