# Persian News Search

Information Retrieval coursework at Amirkabir University of Technology. The original Phase 1 notebooks develop Persian text preprocessing and inverted indexing. The standalone Phase 2 demo rebuilds a positional index and ranks a small bundled corpus of four example articles.

| Archived phase | Problem and method |
| --- | --- |
| [Phase 1.1](coursework/phase-1-1/) | Normalize, tokenize and lemmatize Persian text. |
| [Phase 1.2](coursework/phase-1-2/) | Construct positional postings. |
| [Phase 1.3](coursework/phase-1-3/) | Combine the index and query processing. |

## From a query to ranked results

1. Normalize common Arabic letter variants to their Persian equivalents and tokenize the title, body and query.
2. Store each term's document IDs and positions. For a phrase query, check that the tokens appear consecutively.
3. Optionally keep the top `N` document candidates per query term by frequency. Score the eligible documents with TF–IDF cosine similarity or Jaccard overlap.

The archived coursework uses Hazm and reads its original news collection and token artifact. The demonstration uses Python's standard library and includes its own [example documents](examples/news.json).

## How positions affect a match

The demo numbers title and article tokens together from zero. For the bundled query `هوش مصنوعی`, the next token must be `مصنوعی` immediately after a position containing `هوش`.

| Example document | Positions of `هوش` | Positions of `مصنوعی` | Consecutive matching pairs |
| --- | --- | --- | --- |
| D1 · خبرهای هوش مصنوعی | 1, 10 | 2, 11 | 1 → 2 and 10 → 11 |
| D3 · نمایشگاه پروژه‌های دانشگاهی | 10 | 11 | 10 → 11 |

Reversing the two tokens still returns D1 and D3 in ordinary matching, which considers the union of per-term candidates. With `--phrase`, the reversed query returns no documents. With `--phrase --champions 1`, the original query returns only D1 because the demo truncates each term's candidates by occurrence count **before** verifying offsets. This shows how candidate pruning can remove a valid phrase result. [Bundled examples](examples/news.json) · [Candidate selection](search.py)

## Data sources

| Input | What it contains | How to use it |
| --- | --- | --- |
| `IR_data_news_12k.json` | 12,202 articles from the Phase 1 course archive. All URL hosts in the file point to [Fars News Agency](https://farsnews.ir/). | Use the copy supplied with the course for the [archived notebooks](coursework/). The publisher link identifies the source of the articles. |
| `IR_data_news_5k.json` | 5,000 articles from the Phase 2 coursework, with URLs from the same publisher. | Use the original Phase 2 course file when reproducing work at that scale. |
| [`examples/news.json`](examples/news.json) | Four synthetic Persian articles written for the standalone example. | Run `python search.py` as shown below to reproduce the example scores. |

## Run the examples

```bash
python search.py "هوش مصنوعی" --phrase
python search.py "دانشگاه" --method jaccard --champions 2
```

![Scores returned by the two example search commands](docs/ranked-results.png)

| Command | Document | Score |
| --- | --- | ---: |
| Phrase with cosine | D1 · خبرهای هوش مصنوعی | 0.575 |
| Phrase with cosine | D3 · نمایشگاه پروژه‌های دانشگاهی | 0.234 |
| Jaccard with two candidates per term | D4 · خبر ورزشی دانشگاه | 0.091 |

The quoted phrase in the first command is matched token by token. The second command searches for the exact token `دانشگاه`. The title word `دانشگاهی` in D3 carries a different suffix, and the standalone demo leaves it as a distinct token. The scores describe retrieval similarity on this four-document corpus.

Use `--data path/to/news.json` to try another UTF-8 collection. Each item must have `title` and `content` strings. [Demo source](search.py) · [Original Phase 1 coursework](coursework/)
