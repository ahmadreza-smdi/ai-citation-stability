"""Offline verification and a strict inventory test. Python 3.10+ standard library."""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
STATES = ("correct", "other", "missing", "absent")
READERS = ("trafilatura", "readability")
FORMATS = ("published", "short", "path", "full")
COLUMNS = tuple(f"{r}_{f}" for r in READERS for f in FORMATS) + ("publisher_published",)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(raw, fields):
    it = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    require(next(it, None) == list(fields), "Expected header " + ",".join(fields))
    for record in it:
        require(len(record) == len(fields), f"Check field count on line {it.line_num}")
        yield dict(zip(fields, record))


def inventory(raw, field):
    result = {}
    for line, row in enumerate(rows(raw, ["id", field]), 2):
        label, url = row["id"], row[field]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", label), f"Check ID at record {line}")
        require(label not in result, "Duplicate ID " + label)
        require(url and not any(c.isspace() or ord(c) < 32 for c in url), "Bad address for " + label)
        parts = urlsplit(url)
        require(url.startswith("https://") and parts.hostname and "@" not in parts.netloc
                and "\\" not in url and not re.search(r"%(?![a-fA-F0-9]{2})", url), "Expected HTTPS for " + label)
        if field == "expected":
            require(parts.fragment, "Supply a section identifier for " + label)
        result[label] = url
    return result


def compare(source, output):
    """Match stable IDs, counting missing rows against the full expected inventory."""
    before = inventory(source, "expected")
    after = inventory(output, "observed")
    require(before, "The expected inventory is empty")
    require(not (after.keys() - before.keys()), "Unrecognized output IDs")
    report = {}
    for label, goal in before.items():
        if label not in after:
            status = "absent"
        elif after[label] == goal:
            status = "exact"
        elif after[label].split("#", 1)[0] == goal.split("#", 1)[0]:
            status = "check-section"
        else:
            status = "check-page"
        report[label] = status
    return report


def totals(report):
    exact = sum(s == "exact" for s in report.values())
    kept = sum(s != "absent" for s in report.values())
    return exact, kept, len(report)


def verify(folder=HERE):
    manifest = list(rows((folder / "pages.csv").read_bytes(),
                         ("page", "html_sha256", "md_sha256", "destinations")))
    expected = {r["page"]: int(r["destinations"]) for r in manifest}
    require(len(manifest) == len(expected) == 351, "Page list")
    require(all(re.fullmatch("[a-f0-9]{64}", r[k]) for r in manifest for k in ("html_sha256", "md_sha256")),
            "Page digests")
    fields = ("page", "section", "language", "links", "hidden_only", "supplied") + COLUMNS
    data = list(rows((folder / "sections.csv").read_bytes(), fields))
    require(len(data) == len(set((r["page"], r["section"]) for r in data)) == 156, "Duplicate or missing sections")
    page_counts = Counter(r["page"] for r in data)
    require(len(page_counts) == 38 and page_counts == Counter(expected), "Section totals by page")
    require(all(int(r["links"]) > 0 and r["hidden_only"] in ("0", "1") and r["supplied"] in ("short", "full")
                for r in data), "Invalid inventory field")
    require(sum(int(r["links"]) for r in data) == 219 and sum(int(r["hidden_only"]) for r in data) == 6,
            "Link population")
    require(Counter(r["language"] for r in data) == Counter(en=67, fa=59, ar=30), "Language counts")
    require(all(r[k] in STATES for k in COLUMNS for r in data), "Unknown classification")
    require(all(r["trafilatura_path"] == r["trafilatura_full"] for r in data), "Path comparison")
    require(all((r["trafilatura_full"] == "absent") == (r["trafilatura_published"] == "absent") for r in data),
            "Check omission identities")
    require(all(len({r["readability_" + k] for k in FORMATS}) == 1 for r in data), "Readability changes")
    co = list(rows((folder / "text.csv").read_bytes(), ("page", "reader", "mode", "words_same", "output_links")))
    require(len(co) == 342 and {(r["page"], r["reader"] + "_" + r["mode"]) for r in co}
            == {(u, k) for u in page_counts for k in COLUMNS}, "Missing text comparisons")
    require(all(r["words_same"] == "1" and int(r["output_links"]) >= 0 for r in co), "Check the extracted text")
    html = (folder / "index.html").read_text(encoding="utf-8")
    embedded = re.search(r",rows=(\[.*?]);\nconst \$=", html)
    require(embedded and json.loads(embedded[1]) == data, "The offline reader differs from the CSV")
    sums = {}
    for col in COLUMNS:
        counts = Counter(r[col] for r in data)
        sums[col] = tuple(counts[k] for k in STATES)
    require(sums["trafilatura_published"] == (4, 2, 6, 144) and sums["trafilatura_short"] == (1, 2, 9, 144)
            and sums["trafilatura_full"] == (12, 0, 0, 144), "Trafilatura result")
    require(sums["readability_published"] == (116, 0, 0, 40) and sums["publisher_published"] == (134, 0, 0, 22),
            "Other results")
    return sums


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("EXPECTED", "OBSERVED"))
    args = parser.parse_args()
    try:
        if args.compare:
            report = compare(*(f.read_bytes() for f in args.compare))
            for key, flag in report.items():
                print(key, flag)
            exact, kept, total = totals(report)
            print("Exact among retained:", f"{exact}/{kept}" if kept else "undefined (no output links)")
            print("Exact among expected:", f"{exact}/{total}")
            print("Addresses only. Check the content and version separately.")
        else:
            print("condition  correct  wrong-page-with-section  missing-section  absent")
            for key, row in verify().items():
                print(key, *row)
    except (ValueError, csv.Error, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
