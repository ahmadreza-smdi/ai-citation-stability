"""Recount citations in Ahmadreza Samadi's 48 archived answers. Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

INPUT = 'db59e265f82957bf24bdf52626c6325283f7fac85970d43aeef86d8be398d225'
KEYS = ('appearances','urls','hosts')


def counters(links):
    """Input consists of (URL code, host code) pairs, including repeats."""
    return (len(links),len({u for u,h in links}),len({h for u,h in links}))


def records(contents):
    if hashlib.sha256(contents).hexdigest() != INPUT:
        raise ValueError("Use the original observations.csv with unchanged bytes.")
    rows = list(csv.DictReader(io.StringIO(contents.decode('utf-8-sig'))))
    cases = {}
    for r in rows:
        q = r['pair']
        a,b = cases.setdefault(q, ([],[]))
        for side,links in zip(('a','b'),(a,b)):
            links.extend([(r['exact'],r['host'])]*int(r['answer_'+side]))
    if set(cases) != {f'Q{i:02}' for i in range(1,25)} or len(rows)!=832:
        raise ValueError("Unexpected study size.")
    return dict(sorted(cases.items()))


def overview(samples,minimum):
    output = {}
    for j,k in enumerate(KEYS):
        verdicts = [(a[j]>=minimum,b[j]>=minimum) for a,b in samples]
        both = sum(a and b for a,b in verdicts)
        first = sum(a and not b for a,b in verdicts)
        second = sum(b and not a for a,b in verdicts)
        output[k] = dict(answers=both*2+first+second,both=both,
                         first_only=first,second_only=second,
                         neither=len(samples)-both-first-second)
    return output


def calculate(cases):
    samples = {key:[counters(a),counters(b)] for key,(a,b) in cases.items()}
    by_limit = {str(n):overview(list(samples.values()),n) for n in range(1,8)}
    return {'pairs':samples, 'minimum':by_limit}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path,nargs='?',default=Path(__file__).with_name('observations.csv'))
    cli.add_argument('--csv', action='store_true',help='One row per answer')
    args = cli.parse_args()
    try:
        if args.file.stat().st_size > 100_000:
            raise ValueError('Unexpected file size.')
        report=calculate(records(args.file.read_bytes()))
    except (ValueError,OSError) as e:
        cli.error(str(e))
    if args.csv:
        out=csv.writer(sys.stdout,lineterminator='\n')
        out.writerow(['question','answer',*KEYS])
        for q,ab in report['pairs'].items():
            for label,values in zip(('A','B'),ab):
                out.writerow([q,label,*values])
    else:
        print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
