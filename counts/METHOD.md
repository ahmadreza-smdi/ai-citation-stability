# How to compare AI citations across two answers

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [Findings](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Will a repeated link return?

This follow-up was designed after the answers were collected. For each question, take each exact URL cited in answer A once as a unit. Group the URLs by frequency in A (one appearance or two or more). Within each group, divide the number appearing at least once in B by the number in that group in A. Search-only rows and links new in B contribute nothing to either denominator. A repeated appearance in B adds no extra credit. Never join codes across questions.

Of 62 first-answer URL entries, 23 returned. The repeated group contributed 8 of 20 and the single group 15 of 42. A group absent from a question has an undefined return rate. The [per-question table](recurrence.csv) labels these rows `unpaired`. The two answers still exist.

| Questions | Once in A, returned in B | Repeated in A, returned in B |
| --- | ---: | ---: |
| Both groups present in A | 8/18 | 4/13 |
| Other questions | 7/24 | 4/7 |
| All | 15/42 | 8/20 |

Pooling gives more weight to questions with more links in a group. Give each of the 11 comparable questions equal weight instead and the average shares are 5/11 for once and 4/11 for repeated. Those fractions are **averages of rates**. The counts of higher shares are four and two, with five ties.

As a sensitivity check, start with B and look back at A. Across all questions 17 of 52 single and 6 of 16 repeated links match. In the 13 questions with both groups in B the figures are 7 of 22 and 5 of 14. Three questions favor each group and seven tie. The subset result changes with direction. These are small, related observations with a fixed session order. A repeat is no guarantee of future citation or factual support.

## Reproduce the comparison or supply your own codes

Extract the [full ZIP](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/citation-counts-v1.0.0/Samadi-Citation-Counts-1.0.zip). Python 3.9 or later needs only the standard library.

```sh
python3 -B recurrence.py
python3 -B recurrence.py --reverse
python3 -B recurrence.py --csv
python3 -B recurrence.py --input example.csv
python3 -B -m unittest -v test_count test_recurrence
```

Compare the third command with [recurrence.csv](recurrence.csv). The [fictional example](example.csv) has one question favoring each group. For your own completed answer pairs, make a local UTF-8 CSV with the header `question,url_code,first,second`. Assign one row per question and exact URL in either answer. Keep codes case-sensitive and consistent within the question. Start each code with an English letter, use only letters A–Z or a–z, digits, underscores or hyphens, and limit it to 48 characters.

Use integer counts from 0 to 999999999 with no leading zeros. A zero means the URL was absent from a collected answer. Omit incomplete pairs. If neither answer cites anything, include a single placeholder such as `Q3,none,0,0`. Keep actual URLs, customer identifiers and private text out of the file. The tool checks the file format and duplicate keys. Only the person coding the answers can check completeness. A zero group size means no rate can be computed.

## What does a three-source rule count?

[Download the offline reader](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/citation-counts-v1.0.0/Samadi-Citation-Counts.html) · [All 48 results](answers.csv)

A buyer reviewing AI answers might ask for three sources. One reply in this sample shows six citations. It cites three exact URLs, twice each, on a single host. Which count should the buyer use?

**Ask for the passage that supports the decision.** If the purchase depends on a feature working under a specific condition, check whether the quoted passage covers that condition. If several sites quote the same report, look for the original. A single authoritative document may settle the question. Ten repeated links can leave it open.

## What changes when the rule changes?

One assistant answered 24 selected business questions twice. I applied three illustrative rules after the answers were collected. Each requires a count of at least three per reply.

| Count | Replies meeting the minimum, out of 48 | Both replies | First only | Second only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Every citation, including repeats | 39 | 18 | 0 | 3 | 3 |
| Distinct exact URLs | 28 | 10 | 3 | 5 | 6 |
| Distinct normalized hosts | 16 | 5 | 2 | 4 | 13 |

The last four columns count questions. Each row sums to 24 across those columns. Eleven replies met the minimum only when repeats counted. Another 12 reached three different addresses on fewer than three hosts. Three was never a requirement in the original prompt.

For **eight questions** the two replies disagreed on whether they contained at least three distinct URLs. In the released data these are Q05, Q08, Q09, Q10, Q17, Q19, Q23 and Q24. For Q09, about cost per task, both replies show three citations. The first uses one URL twice. The second has three distinct URLs.

## Check one row by hand

Open [observations.csv](observations.csv) and filter to Q12. Keep rows with a positive value in `answer_a`. The first reply cited E01, E02 and E03 twice each. All three map to H01.

| Q12 · choosing a first use of AI in a business | Citations | URLs | Hosts |
| --- | ---: | ---: | ---: |
| First reply | 6 | 3 | 1 |
| Second reply | 4 | 3 | 2 |

The second reply cites E19 once on H01, E20 once on H04 and E21 twice on H04. It has fewer visible citations and an extra host. Either reply might give better advice. The counts cannot decide that question.

## Try a different minimum

Extract the folder and open `Samadi-Citation-Counts.html` in a browser. Change the minimum from one to seven. Q09 and Q12 are shortcuts to the two examples. All 24 question codes appear in the menu. The reader embeds the cited observations and works offline. The three footer links lead to public sources if followed.

The text download records the selected question, the counts for that minimum, the limits and source links. The optional field for your own links stays separate. Use public HTTP or HTTPS addresses only, one appearance per line. Leave out private records, signed links and credentials. The page counts the strings locally, makes no requests to the addresses and saves no input in browser storage. Clear the field when done.

## Reproduce the calculation

Python 3.9 or later needs only the standard library. Run these commands in the extracted folder.

```sh
python3 -B count.py
python3 -B count.py --csv
python3 -B -m unittest -v test_count
```

The first command prints all pair counts and seven minimums in JSON. The second also lets you compare the answer-level table with [answers.csv](answers.csv). For an independent copy, use `python3 -B count.py /path/to/observations.csv`. The script verifies the original file’s SHA-256 digest before counting. A spreadsheet export may change its bytes. Use the unchanged source CSV.

For each question and each reply, keep rows with a positive `answer_a` or `answer_b` for that reply. Add the values for appearances. Count the distinct `exact` codes for URLs and the distinct `host` codes for hosts. Exclude search-only records. Codes start over at every question. A host ignores case, trailing dots and one initial www. Other subdomains are separate. Exact URLs retain differences in queries and fragments. For pasted links the browser trims surrounding whitespace, keeps the remaining address string for exact comparison and parses the hostname. Browser parsing can affect internationalized or unusual hostnames.

The sum across answers is 172 appearances, 130 within-answer URL counts and 105 within-answer host counts. This permits the same host to count in multiple replies. A change in what qualifies can result from repeated citations, several URLs under one host or changes between replies. A host does not identify an owner, publisher or independent source.

## Evidence and limits

The original collection took place on 17 December 2026. It covered one assistant using experimental web search in two fresh sessions per question, roughly seven to eight minutes apart. The first round finished before the second. Search results could vary. The 12 English and 12 Persian questions were different. Arabic is a translation of this analysis. The answers came from a selected sample. The new counts describe those replies only.

The study measures link use across whole answers. It cannot determine whether a claim was true, which links supported it or whether publishers were independent. Source codes let readers repeat the arithmetic. They do not provide the original answer text or the URLs needed to check support. AI assisted with the analysis, implementation, writing and translation. No independent human review is recorded.

## Cite the underlying observations

Ahmadreza Samadi (2026). [Do AI answers cite the same links twice?](https://a-samadi.com/studies/ai-citation-stability/) Version 1.2. [Coded observations](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/observations.csv) · [Questions](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/questions.csv) · [Original methods](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/METHODS.md)

The published study compared the links that appeared in both replies. The minimum-count analysis here is a new calculation from those data. When citing it, identify the minimum and counting rule and state that the result was calculated from the coded observations. Include the question code for an example.

The original [data](observations.csv) and [topic descriptions](questions.csv) are preserved byte for byte. [Font credits and terms](OFL.txt) cover Sora and Vazirmatn.
