# Test targets from research

## Data
- 3,000 rows, 500 positive and 500 negative per source.
- Extra duplicate copies within a file (case-insensitive): Amazon 13, IMDb 3, Yelp 4.
- Two IMDb rows hold unusual line separators: a `splitlines()` loader gives wrong counts.

## Sentiment
- Thresholds: compound >= 0.05 positive, <= -0.05 negative, else neutral. Test the exact boundaries.
- Neutral counts as wrong; baseline accuracy is 0.5.
- Cross-check tp + fp + tn + fn + neutral_pos + neutral_neg = 3000.
- Probes measured on NLTK 3.10.4: "The food was good." 0.4404; "The food was not good." -0.3412;
  "I would not go back." 0.0.

## Live (browser) analysis
- Pyodide 314.0.8 lists NLTK 3.9.4; the build uses 3.10.4. Run the same sentences in both and compare.
- Test empty text, negations (`n't` tokens), emoji or non-ASCII text, long input, load failure (offline),
  and repeat clicks while loading.

## spaCy
- Published entity F1 is 84.33 on the model's own evaluation data. Never present it as accuracy on reviews.
- Check entity offsets: `text[start:end] == entity text`.
- Check that negation survives in opinion phrases ("not very good").

## Determinism
Build twice and compare the JSON files. Sort ties explicitly.

## Sources
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- Local: `docs/contract.md`, `data/reviews/` (counts measured)
