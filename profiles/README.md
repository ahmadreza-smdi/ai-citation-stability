# When a citation names the employer instead of the website

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

A buyer asks for a source. The team finds the right page, yet the source card says **Meadow Observatory**. That is the publisher. On the cover of the fictional journal the buyer will see **Leaf Notes**. The researcher who wrote the profile is **Hana Farid**. Which field was the card meant to display?

[Download the offline comparison](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/profile-credit-v1.0.0/Samadi-Citation-Profiles.html) · [Complete kit](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/profile-credit-v1.0.0/Samadi-Citation-Profiles-1.0.zip) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/tag/profile-credit-v1.0.0)

Open the HTML file locally and start with the journal example, `en-journal-long-1`. I moved the employer record into Hana’s job information, keeping its identifier and the visible words the same. Trafilatura changed the site label from Meadow Observatory to Leaf Notes. Mozilla Readability showed Leaf Notes both times. Both tools returned Hana Farid as the author.

## How often did the site label match?

Each row covers 12 pairs of fictional pages. I compared the returned name with the site name declared in two places on each page. The publisher can legitimately have a different name.

| Site | Trafilatura, separate employer | Trafilatura, inside job | Readability, either layout |
| --- | ---: | ---: | ---: |
| Personal | 6/12 | 12/12 | 12/12 |
| Employer | 10/12 | 10/12 | 12/12 |
| Journal | 6/12 | 12/12 | 12/12 |
| **Total** | **22/36** | **34/36** | **36/36** |

Twelve labels changed to an exact match. None moved away from a match. Both remaining differences came from the same Persian name, once with an explicit author tag and once without. Trafilatura omitted the half-space in «باغ‌های». If you allow that one spacing difference, the totals for Trafilatura become 24/36 and 36/36.

**The byline was a separate issue.** Each reader returned the expected author on all 36 pages with an HTML author tag and left the field empty on the 36 without it. All 72 pages already identified the author in the structured data.

## A check for teams building citation cards

1. Decide what the label promises. A field for the journal should show Leaf Notes. A field for the publisher should show Meadow Observatory.
2. Keep the original URL, returned text and expected field side by side. Inspect mismatches before changing a label. A shared profile can affect many cards.
3. Test the author separately. In the viewer, remove the HTML author tag and compare the two bylines. Then choose the employer site to see why replacing every company name with a person’s name would fail.

The [local checks](METHOD.md) include a small example that follows an article’s author link to a profile. It flags a disagreement for review and leaves every source file untouched.

[144 readings](readings.csv) · [Paired counts](summary.csv) · [Design](DESIGN.md) · [Reproduce the test](METHOD.md) · [Python tests](test_layouts.py)

This exploratory test uses one template, fictional pages in English, Persian and Arabic, Trafilatura 2.3.1 and Readability 0.6.0. It has had no independent review. It cannot tell us how search engines rank a page, whether an AI assistant cites it or how common these errors are on the web.

**Cite the comparison** as Ahmadreza Samadi (2026), *Which name survives web text extraction? A citation metadata test with 72 fictional profiles*, version 1.0.0. [RIS](citation.ris) · [BibTeX](citation.bib) · [CFF](CITATION.cff)
