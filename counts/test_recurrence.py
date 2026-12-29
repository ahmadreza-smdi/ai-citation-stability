"""Checks for the source, paired comparisons, CSV and private input format."""
import csv
from pathlib import Path
import unittest
from recurrence import compare, read, report

ROOT = Path(__file__).resolve().parent
RAW = (ROOT / 'observations.csv').read_bytes()
HEADER = b'question,url_code,first,second\n'


def run(text):
    return compare(read(HEADER + text.encode(), supplied=True))


class TestRecurrence(unittest.TestCase):
    def test_derivation(self):
        rows = compare(read(RAW))
        with (ROOT / 'recurrence.csv').open(encoding='utf-8', newline='') as f:
            self.assertEqual(list(csv.DictReader(f)),
                             [{k: str(v) for k, v in r.items()} for r in rows])
        self.assertEqual(len(rows), 24)

    def test_totals(self):
        summary = report(compare(read(RAW)))
        self.assertEqual(summary['all'], dict(questions=24, once=42, once_returns=15,
                                              repeated=20, repeated_returns=8))
        self.assertEqual(summary['both'], dict(questions=11, once=18, once_returns=8,
                                               repeated=13, repeated_returns=4))
        self.assertEqual(summary['higher_share'], dict(once=4, repeated=2, tie=5))
        self.assertEqual(summary['equal_question_mean'], dict(once='5/11', repeated='4/11'))

    def test_reverse(self):
        summary = report(compare(read(RAW), True))
        self.assertEqual(summary['all'], dict(questions=24, once=52, once_returns=17,
                                              repeated=16, repeated_returns=6))
        self.assertEqual(summary['higher_share'], dict(once=3, repeated=3, tie=7))

    def test_example(self):
        data = read((ROOT / 'example.csv').read_bytes(), supplied=True)
        self.assertEqual(report(compare(data))['higher_share'], dict(once=1, repeated=1, tie=0))

    def test_no_inflation(self):
        row, = run('Q1,X,1,7\nQ1,Y,3,2\nQ1,Z,0,9')
        self.assertEqual(row, dict(question='Q1', once=1, once_returns=1,
                                   repeated=1, repeated_returns=1, higher_share='tie'))

    def test_no_cross_question_join(self):
        r = report(run('Q1,X,1,0\nQ2,X,0,1'))
        self.assertEqual(r['all']['once_returns'], 0)
        self.assertEqual(r['both']['questions'], 0)
        self.assertIsNone(r['equal_question_mean']['once'])

    def test_fractions(self):
        row, = run('Q1,X,1,1\nQ1,Y,1,0\nQ1,Z,2,1')
        self.assertEqual(row['higher_share'], 'repeated')

    def test_empty_answers(self):
        row, = run('Q1,none,0,0')
        self.assertEqual(row['higher_share'], 'unpaired')
        self.assertEqual(row['once'] + row['repeated'], 0)

    def test_integrity(self):
        with self.assertRaises(ValueError):
            read(RAW + b'\n')

    def test_bad_rows(self):
        for text in ('', 'Q1,X,0,1\nQ1,X,1,0', 'Q1,X,1', 'Q1,X,1,2,3',
                     'Q1,X,00,1', 'Q1,X,1,-1', 'Q1,X,,0', 'Q1,X,1,0.5',
                     '=Q1,X,1,0', 'Q1,https://example.org,1,0', 'Q1,X,1,١'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                run(text)

    def test_header(self):
        with self.assertRaises(ValueError):
            read(b'question,url_code,second,first\nQ1,X,1,1', supplied=True)


if __name__ == '__main__':
    unittest.main()
