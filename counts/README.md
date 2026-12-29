# If an AI cites a link twice, will it cite it again?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

A buyer asks an AI assistant what permissions an agent needs. The first answer cites one link twice and two other links once each. Ask again and the repeated link returns, along with one of the others. In another question, about hallucinations, only the link cited once returns. [Check Q07 and Q17](recurrence.csv).

**Repetition was an unreliable shortcut in this sample.** Across all 24 business questions, links cited more than once came back slightly more often. Restrict the comparison to questions where the first answer contained both kinds of links and the order flips.

| First answer | All 24 questions | 11 questions with both kinds |
| --- | ---: | ---: |
| Cited once | 15 of 42 returned (36%) | 8 of 18 (44%) |
| Cited twice or more | 8 of 20 returned (40%) | 4 of 13 (31%) |

The other 13 questions put **24** links in the first row and **7** in the second. They change the mix of questions behind each percentage. Within the 11 comparable questions, repeated links had the higher return rate twice, links cited once had it four times, and five were tied. [See the method and reverse check](METHOD.md).

## What should a buyer count?

In Q12 the first answer shows **six citations, three exact URLs and one host**. All three URLs disappear on the second try. One new URL is on the original host. A domain report alone would hide that change.

If a vendor promises three sources per answer, ask which unit the report uses. Here **39 of 48** answers reached three appearances, **28** reached three distinct URLs and **16** reached three hosts. Even three hosts could publish the same underlying report. Open the sources and trace the claim before relying on it.

- [Download the offline citation counter](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/citation-counts-v1.0.0/Samadi-Citation-Counts.html) and open the HTML file. Change the minimum, compare Q09 and Q12 or count your own public links. [Check all 48 answers](answers.csv).
- [Download the full study](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/citation-counts-v1.0.0/Samadi-Citation-Counts-1.0.zip) to check recurrence with [Python](recurrence.py) and [a fictional example](example.csv). The browser tool counts links within answers. The Python tool compares two answers.
- [Inspect the coded data](observations.csv) and [question topics](questions.csv). Each exact address gets one vote per question, even when it appears several times.

One search-enabled assistant answered 12 English and 12 different Persian questions twice on 17 December 2026. This exploratory follow-up cannot predict future citations or establish source quality, rankings or language differences. The Arabic guide is a translation. AI assisted the analysis and writing. No independent human review is recorded.

[Version 1.0.0](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/tag/citation-counts-v1.0.0) · [BibTeX](citation.bib) · [RIS](citation.ris) · [Original study](https://a-samadi.com/studies/ai-citation-stability/)
