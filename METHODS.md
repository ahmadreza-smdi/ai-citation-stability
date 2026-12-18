# How the two answers were compared

[Summary](README.md) · [فارسی](README.fa.md) · [Topics](questions.csv) · [Coded observations](observations.csv) · [Pair results](results.csv)

## What the experiment can answer

For two replies to exactly the same question, did the visible links match? For a URL cited by only one answer, did that URL also appear in the search results recorded for the other answer?

A search event establishes only that an address appeared in a recorded result. The log cannot establish that the assistant read a page or that its contents supported a claim. Different URLs may resolve to identical pages and the content at an unchanged URL can change.

## Source and selection

This is an exploratory analysis of a previously collected business AI search sample. The original purpose was to observe discovery on selected topics. This particular comparison was designed after the replies were available.

- The archive contains 24 selected questions, 12 in English and 12 in Persian. The two language sets cover different questions. Their results do not support a language comparison.
- One model label and one Codex command-line client build were used with experimental live web search. This was a single setup. It cannot represent other assistants, deployed chat products or rankings. The experimental feature warning was present throughout.
- Each run used a fresh temporary session and an empty working directory. The instruction requested a practical answer for a small-business owner, up to 160 words, in the question’s language, with Markdown source links alongside claims. It requested no use of local context. We checked that the prompt bytes matched within each pair. Word count and claim coverage were outside this analysis.
- All first replies finished before the second round. The 48 replies completed within about 15 minutes on 17 December 2026. Within each pair the completion times were 418 to 501 seconds apart, rounded to seconds. Order was fixed. These are clustered, consecutive observations.
- The first question had two earlier attempts without recorded live search. They were excluded before this analysis. The saved manifest contains exactly two completed, search-backed answers for each question. One search snippet triggered an automated warning about a service limit. The phrase was in the returned source text. The session completed with a final answer.
- The 48 sessions recorded 52 search actions with 972 returned entries. For each answer, pool all search actions in that session. Three entries from a separate find-in-page action are excluded. The assistant could vary the search queries. The result sets were never held fixed.

This release includes paraphrased topics and coded counts. It omits original prompts, model replies, URLs, snippets, session identifiers and raw logs. Readers can reproduce the calculations from the codes. They cannot independently verify the original extraction, URL equivalences or relevance of the linked material from this release.

## Counting rules

For the main calculation, keep the entire URL exactly as recorded. Verify each final answer against its event and extract HTTP and HTTPS link targets. All 172 occurrences matched the original link register in order. A second extraction of Markdown targets and a separate SQL aggregation on the private archive agreed with the published Python counts for all 120 question and matching-rule combinations. Both checks used the same underlying observations.

The unit here is one link within one question. Make a set for each answer. Count each address once in that set even if the answer uses it repeatedly. An address that appears for three different questions contributes to three different comparisons.

1. The first and second answer sets contain 62 and 68 entries in total across questions.
2. Both answers shared 23 entries. Their combined sets contain 62 + 68 − 23 = 107 entries.
3. Only one answer cited each of 107 − 23 = 84 entries. Look for each of those in both search logs.
4. Fourteen of those entries appear in both logs. Two were cited only by answer A and 12 only by B. Keep the direction visible because the order was fixed. Two rounds cannot establish a trend.

A separate count includes repetitions. Of the 172 link occurrences, 161 matched an entire URL from the same session’s search actions. The 11 unmatched occurrences include repeats and links shared by both answers. This explains why 11 is different from the six one-sided addresses absent from both logs.

## How much does the matching rule matter?

Each row applies the same key to the search results and to the answer links, then builds fresh sets. Host standardization lowercases the parsed hostname and removes trailing dots and one leading www. All recorded URLs used HTTPS with no explicit port. No pages were fetched again to test redirects.

| Key | No shared citation, pairs | One-sided citations | Both logs | Citing side only | Opposite only | Neither | Matched occurrences out of 172 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| exact | 7 | 84 | 14 | 64 | 0 | 6 | 161 |
| fragment | 7 | 84 | 15 | 63 | 0 | 6 | 161 |
| slash | 7 | 84 | 15 | 63 | 0 | 6 | 161 |
| path | 7 | 84 | 19 | 63 | 0 | 2 | 168 |
| host | 4 | 51 | 16 | 35 | 0 | 0 | 172 |

- **exact** keeps the original text.
- **fragment** removes the first # and everything following it.
- **slash** groups by scheme, standardized host, path without trailing slashes and query. The fragment remains excluded.
- **path** groups by standardized host and path without trailing slashes. Removing a query can merge different resources.
- **host** keeps only the standardized host. Different subdomains remain distinct except for the www rule. This measures host overlap.

The same seven questions remained disjoint under the first four rules. The count of one-sided citations observed in both logs rose from 14 to 19. A report should name its matching rule alongside that count.

## File guide

**questions.csv** has one row per question. A and B denote the first and second answer. Topic descriptions in both languages describe the original question. The language column identifies which language was used. The last two columns count search actions.

**observations.csv** has 832 rows. Each is an exact URL that appeared in either answer or either result set for a question. The five key columns contain codes. Equal codes within one question and one column represent a match. Never join codes across questions. The four numeric columns are occurrence counts. Zero means that the item was absent in that recorded list.

**results.csv** has 24 rows for each of the five rules. The [scorer](score.py) calculates these fields directly from observations.csv.

| Column | Meaning |
| --- | --- |
| links_a, links_b | Distinct cited items in each answer |
| shared, union | Cited by both, cited by either or both |
| changed | Cited on exactly one side |
| both, citing_only, opposite_only, neither | The four possible search log patterns for changed items |
| both_a, both_b | Subdivision of both according to which answer cited the item |
| results_shared, results_union | Search items in common and search items in either or both logs |
| occurrences, matched | Answer link uses including repeats and the number matched within the same session |

**compare.html** embeds all 832 coded observations so a search-only address can still match a citation under a broader key. For user-entered lists, the tool trims whitespace, validates a restricted set of HTTP and HTTPS address forms and compares the remaining text exactly. It leaves missing search logs unknown. Only enter zero when you recorded a genuinely empty result set. The tool requires at least one link per answer. If a complete answer has no citations, record that as a separate outcome before making any comparisons.

## How to use this in a business review

Choose a claim that affects a decision before opening the comparison. Record the date, exact passage, scope and exceptions from each source. Write down whether the passage supports the proposed action. Repeat that check when a citation changes. A stable link can still be irrelevant, and a different link may provide the same support.

AI assisted with collection, analysis, implementation, translation and checking. There was no independent human review. These descriptive results provide no estimate of a wider failure rate or of any individual’s visibility.
