# How to test citation links before an AI system reads a page

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 26 December 2026 · [فارسی](fa.md) · [العربية](ar.md) · [Method](METHOD.md)

**All 12 surviving links pointed to the right section. The source had 156 destinations.** The difference matters if you are buying an AI search tool and the supplier tests only the links that made it into the demo.

I tested one step before a model answers a question. I took the same pages, changed how the links were written and extracted the text again. With full web addresses, Trafilatura 2.3.1 got all 12 retained section destinations right. The other 144 had no link with that section identifier in the extracted output. The relevant words could still be there.

[Download the interactive comparison](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/section-links-v1.0.0/Samadi-Section-Links.html) · [Get the study, data and checker](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/section-links-v1.0.0/Samadi-Section-Links.zip) · [See all 156 rows](sections.csv)

## A link that works in the wrong language

The Arabic and English homepages on my site both have a skills section. On the Arabic page, `#skills` takes a visitor to the Arabic section. In one text reader it became `https://a-samadi.com#skills`. The English page has that identifier too. Checking that the page loads and the section exists would miss the language change.

Giving the reader `/ar/#skills` or `https://a-samadi.com/ar/#skills` preserved the destination. Open **index.html**, choose **Trafilatura** and switch between **Section only** and **Page path and section**. Then choose **Inspect the destinations** and filter for the wrong page.

## What happened to the 156 destinations?

Each row counts distinct pairs of page and section, including repeated links just once. A wrong page can still contain a section with that identifier.

| Input and reader | Right page and section | Wrong page, same ID exists | Wrong page, ID missing | No link with that ID |
|---|---:|---:|---:|---:|
| Published HTML · Trafilatura | 4 | 2 | 6 | 144 |
| Section only · Trafilatura | 1 | 2 | 9 | 144 |
| Page path · Trafilatura | 12 | 0 | 0 | 144 |
| Full address · Trafilatura | 12 | 0 | 0 | 144 |
| Each of the four HTML versions · Readability 0.9 | 116 | 0 | 0 | 40 |
| Publisher’s separate Markdown files | 134 | 0 | 0 | 22 |

On the published HTML, eight of Trafilatura’s twelve surviving destinations pointed to the wrong page. Expanding the addresses corrected those eight. The same 144 identifiers were absent in both versions. A team that needs those links should change what it preserves during ingestion and test again.

## Try it on your own handoff

Ask the supplier for a list of the source sections **before** extraction. Give each intended destination a stable ID. Compare it with the addresses that emerge from the same documents. Separately open a sample to check that the language, version and rule support the answer.

The [expected file](expected.csv) lists four fictional destinations. The [observed file](observed.csv) contains three. The link for a desk delivery points to exceptions on the homepage, the date link points to fees, the hours link matches and the returns link is absent.

Run in this folder using Python 3.10 or later. No dependencies are needed for these commands.

```sh
python3 check.py --compare expected.csv observed.csv
python3 check.py
python3 -m unittest -q
```

The first command reports **1 of 3** retained addresses matching exactly, or **1 of 4** expected. Try it with your own two UTF-8 CSVs using the same headers. Use one row per ID with an absolute HTTPS address. Omit missing rows from the observed file. Duplicate or unknown IDs stop the comparison. The checker works locally and never opens an address. It uses strict string equality, so a redirect or equivalent spelling can require review. It cannot decide whether the page or section exists.

## What this evidence supports

The snapshot covers 351 pages from one site in English, Persian and Arabic. Only 38 pages had eligible links. The pages share templates. This is an exploratory comparison of text extraction, with no model answers, customer data or search engine tests. It cannot establish how often other systems lose links or which reader is best for a particular application.

[Reproduce the extraction](METHOD.md) · [Original two-answer study](https://a-samadi.com/studies/ai-citation-stability/) · [Citation record](citation.bib)

Analysis and writing with AI assistance. No independent technical or language review.
