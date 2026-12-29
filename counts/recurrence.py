"""Compare exact URL recurrence across two answers to each question. Python 3.9+."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
DIGEST = 'db59e265f82957bf24bdf52626c6325283f7fac85970d43aeef86d8be398d225'
HEADER = ['question', 'url_code', 'first', 'second']


def read(data, supplied=False):
    if not supplied and hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Expected the unchanged observations.csv')
    rows = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    head = next(rows, None)
    if supplied and head != HEADER:
        raise ValueError('Expected question,url_code,first,second')
    pairs = defaultdict(dict)
    for i, row in enumerate(rows, 2):
        fields = row if supplied else [row[j] for j in (0, 1, 6, 8)]
        if len(fields) != 4:
            raise ValueError(f'Expected four fields at record {i}')
        question, code, a, b = fields
        if not all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,47}', k)
                   for k in (question, code)):
            raise ValueError(f'Use anonymous letter-led codes at record {i}')
        if not all(re.fullmatch(r'0|[1-9][0-9]{0,8}', n) for n in (a, b)):
            raise ValueError(f'Invalid count at record {i}')
        if code in pairs[question]:
            raise ValueError(f'Duplicate URL within a question at record {i}')
        pairs[question][code] = (int(a), int(b))
    if not pairs:
        raise ValueError('Provide at least one pair of answers')
    return pairs


def compare(pairs, reverse=False):
    results = []
    for question, links in sorted(pairs.items()):
        once = repeated = once_returns = repeated_returns = 0
        for a, b in links.values():
            if reverse:
                a, b = b, a
            if a == 1:
                once += 1
                once_returns += b > 0
            elif a > 1:
                repeated += 1
                repeated_returns += b > 0
        winner = 'unpaired'
        if once and repeated:
            delta = repeated_returns * once - once_returns * repeated
            winner = 'repeated' if delta > 0 else 'once' if delta < 0 else 'tie'
        results.append(dict(question=question, once=once, once_returns=once_returns,
                            repeated=repeated, repeated_returns=repeated_returns,
                            higher_share=winner))
    return results


def report(rows):
    mixed = [r for r in rows if r['higher_share'] != 'unpaired']
    other = [r for r in rows if r['higher_share'] == 'unpaired']

    def totals(group):
        return dict(questions=len(group), **{
            k: sum(r[k] for r in group)
            for k in ('once', 'once_returns', 'repeated', 'repeated_returns')
        })

    def mean(k):
        if not mixed:
            return None
        return str(sum(Fraction(r[k + '_returns'], r[k]) for r in mixed) / len(mixed))

    return dict(all=totals(rows), both=totals(mixed), other=totals(other),
                higher_share={k: sum(r['higher_share'] == k for r in mixed)
                              for k in ('once', 'repeated', 'tie')},
                equal_question_mean={k: mean(k) for k in ('once', 'repeated')})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Local CSV with anonymous IDs')
    parser.add_argument('--reverse', action='store_true', help='Start with answer B')
    parser.add_argument('--csv', action='store_true', help='Output one row per question')
    args = parser.parse_args()
    try:
        pairs = read((args.input or ROOT / 'observations.csv').read_bytes(),
                     supplied=args.input is not None)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    rows = compare(pairs, args.reverse)
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps(dict(direction='B to A' if args.reverse else 'A to B',
                              **report(rows)), indent=2))


if __name__ == '__main__':
    main()
