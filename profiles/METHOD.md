# How to reproduce the profile comparison

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Read one pair

Unpack the study ZIP or work in the repository’s `profiles` directory. Python 3.11 or newer is recommended. These commands use the standard library and local files.

```sh
python3 -B layouts.py --show en-journal-long-1
python3 -B layouts.py
python3 -B -m unittest discover -v
```

The first command prints two complete fictional pages. They use the reserved example domain. The second checks the answers and summary from the saved readings. It does not rerun the readers. The tests also compare the page bodies and reverse the move of the employer record. To explore the saved strings without Python, open [the HTML file](Samadi-Citation-Profiles.html) locally with JavaScript enabled.

Each [row](readings.csv) identifies a pair by language, publication, employer label and author tag, in that order. A final 1 means an HTML author tag is present. For each pair there are two layouts and two readers. The long and short labels use different names. Changing the label does not isolate a length effect.

Within a pair, the first layout puts the Organization definition at the top level of the JSON-LD graph and references it by identifier from the job record. The second puts that definition inside the job record, with its identifier intact. The website’s publisher link, profile subject and author stay the same. Reversing the move reproduces the first structured record exactly. This is a check on the generated records, not a general JSON-LD validator.

## Rerun the two readers

Use a fresh copy. Installing dependencies requires network access. The extraction itself runs on generated HTML without fetching any pages. The reference run used Python 3.13.18 and Node.js 24.23.0. The Python requirements pin the reader and selected dependencies. Other dependency and platform versions may differ.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-reader.txt
npm install --ignore-scripts --no-save @mozilla/readability@0.6.0 jsdom@29.1.1
python3 -B layouts.py --readers
```

[Trafilatura](https://trafilatura.readthedocs.io/en/latest/corefunctions.html) 2.3.1 produced the JSON fields `source-hostname` and `author`. [Mozilla Readability](https://github.com/mozilla/readability) 0.6.0 produced `siteName` and `byline` in jsdom 29.1.1. The script compares the newly rendered CSV with the stored text and stops on a difference. It never replaces the observations.

## Scoring and limits

- The target for the source card is the site label. The fixture supplies identical `og:site_name` and `WebSite.name`. Publisher and employer are separate columns. The site comparison evaluates whether each field fits this use, regardless of what other uses the software supports.
- Each author target is the profile writer. Every fixture links the author to the person in structured data. Each reader returned a blank byline 36 times, all when the explicit HTML author tag was missing. Empty fields count as mismatches.
- Compare Unicode strings exactly. In [the summary](summary.csv), the separate score is `correct_both + lost` and the inside score is `correct_both + corrected`. The two employer pairs counted under `neither` lost U+200C, the Persian half-space. Removing just U+200C for comparison leaves 12 mismatches before the move and zero afterwards for Trafilatura.
- The [design](DESIGN.md) follows earlier observations. All 36 pairs use one template, one person per language and two versions of extraction software. The 144 readings do not represent 144 independent sites. No ranking, chatbot output, real customer outcomes or independent reviews were measured.

## Check the path from an article to its author

```sh
python3 -B audit_paths.py paths.json
python3 -B profile_credit.py personal.html.txt --shown "Meadow Observatory"
python3 -B profile_credit.py company.html.txt --shown "Meadow Observatory"
```

The [sample manifest](paths.json) points to saved HTML. Each row gives two relative filenames, their canonical URLs, the language, byline, expected site and a site label you previously observed for the profile. Use trusted local fixtures. The check compares a named link and a `rel="author"` link separately. It checks both canonical URLs, language, declared site and observed profile label. Look at the returned `review` list even when the command exits successfully. In this example only `profile_reader` needs review.

The second command suggests reviewing Hana Farid as the site name. The third declines because the company publishes the site. These are separate examples from the paired comparison. The checker only suggests a review when a narrow set of signals agrees, including an exact match to a separately declared employer. It never edits the input. A `keep` decision can mean that the page was ambiguous or unsupported. It does not certify accuracy.

On the 144 saved readings this rule suggests review only four times, on personal sites in English and Arabic. It misses the Persian employer string with the lost half-space and deliberately declines the journal cases. For a batch of generated pages, inspect the raw disagreements too. Count distinct profiles separately from the number of referring articles.
