# Entities and the EntityRuler

- `doc.ents` holds `Span` objects with `label_`; character offsets are `start_char` and `end_char`. `spacy.explain(label)` describes a label.
- `nlp.add_pipe("entity_ruler", before="ner")`: the recognizer respects the ruler's spans and predicts around them. After `ner`, the ruler only adds non-overlapping spans unless `overwrite_ents=True`.
- Patterns are `{"label", "pattern"}` with a string (phrase) or a list of token dicts; an optional `id` appears as `ent_id_`. We use `id="domain"` to tell ruler spans from model spans, and `LOWER` to ignore case.
- Overlaps: the longer match wins, then the earlier one.

## Measured here (3,000 sentences, en_core_web_sm 3.8.0)
- The ruler produced 172 spans. Compared with the unmodified model, 97 had no span at the same offsets and 30 had the same offsets with a different label. This counts differences, not accuracy.
- Seen model mistakes: "Palm" (hearts of palm) as ORG, "Halibut" as NORP, "Waiter" as PERSON.
- Our filter drops model names made only of stop words or VADER words, and shouted words longer than 3 letters.

## Sources
- https://spacy.io/usage/rule-based-matching
- https://spacy.io/api/entityruler
- https://spacy.io/usage/linguistic-features
