import csv
import unittest
import tempfile
from pathlib import Path
import check


def run(src, observed):
    return check.compare(("id,expected\n" + src).encode(), ("id,observed\n" + observed).encode())


A = "a,https://example.org/orders/#desk\n"
B = "b,https://example.org/orders/#chair\n"


class BuyerTest(unittest.TestCase):
    def test_examples(self):
        result = check.compare((check.HERE / "expected.csv").read_bytes(),
                               (check.HERE / "observed.csv").read_bytes())
        self.assertEqual(list(result.values()), ["exact", "check-page", "check-section", "absent"])
        self.assertEqual(check.totals(result), (1, 3, 4))

    def test_different_order(self):
        self.assertEqual(check.totals(run(A + B, B + A)), (2, 2, 2))

    def test_same_id_on_wrong_page(self):
        self.assertEqual(run(A, A.replace("/orders/", "/"))["a"], "check-page")

    def test_other_language(self):
        self.assertEqual(run(A, A.replace("/orders/", "/ar/orders/"))["a"], "check-page")

    def test_new_version(self):
        self.assertEqual(run(A, A.replace("#", "?edition=2#"))["a"], "check-page")

    def test_omission(self):
        self.assertEqual(check.totals(run(A + B, A)), (1, 1, 2))

    def test_missing_fragment(self):
        self.assertEqual(run(A, A.replace("#desk", ""))["a"], "check-section")

    def test_section_case_matters(self):
        self.assertEqual(run(A, A.replace("desk", "Desk"))["a"], "check-section")

    def test_all_dropped(self):
        self.assertEqual(check.totals(run(A + B, "")), (0, 0, 2))

    def test_empty_inventory(self):
        with self.assertRaises(ValueError):
            run("", "")

    def test_duplicate_id(self):
        for pair in [(A + A, A), (A, A + A)]:
            with self.assertRaises(ValueError):
                run(*pair)

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            run(A, B)

    def test_bad_address_or_id(self):
        for bad in ("a,http://example.org/#s", "a,#section", "a,", "a,https://x.y/#%pp", "a,https://a:b@x.y/#s",
                    "a,https://example.org/#s p", "=bad,https://example.org/#s", "a,https://x.y/#s,extra"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run(A, bad)

    def test_expected_needs_section(self):
        with self.assertRaises(ValueError):
            run(A.replace("#desk", ""), A)

    def test_identical_targets_different_keys(self):
        self.assertEqual(check.totals(run(A + A.replace("a,", "b,"), A)), (1, 1, 2))

    def test_header_and_csv(self):
        with self.assertRaises(ValueError):
            check.compare(b"id,bad\n", b"id,observed\n")
        with self.assertRaises(csv.Error):
            run(A, '"a,https://example.org/orders/#desk')


class Tables(unittest.TestCase):
    def test_reconstruct(self):
        totals = check.verify()
        self.assertEqual(totals["trafilatura_full"], (12, 0, 0, 144))
        self.assertEqual(len(totals), 9)

    def test_correct_or_absent_control(self):
        with (check.HERE / "sections.csv").open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["hidden_only"] == "0"]
        self.assertEqual(len(rows), 150)
        self.assertEqual([sum(r[k] == "correct" for r in rows) for k in
                          ["trafilatura_published", "trafilatura_full", "readability_full", "publisher_published"]],
                         [4, 9, 116, 134])

    def test_bad_tables(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in ("sections.csv", "text.csv", "pages.csv", "index.html"):
                (folder / name).write_bytes((check.HERE / name).read_bytes())
            for name, before, after in [
                ("sections.csv", ",correct,", ",other,"),
                ("text.csv", ",1,", ",0,"),
                ("pages.csv", "https://a-samadi.com/,", "https://example.org/,"),
                ("index.html", '"hidden_only":"0"', '"hidden_only":"1"')
            ]:
                path = folder / name
                raw = path.read_text(encoding="utf-8")
                self.assertIn(before, raw)
                path.write_text(raw.replace(before, after, 1), encoding="utf-8")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    check.verify(folder)
                path.write_text(raw, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
