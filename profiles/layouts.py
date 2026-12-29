"""Generate controlled profiles and compare reader site labels, with no network calls."""
import argparse
import csv
import io
import itertools
import json
from copy import deepcopy
from html import escape
from pathlib import Path
import subprocess
import sys

from examples import HOME, NAMES, EMPLOYER, PERSON, WEBSITE

HERE = Path(__file__).resolve().parent
SITES = ("personal", "company", "journal")
TEXT = {
    "en": ("MEO", "Leaf Notes", "I compare shaded and sunny plots in urban gardens. We record the afternoon temperature on the same day and at the same height above the soil."),
    "fa": ("سبز", "برگ", "در باغ‌های شهری، قطعه‌های آفتابی و سایه‌دار را مقایسه می‌کنم. دمای بعدازظهر را در یک روز و در ارتفاع یکسان از سطح خاک ثبت می‌کنیم."),
    "ar": ("ندى", "أوراق", "أقارن بين المساحات المظللة والمشمسة في الحدائق الحضرية. نسجل درجة الحرارة بعد الظهر في اليوم نفسه وعلى الارتفاع نفسه من سطح التربة."),
}


def pair(lang, kind, size, meta):
    person, long_name, heading = NAMES[lang]
    short_name, journal, prose = TEXT[lang]
    employer = {"short": short_name, "long": long_name}[size]
    label = {"personal": person, "company": employer, "journal": journal}[kind]
    publisher = PERSON if kind == "personal" else EMPLOYER
    address = HOME + lang + "/"
    site = {"@id": WEBSITE, "@type": "WebSite", "url": HOME, "name": label,
            "publisher": {"@id": publisher}}
    researcher = {"@id": PERSON, "@type": "Person", "name": person,
                  "worksFor": [{"@type": "OrganizationRole", "worksFor": {"@id": EMPLOYER}}]}
    profile = {"@id": address + "#profile", "@type": "ProfilePage", "url": address,
               "author": {"@id": PERSON}, "mainEntity": researcher, "isPartOf": {"@id": WEBSITE}}
    organization = {"@id": EMPLOYER, "@type": "Organization", "name": employer}
    before = {"@context": "https://schema.org", "@graph": [profile, site, organization]}
    inside = deepcopy(before)
    inside["@graph"][0]["mainEntity"]["worksFor"][0]["worksFor"] = inside["@graph"].pop()
    restore = deepcopy(inside)
    role = restore["@graph"][0]["mainEntity"]["worksFor"][0]
    restore["@graph"].append(role["worksFor"])
    role["worksFor"] = {"@id": EMPLOYER}
    if restore != before:
        raise ValueError("A field changed during relocation")

    direction = "ltr" if lang == "en" else "rtl"
    author = f'<meta name="author" content="{escape(person)}">' if meta else ""
    head = (f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">'
            f'<title>{escape(heading)}</title><link rel="canonical" href="{address}">'
            f'<meta property="og:site_name" content="{escape(label)}">{author}')
    body = (f'</head><body><main><h1>{escape(heading)}</h1>'
            f'<p>{escape(person)} · {escape(employer)}</p><p>{escape(prose)}</p></main></body></html>')
    for layout, graph in zip(("separate", "inside"), (before, inside)):
        data = json.dumps(graph, ensure_ascii=False, indent=2)
        yield dict(pair=f"{lang}-{kind}-{size}-{int(meta)}", lang=lang, kind=kind, size=size,
                   meta=int(meta), layout=layout, author=person, employer=employer,
                   publisher=person if publisher == PERSON else employer, site=label,
                   url=address, html=head + f'<script type="application/ld+json">{data}</script>' + body)


def pages():
    for factors in itertools.product(NAMES, SITES, ("short", "long"), (False, True)):
        yield from pair(*factors)


def extract():
    import trafilatura
    if trafilatura.__version__ != "2.3.1":
        raise RuntimeError("Expected Trafilatura 2.3.1")
    cases = list(pages())
    js = subprocess.run(["node", str(HERE / "readability.cjs")], check=True, timeout=90,
                        input=json.dumps(cases, ensure_ascii=False).encode(), stdout=subprocess.PIPE)
    other = json.loads(js.stdout)
    for row, mozilla in zip(cases, other, strict=True):
        page = row.pop("html")
        raw = trafilatura.extract(page, url=row["url"], with_metadata=True, output_format="json")
        result = json.loads(raw or "{}")
        for reader, site, author in (("Trafilatura", result.get("source-hostname"), result.get("author")),
                                      ("Readability", mozilla["site"], mozilla["author"])):
            yield dict(**row, reader=reader, observed_site=site or "", observed_author=author or "",
                       site_match=int(site == row["site"]), author_match=int(author == row["author"]))


def render(records):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue()


def summary(records):
    cases = {(row["reader"], row["pair"], row["layout"]): row for row in records}
    expected = {(reader, r["pair"], r["layout"]) for reader in ("Trafilatura", "Readability")
                for r in pages()}
    if len(cases) != len(records) or set(cases) != expected:
        raise ValueError("Expected exactly two readings of every generated profile")
    answers = []
    for reader in ("Trafilatura", "Readability"):
        for kind in SITES:
            totals = dict(reader=reader, kind=kind, correct_both=0, corrected=0, lost=0, neither=0)
            for original in pages():
                if original["layout"] != "separate" or original["kind"] != kind:
                    continue
                a, b = [cases[reader, original["pair"], key] for key in ("separate", "inside")]
                for row in (a, b):
                    for key in ("lang", "kind", "size", "meta", "author", "employer", "publisher", "site", "url"):
                        if str(row[key]) != str(original[key]):
                            raise ValueError("Fixture changed: " + key)
                    for key in ("site", "author"):
                        if str(row[key + "_match"]) != str(int(row[key] == row["observed_" + key])):
                            raise ValueError("Score differs from displayed value")
                status = (int(a["site_match"]), int(b["site_match"]))
                totals[{(1, 1): "correct_both", (0, 1): "corrected",
                        (1, 0): "lost", (0, 0): "neither"}[status]] += 1
            answers.append(totals)
    return answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readers", action="store_true", help="Run both pinned readers and compare the rows")
    parser.add_argument("--show", metavar="PAIR", help="Print both fictional pages, e.g. en-personal-long-1")
    args = parser.parse_args()
    if args.show:
        samples = [v for v in pages() if v["pair"] == args.show]
        if len(samples) != 2:
            parser.error("Choose one pair ID from readings.csv")
        for row in samples:
            print(row["html"])
        return
    raw = (HERE / "readings.csv").read_text(encoding="utf-8")
    if args.readers and render(list(extract())) != raw:
        raise SystemExit("Reader output changed. Check versions and input pages.")
    report = render(summary(list(csv.DictReader(io.StringIO(raw)))))
    if report != (HERE / "summary.csv").read_text(encoding="utf-8"):
        raise SystemExit("Stored counts differ")
    sys.stdout.write(report)


if __name__ == "__main__":
    main()
