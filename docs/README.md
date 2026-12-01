# ReviewLens documentation

## Index
| File | What it answers |
| --- | --- |
| [contract.md](contract.md) | Data shapes, file ownership and web app requirements |
| [expert-roster.md](expert-roster.md) | Which agent does what |
| [agent-brains.md](agent-brains.md) | Agent names, models, personalities |
| [nltk.md](nltk.md) | Tokenizing, stopwords, VADER, FreqDist, collocations |
| [spacy.md](spacy.md) | Entities, EntityRuler, noun chunks, lemmas, dependency parsing |
| [dataset.md](dataset.md) | UCI Sentiment Labelled Sentences: facts, licence, limits |
| [netlify.md](netlify.md) | What Netlify and Pyodide can run, and the configuration check |

## Use case
A shop owner or analyst has many short customer comments and no time to read them all. ReviewLens shows,
per source (Amazon phone products, IMDb films, Yelp restaurants): how positive or negative the sentences
are, which words and word pairs dominate, which aspects people praise or criticise, and which names and places
they mention (amounts are only counted by entity type). A visitor can also type their own review and see an
NLTK analysis.

It is a class project that demonstrates two libraries honestly, not a production monitoring tool. Because
the data has human labels, the app can measure VADER against them, compare with a 0.5 baseline, and show
real failures.

## Division of work
**NLTK** supplies the explainable counting and lexicon layer: tokenizing, stopwords, VADER sentiment,
frequencies and collocations. **spaCy** supplies the trained linguistic layer: named entities (plus an
EntityRuler for domain terms), noun chunks, lemmas and dependency parses. Aspect sentiment combines them:
spaCy finds the aspect and opinion words, VADER scores the opinion phrase, and the panel is labelled
"spaCy + NLTK".

## Architecture
Netlify runs Python only while building. `pipeline/build.py` downloads three NLTK data packages, loads the
3,000 sentences, calls `nlp/nltk_part.py` and `nlp/spacy_part.py`, and writes `nltk.json`, `spacy.json`,
`team.json` and `nltk_data.zip` to `site/data/`, plus `live_nltk.py` to `site/py/`.

The published site is static HTML, CSS and JavaScript that reads those JSON files. The only Python that runs
after deployment runs in the visitor's browser: Pyodide is loaded on demand, the data zip is unpacked, and
`analyze_text` processes the typed review with NLTK. There is no server, database, function or API key.

```
data/reviews -> build.py (NLTK, spaCy at build time) -> site/data/*.json -> browser dashboard
                                     live_nltk.py + nltk_data.zip -> Pyodide (browser, on demand)
```

## Open points
- No Netlify deploy has been observed by the research role.
- Pyodide 314.0.8 lists NLTK 3.9.4 while the build pins 3.10.4: test that results match.

## Sources
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences
- Local: `docs/contract.md`, `pipeline/build.py`, `CLAUDE.md`
