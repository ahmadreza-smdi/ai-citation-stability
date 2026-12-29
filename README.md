# Do AI answers cite the same links twice?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md) · [Methods and limits](METHODS.md)

A team asks an AI assistant which permissions an agent needs. Both answers cite three links. Has the team seen the same evidence twice?

In this example, **two links were the same**. A third address appeared in both searches but only the second answer cited it. You can see that change in [question 7](#follow-one-question).

Across 24 business questions asked twice, **11 pairs** contained at least one address that appeared in both search logs and only one answer. A missing citation by itself tells you very little about what search returned.

**Did the assistant repeat the search?** In 21 of 24 pairs, no exact search string was repeated. Fourteen of those pairs still shared a citation. All four pairs with identical citation sets involved document comparison. [See both examples and the topic breakdown](SEARCH.md).

[Download the study and offline tool](https://github.com/ahmadreza-smdi/ai-citation-stability/archive/refs/heads/main.zip) · [View all 24 topics](questions.csv) · [Inspect the counts](results.csv)

**Would you quote the number?** Two reports put a supplier’s response time at ten minutes. [Compare the records behind the reports](source-check/README.md) or [download the offline exercise](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/source-check-v1.0.0/Samadi-Source-Check.html).

**Do citation links survive text extraction?** With full addresses, 12 of 12 retained links led to the right section in one reader. The input had 156 destinations. [Check the missing links](sections/README.md) or [compare two text readers offline](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/section-links-v1.0.0/Samadi-Section-Links.html).

**[Why does a citation show the employer instead of the site name?](profiles/README.md)** In 36 pairs of fictional profiles, moving the employer record changed exact site matches in Trafilatura from 22 to 34. Mozilla Readability matched all 36 in both layouts. [Compare the site name and byline offline](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/profile-credit-v1.0.0/Samadi-Citation-Profiles.html).

**[Does a link cited twice come back in the next AI answer?](counts/README.md)** In this AI citation analysis, the answer depends on which questions you include. One reply shows six citations to three URLs on one host. [Count links offline](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/citation-counts-v1.0.0/Samadi-Citation-Counts.html).

## Check a pair of answers

Extract the download and open **compare.html** in a browser. Select **Compare your links** and try the example. To use your own answers, clear the fields and paste one public link per line. If you saved both search logs, you can compare those too. Without them the tool leaves the search comparison unknown.

The file works offline in English, Persian and Arabic. Arabic is a reading option. The sample covers English and Persian questions only. It never opens the links. Your comparison uses the exact text of each address. The tool ignores repeated lines within each list. Please leave out private links.

## What changed in this sample?

One search-enabled assistant answered 12 English and 12 Persian questions twice on 17 December. The paired replies finished about seven to eight minutes apart. Each pair used the same prompt.

| Exact links in the two answers | Question pairs |
| --- | ---: |
| No links in common | 7 |
| Some links in common | 13 |
| Same set of links | 4 |

Six of the seven pairs with no shared citation still had at least one search result in common. Ignoring the query, fragment and trailing slashes and comparing by standardized host and path left the same seven pairs without a shared citation. Comparing only hosts reduced that count to four.

The two answers together cited 107 distinct addresses **when counted separately within each question**. Both answers cited 23 of those. Only one answer cited each of the other 84.

| Where did those 84 addresses appear in the search logs? | Addresses counted within each question |
| --- | ---: |
| Only in the search for the answer that cited it | 64 |
| In both searches | 14 |
| Only in the opposite search | 0 |
| In neither recorded search | 6 |

The 14 cases occurred across 11 questions. The six unmatched addresses remain unexplained. Different addresses can lead to the same material. The study did not check whether the claims changed, whether an answer was correct or why the assistant chose a source.

## Follow one question

For the question about agent permissions, ten exact URLs appeared in both sets of search results. The answers cited four distinct URLs between them. These codes refer only to this question.

| Code | Search A | Answer A | Search B | Answer B |
| --- | --- | --- | --- | --- |
| E01 | Yes | Yes | Yes | Yes |
| E02 | Yes | Yes | Yes | Yes |
| E03 | Yes | Yes | No | No |
| E12 | Yes | No | Yes | Yes |

E03 disappeared from the recorded results in the second run. E12 was in both result lists. Only the second answer cited it. In each answer E02 appeared twice, so counting link occurrences would obscure the comparison.

For a decision about permissions, pick one proposed action, such as sending a message. Save the exact supporting passage and check who can authorize the action. If a different source turns up tomorrow, compare what each passage permits.

## Reproduce the counts

The public files use pair-specific codes in place of URLs. The method is exploratory and covers one experimental search configuration. AI assisted with the analysis, writing, translation and checks. There has been no independent human review. The [methods](METHODS.md) explain the selection, validation and limits of the coded data.

From the extracted directory with Python 3.10 or newer, run these commands. The scripts use only the standard library and run offline.

```sh
python3 score.py
python3 score.py --pairs
python3 -m unittest
```

[Observations](observations.csv) · [Scorer](score.py) · [Tests](test_score.py) · [Offline tool source](compare.html) · [Citation metadata](CITATION.cff)

### Suggested citation

Samadi, Ahmadreza (2026). *Do AI answers cite the same links twice?* Version 1.2. [Study and coded data](https://github.com/ahmadreza-smdi/ai-citation-stability).

[More business AI research by Ahmadreza Samadi](https://a-samadi.com/studies/business-ai/)
