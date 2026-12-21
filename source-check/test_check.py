"""Run with python3 -m unittest inside source-check."""
import csv
import io
import unittest
from collections import Counter
from itertools import product
import check


class Recount(unittest.TestCase):
    def test_rebuild(self):
        rows = check.recount(check.DATA.read_bytes())
        self.assertEqual(len(rows), 48)
        self.assertEqual(check.encode(rows), (check.HERE / "answers.csv").read_text())
        self.assertEqual((rows[22]["appearances"], rows[22]["urls"], rows[22]["hosts"]), (6, 3, 1))
        self.assertEqual(rows[22]["question"], "Q12")
        for minimum, expected in [(2, [44, 42, 36]), (3, [39, 28, 16])]:
            self.assertEqual([sum(r[k] >= minimum for r in rows) for k in ("appearances", "urls", "hosts")], expected)

    def test_damaged(self):
        with self.assertRaises(ValueError):
            check.recount(check.DATA.read_bytes()[:-1])


class PairReview(unittest.TestCase):
    def setUp(self):
        self.text = (check.HERE / "cases.csv").read_text()
        self.rows = list(csv.DictReader(io.StringIO(self.text)))
        self.valid = self.rows[2:4]

    def test_key(self):
        result = list(check.evaluate(self.text))
        self.assertEqual(check.encode(result), (check.HERE / "key.csv").read_text())
        self.assertEqual(Counter(x["decision"] for x in result), {"yes":8, "no":6, "unknown":2})

    def test_controls(self):
        for left, right in [(1,12), (7,10), (16,2), (4,14), (6,9), (15,3), (13,8), (11,5)]:
            first, second = [self.rows[n*2-2:n*2] for n in (left,right)]
            self.assertEqual(sum(a[k]!=b[k] for a,b in zip(first,second) for k in a if k!="case"),1)
            self.assertEqual(check.decide(second)[0], "yes")
            self.assertNotEqual(check.decide(first)[0], "yes")

    def test_unknowns_and_mismatches(self):
        fields = ["supplier", "timing", "stat", "funding", "team", "records"]
        correct = ["A","first_reply","median","independent","2","2"]
        wrong = ["B","resolution","mean","supplier","1","1"]
        for states in product(range(3), repeat=len(fields)):
            second = dict(self.valid[1])
            for i, key in enumerate(fields):
                second[key] = (correct[i], wrong[i], "?")[states[i]]
            expected = "no" if 1 in states else "unknown" if 2 in states else "yes"
            for notes in [[self.valid[0], second], [second, self.valid[0]]]:
                self.assertEqual(check.decide(notes)[0], expected)

    def test_known_bad_over_missing(self):
        one,two = self.valid
        self.assertEqual(check.decide([dict(one,supplier="?"),dict(two,supplier="B")])[0],"no")

    def test_host_does_not_decide(self):
        for i in range(0,len(self.rows),2):
            pair = self.rows[i:i+2]
            for a,b in product(["1","2"],repeat=2):
                updated = [dict(pair[0],host=a),dict(pair[1],host=b)]
                self.assertEqual(check.decide(pair),check.decide(updated))

    def test_incomplete_or_duplicate(self):
        for rows in [self.rows[:-1], self.rows + self.rows[:1], self.rows[:1] * 2]:
            with self.assertRaises(ValueError):
                list(check.evaluate(check.encode(rows)))

    def test_malformed(self):
        for text in ["", self.text.splitlines()[0], self.text.replace("host","website"),
                     self.text.replace("first_reply","other"),self.text.replace("S01,1,1","S01,1,0"),
                     self.text+"S17,1,2,A\n",self.text.replace("S01,","S01,extra,")]:
            with self.assertRaises(ValueError):
                list(check.evaluate(text))


if __name__ == "__main__":
    unittest.main()
