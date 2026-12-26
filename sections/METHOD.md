# How I counted the destinations

**Ahmadreza Samadi · 26 December 2026 · Version 1.0.0**

I noticed incorrect destinations while checking extracts from my website. That observation motivated the choice of reader, examples and intervention. I chose the comparison after inspecting the site. Treat this as an exploratory case study. The pages are related and share templates.

## Inputs

The [fixed public tree](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/tree/ea28ea8a6e84e26a383651b824542e6957f2cefc) is the published site commit from 26 December 2026. I used the committed HTML and Markdown, without running page scripts or fetching linked destinations. A live site can change or serve a modified copy.

1. Read the 351 URLs in sitemap.xml. [pages.csv](pages.csv) records their canonical addresses, file digests and eligible destination counts. The 313 pages with no eligible links contribute zero.
2. In each HTML main element, locate anchors that resolve back to the current page with a nonempty section identifier. Require exactly one HTML element with that ID. The resulting 219 link appearances cover 156 distinct page and section pairs on 38 pages. A repeated link to the same section on a page counts once. The same ID on another source page is a separate observation.
3. Include each eligible pair even if the link appears only inside a panel marked hidden or aria-hidden in the saved HTML. This leaves 67 destinations on English pages, 59 on Persian pages and 30 on Arabic pages. Six are linked only in hidden areas, two in each language. With those six excluded, the full-address version preserved 9 of 150 in Trafilatura and 116 of 150 in Readability. The publisher’s Markdown had 134. No browser interaction or CSS visibility is inferred by this filter.

## Comparison

For each of the 38 pages I used the published HTML plus three in-memory versions of the same page. Each variation replaces every anchor address for an eligible destination throughout that page, including repeated navigation references. The supplied form in [sections.csv](sections.csv) describes the main element only. Of 156 destinations, 153 used a short section link there and three used full addresses.

| Form | Example |
|---|---|
| Section only | `#skills` |
| Page path including the leading slash | `/ar/#skills` |
| Full address | `https://a-samadi.com/ar/#skills` |

The script checks that the HTML text content and every resolved anchor address stay the same before extraction. No source page has a base element. It stops if multiple pages linked from the same source share a tested identifier, which would make attribution ambiguous for this comparison.

For each variant I gave the reader the full canonical URL of the source page. I used Trafilatura 2.3.1 with Markdown output and links included, and readability-lxml 0.9 with its HTML summary. [replay.py](replay.py) contains the exact calls. Neither reader was tuned for this site. They can intentionally discard menus and links that a buyer might want to preserve.

I separately parsed each publisher Markdown copy after removing its metadata header. That copy is produced by the site, independently of the two readers. All Markdown outputs were rendered using markdown-it-py before comparing anchor addresses.

## Scoring

For each source page, inspect the href values in the output. Compare links by section ID and resolved page address. Collapse duplicate copies. Treat an empty root path as a slash. Preserve the query string. The script stops if multiple output pages share a tested ID or if a returned page falls outside the snapshot. This procedure applies to this site’s simple identifiers and addresses.

| Code | Meaning |
|---|---|
| correct | The page and ID both match the source. |
| other | The ID exists on a different page. Both observed cases led to the English homepage. |
| missing | The returned page lacks the ID. All such links led to the homepage. |
| absent | No anchor in the output has this ID. This can include a link that lost or changed its identifier. |

The count among retained destinations divides correct by correct plus other plus missing. Coverage divides correct by all 156. A missing link does not tell us whether a model has access to the section’s text. The procedure does not check a passage’s meaning, its visibility in a browser or the quality of the text itself.

[text.csv](text.csv) has 342 rows. For each page there are four conditions for each of two readers and one publisher Markdown control. The output link count includes all anchors in that output. The words_same field compares whitespace-normalized extracted text with that reader’s original result, including punctuation. Every variant matched its reader’s original text in this test. The single Markdown control is compared to itself.

## Reproduce with a local snapshot

Use Python 3.13 in an environment with the versions in [requirements.txt](requirements.txt). The recorded run used Python 3.13.18. Supply a local directory containing the sitemap and the matching HTML and Markdown files from the pinned site commit. The code does not download anything. For example, from this folder with a local Git checkout that contains the site commit, use an empty scratch directory.

```sh
SITE_REPO=/path/to/ahmadreza-smdi.github.io
SNAPSHOT=$(mktemp -d)
git -C "$SITE_REPO" archive ea28ea8a6e84e26a383651b824542e6957f2cefc -- sitemap.xml '*.html' '*.md' | tar -xf - -C "$SNAPSHOT"
python3 replay.py --site "$SNAPSHOT"
```

The program compares all three regenerated CSVs byte for byte. The smaller `python3 check.py` command checks the supplied tables and reader data only. Its optional two-file comparison uses user-provided IDs and exact addresses. It has no snapshot against which to verify the existence of a section.

A separate local pass parsed the saved HTML and extracted outputs with BeautifulSoup, Python’s HTML parser and Python Markdown. It reproduced the 1,404 output classifications. That check reused the same two extraction engines and source material. It was performed within this project, without independent replication.
