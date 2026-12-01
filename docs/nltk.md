# NLTK in ReviewLens

Pinned: `nltk==3.10.4` (requires Python >= 3.10; classifiers list 3.10 to 3.14). Research date: 2026-11-30.
The nltk.org API pages read for this note are labelled 3.9.2, so signatures are from 3.9.2, not 3.10.4.

## What NLTK does best here
Transparent, rule-based and count-based analysis that a student can explain line by line, and that also
runs in the browser. Data packages needed (see `pipeline/build.py`): `punkt_tab`, `stopwords`, `vader_lexicon`.

## Tokenizing
- `sent_tokenize(text, language="english")` splits sentences with the Punkt tokenizer.
- `word_tokenize(text)` uses an improved Treebank tokenizer plus Punkt; it needs the Punkt models.
- Measured locally (3.10.4): `"I don't think it isn't great... can't!"` becomes
  `I, do, n't, think, it, is, n't, great, ..., ca, n't, !`.
- So negation appears as the token `n't`. Decide explicitly how to count it, and filter punctuation.

## Stopwords
- `stopwords.words("english")`: 198 entries in the installed data (measured).
- The list includes `no`, `not`, `nor`, `but`, `very`, `too`, `isn't`, `wasn't`, `don't`.
- Removing all of them turns "not good" into "good". Keep negations where meaning matters (bigrams).
- Never remove stopwords before VADER: it uses negators, boosters and "but".

## VADER sentiment
- `SentimentIntensityAnalyzer().polarity_scores(text)` returns `neg`, `neu`, `pos`, `compound`.
- `compound` is the summed valence normalised to -1..1 (`alpha=15`), rounded to 4 places; the other three to 3.
- Author thresholds: positive >= 0.05, negative <= -0.05, neutral in between (same as `docs/contract.md`).
- `pos`/`neu`/`neg` are proportions of the text, not probabilities.
- Rules in the source: negation (`N_SCALAR = -0.74`), boosters (+/-0.293), ALL CAPS in mixed-case text
  (0.733), up to four `!` (0.292 each), `?` emphasis, and "but" (before x0.5, after x1.5).
- Lexicon: `sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt` (read from inside the zip);
  7,502 entries in the installed copy (measured).
- Designed for social media text (Hutto and Gilbert, ICWSM 2014). Reviews are a different domain.

Measured examples (3.10.4):

| Text | compound | Comment |
| --- | --- | --- |
| The food was good. | 0.4404 | |
| The food was not good. | -0.3412 | negation handled |
| The food was GOOD!!! | 0.6714 | emphasis |
| I would not go back. | 0.0 | clearly negative, scored neutral: a real miss |

## FreqDist
- Subclass of `Counter`. `most_common(n)`, `N()` total tokens, `B()` distinct tokens, `freq(w)`, `hapaxes()`.
- The docs do not state tie order in `most_common`. For deterministic output (contract), sort by
  `(-count, term)` yourself.

## Collocations
```python
from nltk.collocations import BigramCollocationFinder, BigramAssocMeasures
finder = BigramCollocationFinder.from_words(tokens)
finder.apply_freq_filter(3)
finder.apply_word_filter(lambda w: len(w) < 3 or w in ignored)
scored = finder.score_ngrams(BigramAssocMeasures().likelihood_ratio)
```
- Raw PMI favours rare pairs, so always apply a frequency filter; likelihood ratio is the other common choice.
- (Inferred) `from_words` over one concatenated list creates pairs across sentence boundaries. Build per
  sentence (`from_documents`, not covered by the howto page read) or accept and note it.

## NLTK 3.10 security changes (matters for the build)
The ChangeLog says the stricter `nltk.pathsec` policy is enforced by default:
- Data is read and written only inside directories in `nltk.data.path`; path escapes are refused.
- A data root that another account can write to is skipped with a warning.
- Proxied downloads are refused unless `NLTK_ALLOW_PROXIED_URLOPEN=1`.
- Downloaded archives are private to the installing account (0600).
`build.py` inserts `.nltk_data` into the path first, which matches the first rule. Behaviour on Netlify's
Linux machine is unverified. Per-version assignment of these entries was not checked.

## Browser difference
The Pyodide 314.0.8 package list ships **nltk 3.9.4**, not 3.10.4. Test that live results match build results.

## Sources
- https://www.nltk.org/api/nltk.tokenize.html
- https://www.nltk.org/api/nltk.sentiment.vader.html
- https://www.nltk.org/_modules/nltk/sentiment/vader.html
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/howto/collocations.html
- https://www.nltk.org/data.html
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
- https://raw.githubusercontent.com/nltk/nltk/develop/ChangeLog
- https://pypi.org/pypi/nltk/3.10.4/json
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
