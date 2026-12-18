import csv
import io
import unittest

from score import HERE, BUCKETS, KEYS, compare, read_data, report, score


class PairedLinks(unittest.TestCase):
    def test_identical(self):
        r = compare(["A", "B", "A"], ["B", "A"], ["A"], ["B"])
        self.assertEqual((r["changed"], r["shared"], r["matched"]), (0, 2, 3))

    def test_every_bucket(self):
        r = compare(["A", "B", "E"], ["C", "D", "E"], ["A", "B", "C"], ["A"])
        self.assertEqual([r[k] for k in BUCKETS], [1, 1, 1, 1])
        self.assertEqual((r["both_a"], r["both_b"]), (1, 0))

    def test_reversal(self):
        a, b, r, s = ["a", "a"], ["b", "c"], ["a", "c"], ["a", "b"]
        left, right = compare(a, b, r, s), compare(b, a, s, r)
        for k in (*BUCKETS, "shared", "union", "changed", "matched"):
            self.assertEqual(left[k], right[k])
        self.assertEqual(left["both_a"], right["both_b"])

    def test_unobserved_logs(self):
        for left, right in [(None, None), ([], None), (None, [])]:
            self.assertNotIn("neither", compare(["a"], ["b"], left, right))
        self.assertEqual(compare(["a"], ["b"], [], [])["neither"], 2)

    def test_empty_answer(self):
        for left, right in [([], []), ([], ["a"]), (["a"], [])]:
            with self.assertRaises(ValueError):
                compare(left, right)

    def test_every_row(self):
        data = read_data(HERE / "observations.csv")
        self.assertEqual(sum(map(len, data.values())), 832)
        for key in KEYS:
            rows, totals = score(data, key)
            self.assertEqual(len(rows), 24)
            self.assertEqual(totals["occurrences"], 172)
            for r in rows:
                self.assertEqual(r["changed"], sum(r[k] for k in BUCKETS))
                self.assertEqual(r["union"], r["shared"] + r["changed"])
                self.assertEqual(r["both_a"] + r["both_b"], r["both"])
        encoded = report(data)
        self.assertEqual(encoded, (HERE / "results.csv").read_text(encoding="utf-8"))
        self.assertEqual(len(list(csv.DictReader(io.StringIO(encoded)))), 120)

    def test_reproduction(self):
        data = read_data(HERE / "observations.csv")
        for key, expected in zip(KEYS, [(7,14,64,6), (7,15,63,6), (7,15,63,6),
                                       (7,19,63,2), (4,16,35,0)]):
            _, t = score(data, key)
            self.assertEqual((t["disjoint"], t["both"], t["citing_only"], t["neither"]),
                             expected)
        t = score(data, "exact")[1]
        self.assertEqual((t["identical"], t["partial"], t["pairs_with_both"]), (4,13,11))
        self.assertEqual((t["shared"], t["union"], t["matched"]), (23,107,161))


if __name__ == "__main__":
    unittest.main()
