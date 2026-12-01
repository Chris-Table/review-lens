# QA report (Proof)

Date: 2026-11-30. Local Windows, Python 3.13.16, NLTK 3.10.4, spaCy 3.8.18. No browser was used by QA.

## Results
| Check | Result |
| --- | --- |
| Raw files | 3,000 rows, 500/500 per source. Row counts, word lengths, duplicates, non-ASCII rows and byte equality with `data/raw` match `dataset.md` |
| Sentiment, recomputed from raw files with a separate script (same VADER library) | Accuracy 0.6673, precision 0.8212, recall 0.7993, F1 0.8101, neutral rate 0.2233, baseline 0.5. Overall, per source and confusion counts (1199, 261, 803, 67, 234, 436) match `nltk.json`; per-source label counts and mean compound match too. Without the character cleaning only IMDb mean compound moves (0.0998 against 0.0996) |
| Overall counts | 41,315 tokens and 5,347 vocabulary match. Both include punctuation (5,186 punctuation-only tokens; 5,239 vocabulary items contain a letter) |
| Error examples | 24 (8 per source): text, label and score match; each is a real miss |
| Word and pair counts (samples) | Consistent. "not" is 606 against 315 literal tokens because `n't` is mapped to "not"; same effect for "not work". "customer service" excludes one "non-customer service" |
| spaCy examples | 9 sentences exist in the raw files; every entity offset slices to its text; token heads in range |
| spaCy aspect examples | 180 checked: sentence and source exist, opinion words occur in the sentence, VADER score reproduces, polarity counts sum to mentions |
| spaCy entities | No top-entity count exceeds the raw text occurrences. Ruler pattern count 36 matches the code |
| Limitations text | Listed mistakes are re-checked by the build; "slow" and "tender" are absent from the VADER lexicon; the two skipped-sentence examples give no aspects |
| Determinism | Re-running both analyses in a new process gave JSON identical to `site/data` |
| Unit tests | 32 passed (rerun after the fixes) |
| Rendering under a Node DOM stub with real JSON | All 11 panels for all 4 filters: no errors, `undefined`, `NaN` or `n/a`; entity highlight counts match; team page renders |
| Live panel, fake Pyodide fed real `analyze_text` output | Normal, empty, emoji/accented and 416-sentence inputs render |
| Relative links and anchors | Resolve, with exact file name case |
| `nltk_data.zip` | Extracted alone, NLTK 3.10.4 gives the same live result. Layout: `corpora/stopwords/`, `tokenizers/punkt_tab/english/`, `sentiment/vader_lexicon.zip` |
| `site/py/live_nltk.py` | Identical to `nlp/live_nltk.py` |
| Linux build, by reading code | `pathlib` paths, file names match case, loader splits on `\n` and tolerates CRLF. No blocker found |
| Docs, local measurable claims | NLTK stopword, lexicon, token and score examples; spaCy pipeline, labels, parse and entity examples all reproduce |

## Defects fixed
1. `site/js/app.js` overview: tokens and vocabulary now say they include punctuation.
2. `site/js/app.js` top words: note states stopword and punctuation removal and the `n't` to "not" mapping.
3. `site/js/app.js` collocations: note states adjacency, minimum count 3, ordering by score, `n't` mapping.
4. `site/js/app.js` distinctive words: note states they use dataset labels and the selection rule.
5. `site/js/app.js` errors: note states examples are picked by rule, not at random.
6. `site/index.html` limitations badge: "spaCy" to "spaCy + NLTK" (the list covers VADER scoring).
7. `docs/README.md`: no longer implies the app lists the amounts mentioned.

## Open issues
| Owner | Issue |
| --- | --- |
| orchestrator | `docs/handoff-log.md` is referenced by `agent-brains.md` but does not exist |
| orchestrator | `docs/agent-runs.json` is missing, so the Team page shows "No agent runs have been recorded" although its intro promises the record. Add it and rebuild |
| spacy-expert | Visible wrong entities not listed in limitations: "Boy" PERSON (first Amazon parse example), "Filet" PERSON and "AZ" ORG (Yelp), "a Great Network" FAC |
| spacy-expert | Aspect noise: "movie / full" from "full of wonderful dancing" appears as an example; "film" and "movie" are counted separately |
| netlify-engineer | Only direct dependencies are pinned, and NLTK data is downloaded unversioned at build time, so a later build could differ |
| qa / orchestrator | Browser uses NLTK 3.9.4 (per the docs) and the build 3.10.4: compare the same sentences in the real browser |

## Not tested
- Real browser: layout at 375px, light/dark, keyboard, contrast, CSS.
- Real Pyodide, NLTK 3.9.4, loading the zip in the browser, offline failure.
- A Netlify or any Linux build, a clean NLTK data download, a clean `pip install`.
- External links and web-sourced claims in `docs/` (Netlify, Pyodide, UCI, published model scores).
- Entity and aspect accuracy against hand labels (none exist).
- Collocation scores and distinctive-word ranking were not reimplemented independently.
