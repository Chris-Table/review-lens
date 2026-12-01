# spaCy pipeline and en_core_web_sm

- Calling `nlp(text)` tokenizes into a `Doc`, then runs each component in order. The tokenizer is not listed in `nlp.pipe_names`.
- For many texts use `nlp.pipe(texts)`; it batches and yields `Doc` objects.
- Components can be disabled or excluded; `add_pipe(..., before="ner")` controls order.
- `en_core_web_sm` 3.8.0 (release page): tok2vec, tagger, parser, senter, attribute_ruler, lemmatizer, ner. MIT license, no word vectors. Sources: OntoNotes 5, ClearNLP dependency conversion, WordNet 3.0.
- Published scores: NER F 84.33, dependency LAS 89.92 (UAS 91.77), tag accuracy 97.29. These are the model's own evaluation, NOT a measurement on our reviews.
- The installed model (checked locally) enables tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner.

## Sources
- https://spacy.io/usage/processing-pipelines
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
