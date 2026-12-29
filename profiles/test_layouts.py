from collections import Counter
import csv
import json
import re
import unittest

import layouts
from profile_credit import check


class ReaderTests(unittest.TestCase):
    def setUp(self):
        with (layouts.HERE / "readings.csv").open(encoding="utf-8", newline="") as stream:
            self.data = list(csv.DictReader(stream))

    def test_population(self):
        pages = list(layouts.pages())
        self.assertEqual(len(pages), 72)
        self.assertEqual(len(set(r["html"] for r in pages)), 72)
        self.assertEqual(Counter(x["lang"] for x in pages), {"en": 24, "fa": 24, "ar": 24})

    def test_equivalent(self):
        items = list(layouts.pages())
        for a, b in zip(items[::2], items[1::2]):
            self.assertEqual(a["pair"], b["pair"])
            graph = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
            self.assertEqual(graph.sub("", a["html"]), graph.sub("", b["html"]))
            first, second = [json.loads(graph.search(v["html"])[1])["@graph"] for v in (a, b)]
            old = first.pop()
            moved = second[0]["mainEntity"]["worksFor"][0]
            self.assertEqual(old, moved["worksFor"])
            moved["worksFor"] = {"@id": old["@id"]}
            self.assertEqual(first, second)
            self.assertEqual(first[1]["name"], a["site"])
            self.assertEqual(first[1]["publisher"]["@id"],
                             layouts.PERSON if a["kind"] == "personal" else layouts.EMPLOYER)

    def test_author(self):
        for row in self.data:
            self.assertEqual(row["observed_author"], row["author"] if row["meta"] == "1" else "")

    def test_pairs(self):
        totals = layouts.summary(self.data)
        self.assertEqual([x["correct_both"] for x in totals], [6, 10, 6, 12, 12, 12])
        self.assertEqual([x["corrected"] for x in totals], [6, 0, 6, 0, 0, 0])
        self.assertEqual([x["neither"] for x in totals], [0, 2, 0, 0, 0, 0])
        self.assertEqual(sum(r["lost"] for r in totals), 0)

    def test_spacing(self):
        failed = [r for r in self.data if r["site_match"] == "0" and r["layout"] == "inside"]
        self.assertEqual(len(failed), 2)
        for row in failed:
            self.assertEqual(row["site"].replace("\u200c", ""), row["observed_site"])
            self.assertNotEqual(row["site"], row["observed_site"])

    def test_conflicts(self):
        for rows in [self.data[:-1], self.data + [self.data[0]], [self.data[1]] + self.data[1:]]:
            with self.assertRaises(ValueError):
                layouts.summary(rows)
        for field in ("observed_site", "author_match", "site", "publisher", "layout", "pair"):
            with self.assertRaises(ValueError):
                layouts.summary([{**self.data[0], field: "changed"}] + self.data[1:])

    def test_suggestions_do_not_overrule_the_fixture(self):
        pages = {(x["pair"], x["layout"]): x["html"] for x in layouts.pages()}
        suggestions = []
        for row in self.data:
            report = check(pages[row["pair"], row["layout"]], row["observed_site"])
            if report["decision"] == "review":
                self.assertEqual(row["kind"], "personal")
                self.assertEqual(report["suggested"], row["site"])
                suggestions.append(row["pair"])
        self.assertEqual(sorted(suggestions), sorted(
            f"{lang}-personal-long-{flag}" for lang in ("ar", "en") for flag in (0, 1)))


if __name__ == "__main__":
    unittest.main()
