# When a profile names an employer, which name does a reader display?

Ahmadreza Samadi · 29 December 2026

This comparison follows an observation on a personal biography and earlier trials with fictional profiles. It is exploratory. The design below was fixed locally before running this new grid. There was no outside registration or independent review.

## The expected field

Compare Trafilatura 2.3.1 source-hostname and Mozilla Readability 0.6.0 siteName against the same declared site label. The HTML og:site_name and WebSite.name must agree. Neither field is required to identify the legal publisher. The two readers are software tools, not samples of search engines or AI answers.

Each page identifies a fictional researcher, the author of the profile, and one employer. The page can appear on the researcher's own site, on the employer's site or in a separately named journal published by that employer. On the third site, returning the publisher's name in place of the title counts as a site mismatch. Report the author field separately. Empty output counts as missing and stays in the denominator.

## Paired check

Cross English, Persian and Arabic with the three settings, two employer names (long or short) and explicit HTML author metadata present or absent. That makes 36 pairs. Use a single shared template, a single profile and the same visible wording within each pair. The long and short strings represent different fictional employer labels. They do not form a controlled estimate of the effect of length alone.

In each pair, the first page defines the organization separately. The second keeps the same identifier and moves the whole definition to the employment role. Reverse the move and require exact equality of the structured records. Keep the website, publisher, author, role, language and visible body fixed within a pair. Run both readers on all 72 pages. No remote page requests, scripts or models are needed for extraction.

Count exact site matches before and after the move. Classify each pair as correct both times, corrected, lost or neither. Also report the count of exact author matches with and without the explicit author tag, broken down by reader. Show both returned strings. A byline is an exact match only when it equals the stated author. The 72 variations share one template and are not independent observations.

This exercise does not show how often real sites are misidentified. A structured data change that improves one software version could have no effect or the opposite effect elsewhere. The bundled decision checker has its own narrower rules and does not determine the expected answers for this comparison.
