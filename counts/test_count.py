"""Independent checks of all published counts and the illustrative rules."""
import csv
import hashlib
import io
import itertools
from pathlib import Path
import unittest
from count import calculate,counters,records

ROOT=Path(__file__).resolve().parent
RAW=(ROOT/'observations.csv').read_bytes()


class TestCounts(unittest.TestCase):
    def test_input(self):
        self.assertEqual(hashlib.sha256(RAW).hexdigest(),
                         'db59e265f82957bf24bdf52626c6325283f7fac85970d43aeef86d8be398d225')
        for bad in (RAW[:-1],RAW+b'\n',RAW.replace(b'E01',b'E02',1)):
            with self.assertRaises(ValueError):
                records(bad)

    def test_repeats(self):
        self.assertEqual(counters([('A','X'),('A','X'),('B','X')]),(3,2,1))
        self.assertEqual(counters([('A','X'),('B','Y'),('C','Z')]),(3,3,3))
        self.assertEqual(counters([]),(0,0,0))

    def test_per_answer(self):
        source=list(csv.DictReader(io.StringIO(RAW.decode())))
        with (ROOT/'answers.csv').open(encoding='utf-8') as f:
            saved=list(csv.DictReader(f))
        self.assertEqual(len(saved),48)
        report=calculate(records(RAW))
        keys=list(itertools.product(sorted(report['pairs']),['A','B']))
        self.assertEqual([(r['question'],r['answer'])for r in saved],keys)
        for line in saved:
            side=line['answer'].lower()
            subset=[s for s in source if s['pair']==line['question'] and int(s['answer_'+side])]
            reference=[sum(int(s['answer_'+side])for s in subset),len(subset),len(set(s['host']for s in subset))]
            self.assertEqual(reference,list(map(int,[line['appearances'],line['urls'],line['hosts']])))
            self.assertEqual(reference,list(report['pairs'][line['question']][int(side=='b')]))

    def test_questions(self):
        report=calculate(records(RAW))
        self.assertEqual(report['pairs']['Q12'],[(6,3,1),(4,3,2)])
        self.assertEqual(report['pairs']['Q09'],[(3,2,2),(3,3,3)])
        self.assertEqual([q for q,(a,b) in report['pairs'].items() if (a[1]>=3)!=(b[1]>=3)],
                         'Q05 Q08 Q09 Q10 Q17 Q19 Q23 Q24'.split())

    def test_all_rules(self):
        report=calculate(records(RAW))
        for n,metrics in report['minimum'].items():
            for i,rule in enumerate(('appearances','urls','hosts')):
                result=metrics[rule]
                pairs=list(report['pairs'].values())
                self.assertEqual(result['both'],sum(min(x[i],y[i])>=int(n)for x,y in pairs))
                self.assertEqual(result['neither'],sum(max(x[i],y[i])<int(n)for x,y in pairs))
                self.assertEqual(result['first_only'],sum(x[i]>=int(n)>y[i]for x,y in pairs))
                self.assertEqual(result['second_only'],sum(y[i]>=int(n)>x[i]for x,y in pairs))
                self.assertEqual(result['answers'],sum(x[i]>=int(n)for pair in pairs for x in pair))

    def test_minimum_three(self):
        result=calculate(records(RAW))['minimum']['3']
        self.assertEqual(result['appearances']['answers'],39)
        self.assertEqual(result['urls']['answers'],28)
        self.assertEqual(result['hosts']['answers'],16)
        self.assertEqual(result['urls']['both'],10)


if __name__=='__main__':
    unittest.main()
