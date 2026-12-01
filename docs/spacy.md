# spaCy in ReviewLens

Pinned: `spacy==3.8.18` (Python >=3.10,<3.16) with `en_core_web_sm` 3.8.0 (compatible spaCy >=3.8.0,<3.9.0,
MIT licence, 12 MB). Research date: 2026-11-30. spaCy runs at build time only in this project.

## What spaCy does best here
A trained pipeline that gives grammar and entities for each sentence, so we can say *what* a review is
about, not only whether it is positive.

Installed pipeline (measured): `tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner`.
The package also ships a `senter` component that is not in the default pipeline.

Published model scores (on its own evaluation data, **not** on these reviews):

| Metric | Score |
| --- | --- |
| POS tag accuracy | 97.29 |
| Dependency UAS / LAS | 91.77 / 89.92 |
| Entity F1 | 84.33 |
| Sentence F1 | 90.68 |

Training sources listed: OntoNotes 5, ClearNLP dependency conversion, WordNet 3.0. The model has no word
vectors, so do not rely on `.similarity()`.

## Loading
- `spacy.load("en_core_web_sm")`; `exclude=[...]` skips components, `disable=[...]` loads them switched off.
- `spacy.explain(label)` returns a short description (or `None`); use it for the `meaning` field.
- `nlp.pipe(texts)` is the usual batch call (its API page was not opened for this note).

## Named entities
```python
for ent in doc.ents:
    ent.text, ent.label_, ent.start_char, ent.end_char
```
- 18 labels, including PERSON, ORG, GPE, PRODUCT, MONEY, DATE, TIME, CARDINAL, WORK_OF_ART.
- The docs warn that statistical models depend on their training examples and may need tuning.
- Measured: "I bought this Motorola phone from Amazon in two days for $20." gives Motorola ORG, Amazon ORG,
  "two days" DATE, "20" MONEY (the `$` is outside the span).

## EntityRuler
```python
ruler = nlp.add_pipe("entity_ruler", before="ner")
ruler.add_patterns([{"label": "ORG", "pattern": "Apple"},
                    {"label": "GPE", "pattern": [{"LOWER": "san"}, {"LOWER": "francisco"}]}])
```
- Phrase patterns are strings (exact match); token patterns are lists of one dict per token.
- Before `ner`: the model respects the ruler's spans and predicts around them.
- After `ner`: the ruler adds only non-overlapping spans, unless `overwrite_ents=True`.
- `phrase_matcher_attr` changes which token attribute phrase patterns match on.
- Inspect real model output before adding patterns, and report the pattern count (`ruler_patterns`).

## Noun chunks (aspects)
- `doc.noun_chunks` yields flat base noun phrases; needs the dependency parse.
- `chunk.root`, `chunk.root.dep_`, `chunk.root.head` show how the phrase attaches.
- Measured: "I bought this Motorola phone..." yields `I`, `this Motorola phone`, `Amazon`, `two days`.
  Filter pronouns and strip determiners before counting.

## Lemmas
- `token.lemma_` gives the base form; the rule lemmatizer depends on POS tags from earlier components.
- Use lemmas to merge "batteries" and "battery" in aspect counts.

## Dependency parsing
- `token.dep_` is the arc label, `token.head` the parent, `token.children` the dependents.
- Also `lefts`, `rights`, `subtree`. Every token has one head; the root points to itself.
- Aspect-opinion patterns (see skill `spacy-aspects`):
  - `amod`: "Great service" -> `Great` amod of `service` (measured).
  - `nsubj` + `acomp`: "The battery life is not very good." -> `life` nsubj of `is`, `good` acomp of `is`,
    `not` neg of `is`, `very` advmod of `good` (measured).
  - `conj`: in "Great service and friendly staff", `staff` is conj of `service` (measured).
- Note that `neg` attaches to the verb, not the adjective: look at the head's children to keep negation.

## Known limits to report
- Short, informal, lower-case or misspelled sentences are likely to parse and tag worse (inferred).
- "Aspect" is our heuristic, not a spaCy feature; it misses implicit aspects such as "Waste of money".
- Sentiment of opinion phrases comes from VADER, so label that panel "spaCy + NLTK".
- spaCy is not on the Pyodide package list, so there is no live browser spaCy analysis here.

## Sources
- https://spacy.io/usage/linguistic-features
- https://spacy.io/usage/rule-based-matching#entityruler
- https://spacy.io/api/top-level
- https://spacy.io/models/en
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://pypi.org/pypi/spacy/3.8.18/json
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
