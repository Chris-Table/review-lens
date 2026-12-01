# VADER

## How it scores
- Rule and lexicon based (Hutto and Gilbert, ICWSM 2014), designed for social media text.
- `compound` = s / sqrt(s^2 + 15), between -1 and 1. Common thresholds: >= 0.05 positive, <= -0.05 negative,
  otherwise neutral.
- A negation in the three preceding tokens multiplies a word's valence by -0.74.
- With "but", sentiment before it is halved and after it is multiplied by 1.5.
- Exclamation marks add emphasis (up to four).
- NLTK loads the lexicon from `sentiment/vader_lexicon.zip`.

## Measured here (3,000 UCI sentences, NLTK 3.10.4)
- Accuracy 0.6673 (neutral counts as wrong), precision 0.8212, recall 0.7993, F1 0.8101, neutral rate 0.2233,
  baseline 0.5.
- Accuracy by source: Amazon 0.676, IMDb 0.688, Yelp 0.638.
- Confusion: tp 1199, fp 261, tn 803, fn 67, neutral positive 234, neutral negative 436.
- On the 2,330 non-neutral predictions, 2,002 match the label. This is not comparable to the accuracy above.
- 998 mistakes: 670 neutral (610 of them have no token in the lexicon) and 328 wrong sign.
- Negative sentences are much harder: 803 of 1,500 found, against 1,199 of 1,500 positive ones.

## Typical failures (real sentences)
- Slang and idiom read literally: "Omelets are to die for!" scored negative.
- Negating a word does not always help: "I had absolutely no problem with this headset..." scored negative.
- Expectation and comparison: "...I expect it to work far better..." (a complaint) scored positive.
- Sarcasm: "Best of luck to the rude and non-customer service focused new management." scored positive.
- Factual complaints with no lexicon word: "I have to jiggle the plug..." scored neutral.

## Sources
- https://www.nltk.org/_modules/nltk/sentiment/vader.html
- https://github.com/cjhutto/vaderSentiment

The measured numbers come from running `nlp/nltk_part.py` on `data/reviews/` (origin in `data/reviews/SOURCE.md`).
