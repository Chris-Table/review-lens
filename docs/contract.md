# Interface contract

App name: **ReviewLens**. Static site in `site/`. Build: `python pipeline/build.py` (already written).
Input to both libraries: `reviews: list[{"id": int, "source": "amazon"|"imdb"|"yelp", "text": str, "label": 0|1}]`
(3,000 sentences, 500 positive and 500 negative per source). `build.py` puts `.nltk_data` on `nltk.data.path`.
`SOURCES` below means the keys `all`, `amazon`, `imdb`, `yelp`. All floats rounded to 4 places or fewer.
Output must be deterministic and JSON-serializable. Sentiment words: compound >= 0.05 positive, <= -0.05
negative, otherwise neutral.

## nlp/live_nltk.py (NLTK + stdlib only; also runs in Pyodide)
`analyze_text(text: str) -> dict`
```
{"tokens": [str], "filtered_tokens": [str],
 "sentences": [{"text": str, "compound": f, "pos": f, "neu": f, "neg": f, "label": "positive|neutral|negative"}],
 "overall": {"compound": f, "label": str},
 "top_words": [{"term": str, "count": int}],
 "bigrams": [{"phrase": str, "count": int}]}
```
Empty text returns empty lists and a neutral overall.

## nlp/nltk_part.py -> site/data/nltk.json
`analyze_reviews(reviews) -> dict`
```
{"library": "NLTK", "version": str,
 "overall": {"reviews": int, "tokens": int, "vocabulary": int},
 "sentiment": {
   "by_source": [{"source": str, "reviews": int, "positive": int, "neutral": int, "negative": int, "mean_compound": f}],
   "evaluation": {"method": str,
       "overall": M, "by_source": [M + {"source": str}],
       "confusion": {"tp": int, "fp": int, "tn": int, "fn": int, "neutral_pos": int, "neutral_neg": int}},
   "errors": [{"source": str, "text": str, "label": 0|1, "compound": f}]},   // up to 24, spread over sources
 "top_words": {SOURCES: [{"term": str, "count": int}]},                      // 20 each
 "collocations": {SOURCES: [{"phrase": str, "count": int, "score": f}]},     // up to 15 each
 "distinctive_words": {"positive": [{"term": str, "count": int}], "negative": [same]}}  // 15 each
M = {"accuracy": f, "precision": f, "recall": f, "f1": f, "neutral_rate": f, "baseline_accuracy": f}
```
Evaluation: a neutral prediction counts as wrong in accuracy (state this in `method`). Precision, recall and F1
are for the positive class. `baseline_accuracy` is the always-one-class baseline (0.5).

## nlp/spacy_part.py -> site/data/spacy.json
`analyze_reviews(reviews) -> dict`. May use NLTK VADER to score opinion phrases; label that "spaCy + NLTK".
```
{"library": "spaCy", "version": str, "model": str, "ruler_patterns": int,
 "entities": {"labels": [{"label": str, "count": int, "meaning": str}],
              "top": {SOURCES: [{"text": str, "label": str, "count": int}]}},          // up to 20 each
 "aspects": {SOURCES: [{"aspect": str, "mentions": int, "positive": int, "negative": int, "neutral": int,
                        "mean_score": f,
                        "examples": [{"text": str, "opinion": str, "score": f, "source": str}]}]},  // up to 15 aspects, 3 examples
 "noun_chunks": {SOURCES: [{"term": str, "count": int}]},                             // up to 20 each
 "examples": [{"source": str, "text": str,
     "entities": [{"start": int, "end": int, "label": str, "text": str}],             // character offsets
     "aspects": [{"aspect": str, "opinion": str, "score": f}],
     "tokens": [{"i": int, "text": str, "lemma": str, "pos": str, "dep": str, "head": int}]}],  // 9 short sentences, 3 per source
 "limitations": [str]}                                                                // observed mistakes, with real examples
```

## site/data/team.json (written by build.py)
```
{"agents": [{"agent": str, "name": str, "model": str, "job": str, "personality": str, "skills": [str], "knowledge": [str]}],
 "runs": [{"agent": str, "ran": bool, "model": str, "work": str}]}   // runs may be empty
```

## Web app (site/)
- `index.html`: header with links to the sections, `team.html`, `resources.html` and the GitHub repo
  https://github.com/Chris-Table/review-lens . A source filter (All, Amazon, IMDb, Yelp) drives the panels.
  Panels, each with a visible badge **NLTK**, **spaCy** or **spaCy + NLTK**: sentiment and VADER evaluation
  (with real errors), top words, collocations, distinctive words, aspects, entities, noun chunks, parse
  examples, limitations, and **Analyze your own review** (NLTK live through Pyodide, loaded on demand,
  with loading and error states). Footer: dataset credit (UCI, CC BY 4.0).
- `team.html`: renders team.json (who is on the team, which agents ran and what they did).
- `resources.html`: official docs (NLTK, spaCy, Pyodide, Netlify, Claude Code subagents and skills), dataset,
  the repo, and the class guide https://claude.ai/artifact/K55JqCeSxXULMmzki6yv73 .
- Pyodide: pinned version from https://cdn.jsdelivr.net/pyodide/ . Data zip at `data/nltk_data.zip`
  (layout `tokenizers/`, `corpora/`, `sentiment/`; may contain nested zips NLTK can read). Python at `py/live_nltk.py`.
