# Tokenizers, data packages, FreqDist and collocations

## Tokenizing and data
- `sent_tokenize` uses Punkt. `word_tokenize` applies Punkt sentence splitting, then an improved Treebank
  tokenizer; `preserve_line=True` skips the sentence split.
- This project needs `punkt_tab`, `stopwords` and `vader_lexicon`.
- `nltk.data.path` is the list of directories searched in order. `find()` can also read a resource from inside
  a zip (`p` is retried as `p.zip/p`).

## What we observed (NLTK 3.10.4, this repo)
- `wasn't` becomes `was` + `n't`; `can't` becomes `ca` + `n't`; `cannot` becomes `can` + `not`.
- `dont` and `isnt` stay whole. A curly apostrophe splits `don't` into three tokens, so normalize it first.
- `Good.Bad` stays one token.
- The English stopword list contains `not`, `no` and `nor`. We remove them from the stopword set (and keep
  `never`) so negations stay visible, and map `n't` to `not`.

## Frequencies and collocations
- `FreqDist` subclasses `Counter`. Order of tied counts in `most_common` follows insertion, so we sort ties
  alphabetically ourselves.
- `BigramCollocationFinder`: `apply_freq_filter(n)` drops rare pairs, which can otherwise rank high on
  association scores; `apply_word_filter` drops pairs by word. Measures include `pmi` and `likelihood_ratio`.
- Our choice: `from_documents` (pairs stay inside one review), minimum count 3, likelihood ratio. Filter after
  building, with punctuation and stopwords still in the stream, so pairs are truly adjacent.

## Sources
- https://www.nltk.org/api/nltk.tokenize.html
- https://www.nltk.org/api/nltk.tokenize.punkt.html
- https://www.nltk.org/data.html
- https://www.nltk.org/api/nltk.data.html
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/howto/collocations.html
