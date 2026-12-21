# Do two citations give you two independent sources?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 21 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

An AI answer says a supplier replies in ten minutes. Two reports give that number. **Did the second team measure it again?** Ask each team which customer requests it timed.

[Download the offline exercise](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/source-check-v1.0.0/Samadi-Source-Check.html) · [Get the data, code and exercise](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/source-check-v1.0.0/Samadi-Source-Check.zip)

Open the downloaded HTML file in a browser and choose your language. Try S01, then follow the matching case to S12. The two websites, two teams and ten minutes stay the same. Change only the records the second team used and the decision changes.

## What the buyer needs

The claim is “Supplier A’s median time to first reply is ten minutes.” In this exercise the buyer requires two distinct links. Each must support that exact claim. The teams must be independent of the supplier and each other, and each must use separate records.

| Case | What the second report adds | Decision |
| --- | --- | --- |
| S01 | Another team analyses the same customer records on another website | Fails the rule |
| S12 | The second team measures a separate set of requests | Meets the rule |
| S02 | Independent teams publish separate measurements on the same website | Meets the rule |
| S13 | The second team gives no record identifiers | Need evidence |

The [16 cases](cases.csv) form eight pairs. Each pair changes one field in the second report. Both reports always give ten minutes. Numbers identify websites, teams and record sets only within a case. Different team IDs mean independent teams in this exercise. A question mark means the evidence is missing. A confirmed mismatch decides the case even if something else is unknown. The [answer key](key.csv) lists every failed and missing condition. Positive examples repeat so each comparison isolates a single change. The score is for practice.

For a real claim, keep the exact passages, dates, funding statements and descriptions of the underlying records. Open **Check your sources** to record six judgments. If a team omits the measurement period or hides its source data, leave the relevant question open. A different byline alone cannot establish independence. The checklist uses your judgments and cannot inspect the reports. Reload to clear your answers. External links require a connection.

## What changes when you count links differently?

In one [exploratory study](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/METHODS.md), a search assistant answered 24 business questions twice on 17 December 2026. Twelve questions were in English and twelve different questions were in Persian. Here is a recount of the [48 replies](answers.csv), counting each reply separately.

| Minimum in one reply | Citation appearances | Distinct exact URLs | Distinct hosts |
| --- | ---: | ---: | ---: |
| Two | 44 | 42 | 36 |
| Three | 39 | 28 | 16 |

In the first reply to question 12, three URLs appeared twice each. All six appearances led to a single host. Across replies the three columns sum to 172 appearances, 130 URL counts and 105 host counts. A URL may count again in another reply.

These are descriptive counts from one setup. The coded data cannot tell us whether either report supports a specific claim or how many independent measurements there were. The cases above are fictional and separate from the study. No model was scored on them.

## Reproduce the counts and the decisions

Unzip the download. From the `source-check` folder, use Python 3.10 or later with its standard library.

```sh
python3 -B check.py --answers
python3 -B check.py --cases
python3 -B -m unittest -v
```

Compare the first two outputs with [answers.csv](answers.csv) and [key.csv](key.csv). The first command checks the original [observations.csv](../observations.csv) against its recorded SHA-256 digest. The second uses only the fictional cases. The tests check both thresholds, all eight pairs and the decision rule.

[Version 1.0.0](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/tag/source-check-v1.0.0) · [CITATION.cff](CITATION.cff) · [RIS](citation.ris) · [BibTeX](citation.bib) · [Original study](https://github.com/ahmadreza-smdi/ai-citation-stability/tree/be04e1666420ac9dd64000230e02da5e767d6399)

AI-assisted preparation and translation. No independent review.
