# Noun chunks and the dependency parse

- `Doc.noun_chunks` yields base noun phrases: no nested noun phrases, coordination, prepositional phrases or relative clauses. It needs a dependency parse and language support.
- Each chunk has a `root` token (the head noun) with `dep_` and `head`.
- Every token has one head; `dep_` names the relation. Walk with `children`, `lefts`, `rights`, `subtree`.

## How we pair aspects with opinions (our design, not a spaCy feature)
1. `amod` child of the noun ("great phone").
2. Noun is `nsubj` and its head has an `acomp` ("food was not good").
3. Head is a verb in the VADER lexicon and the noun is its `dobj`, or the subject of an intransitive verb.
- Negators (`neg`, `det` "no") join the opinion phrase; "not only/just" does not count; negated subjectless verbs ("Don't waste your money") are skipped.
- Phrases are scored with NLTK VADER, so label results "spaCy + NLTK".
- Observed failures: "sound quality" gives quality/sound; "couldn't have been simpler" scores as a negation; "Waiter was a jerk" is missed.
- Unverified: relation labels (`amod`, `acomp`, `neg`) were confirmed from the model's output here, not from a label reference page.

## Sources
- https://spacy.io/usage/linguistic-features
- https://spacy.io/api/doc
