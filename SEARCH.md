# Did the assistant repeat the search?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [Study](README.md) · [فارسی](SEARCH.fa.md) · [Coded search text](queries.csv)

An employee reruns a question to check a source. There are three things worth saving separately. What did the employee ask? What did the assistant search for? Which links did the final answer cite?

Here are two examples from the same set of 24 questions. Each row compares two answers to a single unchanged user prompt.

| Topic | Visible search text | Exact search results in common | Exact citations in common |
| --- | --- | ---: | ---: |
| Q01 · Comparing documents in ChatGPT | Same single search string | 11 of 13 | 1 of 2 |
| Q02 · Writing a comparison prompt in ChatGPT | Different single search strings | 8 of 16 | 1 of 1 |

In the first case, the assistant repeated the same search string. Each search returned 12 distinct URLs. Eleven appeared in both lists. The second answer added a link absent from both recorded lists. The log cannot explain its origin.

In the second case the assistant changed the string and cited the same single URL. The same citation can hide differences in what the assistant searched for and what the search returned.

## What happened across all 24 questions?

Each cell counts **pairs of answers**. The matching rule is literal equality of the recorded text, including punctuation and case. One search action can contain several strings.

| Visible search strings across the two runs | No citation in common | Some shared citations | All citations the same | Pairs |
| --- | ---: | ---: | ---: | ---: |
| No exact string in common | 7 | 11 | 3 | 21 |
| Some strings in common | 0 | 1 | 1 | 2 |
| Same set of strings | 0 | 1 | 0 | 1 |
| Total | 7 | 13 | 4 | 24 |

In 21 pairs the two searches shared no exact string. In 14 of those 21 pairs the answers still shared at least one exact URL. Different text can express the same intent. The logs reveal only the visible search strings and results. They cannot tell us how a search service interpreted a query.

## Why the topic mix matters

All four pairs with identical citations came from the six document comparison questions. That grouping uses Q01 to Q03 and Q13 to Q15. We selected the grouping after looking at the observations.

| Questions | No citation in common | Some shared citations | All citations the same | Pairs |
| --- | ---: | ---: | ---: | ---: |
| Comparing documents | 1 | 1 | 4 | 6 |
| Other questions | 6 | 12 | 0 | 18 |

Some visible search strings named a site using the `site:` operator. Each row below groups both runs for a question. A string without this operator could still name a company or a product.

| Visible site choices | No citation in common | Some shared citations | All citations the same | Pairs |
| --- | ---: | ---: | ---: | ---: |
| Every string names a site and the same set of sites appears in both runs | 0 | 1 | 3 | 4 |
| Every string names a site and the sets differ | 0 | 1 | 0 | 1 |
| No string names a site using this operator | 4 | 5 | 0 | 9 |
| A mix of strings with and without the operator across the pair | 3 | 6 | 1 | 10 |

The first row might suggest that restricting a search makes citations repeat. All four of those questions were about document comparison. Topic and search choices overlap. This small, observational sample cannot separate their effects.

## A better check for a team

Before the next test, decide which claim would affect a business decision. Keep a copy of each exact question, every visible search string, the recorded result lists, the answer links and the supporting passages. Record a missing log as unknown. Compare the passages before acting on a change in the links.

If the question is whether an assistant changes its answer with the same evidence, give it a fixed set of documents for a separate test. A repeated live search can return different material even with the same visible wording. Keep the two tests separate.

## Reproduce the tables

The [77 coded strings](queries.csv) come from the same 52 search actions and 48 answers as the [main analysis](METHODS.md). The original observation files and scoring rules are unchanged. The extra analysis was exploratory.

Each line identifies the question, answer, search action within that answer and position of the string within that action. Each T code represents a unique exact string within its question. D codes represent the normalized host following the site operator. We lowercased the hostname, removed trailing dots and dropped a leading www. Each string had at most one site operator. The word *none* marks a string without one. Codes restart for every question. They do not identify sites or reveal the search text.

Run `python3 query_context.py` to print the tables as counts and the classifications for each pair. Run `python3 -m unittest` to check both analyses. The code reads [observations.csv](observations.csv), [questions.csv](questions.csv) and [queries.csv](queries.csv). Readers can verify the counts from the codes. Verifying the original text would require the private event logs.

[Analysis code](query_context.py) · [Tests](test_query_context.py) · [Report in Persian](SEARCH.fa.md)
