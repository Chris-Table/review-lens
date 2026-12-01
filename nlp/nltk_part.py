"""Corpus-level NLTK analysis: VADER and its evaluation, frequencies, collocations.

Output schema: docs/contract.md (written to site/data/nltk.json by pipeline/build.py).
"""
import math
from collections import Counter

import nltk
from nltk.collocations import BigramCollocationFinder
from nltk.metrics import BigramAssocMeasures
from nltk.tokenize import word_tokenize

from nlp.live_nltk import analyzer, clean_text, is_content, label_for, normalize_tokens, ranked

SOURCE_NAMES = ("amazon", "imdb", "yelp")
TOP_WORDS = 20
TOP_COLLOCATIONS = 15
TOP_DISTINCTIVE = 15
MIN_COLLOCATION_COUNT = 3
MIN_DISTINCTIVE_COUNT = 5
MIN_DISTINCTIVE_RATIO = 2.0
ERRORS_PER_SOURCE = 8

METHOD = (
    "VADER compound score of each whole sentence: >= 0.05 positive, <= -0.05 negative, otherwise neutral. "
    "Every label is positive or negative, so a neutral prediction counts as wrong in accuracy. "
    "Precision, recall and F1 are for the positive class; a positive sentence predicted neutral counts "
    "against recall. Baseline: always predicting one class."
)


def _ratio(part, whole):
    return round(part / whole, 4) if whole else 0.0


def _prepare(review):
    text = clean_text(review["text"])
    tokens = word_tokenize(text)
    terms = normalize_tokens(tokens)
    compound = round(analyzer().polarity_scores(text)["compound"], 4)
    return {
        **review,
        "tokens": tokens,
        "terms": terms,
        "content": [term for term in terms if is_content(term)],
        "compound": compound,
        "predicted": label_for(compound),
    }


def _confusion(rows):
    cells = Counter((row["label"], row["predicted"]) for row in rows)
    return {
        "tp": cells[1, "positive"],
        "fp": cells[0, "positive"],
        "tn": cells[0, "negative"],
        "fn": cells[1, "negative"],
        "neutral_pos": cells[1, "neutral"],
        "neutral_neg": cells[0, "neutral"],
    }


def _metrics(rows):
    c = _confusion(rows)
    positives = sum(row["label"] for row in rows)
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    recall = c["tp"] / positives if positives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "accuracy": _ratio(c["tp"] + c["tn"], len(rows)),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "neutral_rate": _ratio(c["neutral_pos"] + c["neutral_neg"], len(rows)),
        "baseline_accuracy": _ratio(max(positives, len(rows) - positives), len(rows)),
    }


def _errors(rows):
    """Per source: the most confident wrong-sign mistakes of each kind, then neutral misses of each label."""
    picked = []
    for source in SOURCE_NAMES:
        own = [row for row in rows if row["source"] == source]
        false_pos = sorted(
            (r for r in own if r["label"] == 0 and r["predicted"] == "positive"),
            key=lambda r: (-r["compound"], r["id"]),
        )
        false_neg = sorted(
            (r for r in own if r["label"] == 1 and r["predicted"] == "negative"),
            key=lambda r: (r["compound"], r["id"]),
        )
        neutral_pos = [r for r in own if r["label"] == 1 and r["predicted"] == "neutral"]
        neutral_neg = [r for r in own if r["label"] == 0 and r["predicted"] == "neutral"]
        chosen = false_pos[:3] + false_neg[:3] + neutral_pos[:1] + neutral_neg[:1]
        # If one kind ran short, fill the remaining slots with other mistakes.
        spare = false_pos[3:] + false_neg[3:] + neutral_neg[1:] + neutral_pos[1:]
        chosen += spare[: ERRORS_PER_SOURCE - len(chosen)]
        picked.extend(
            {"source": r["source"], "text": r["text"], "label": r["label"], "compound": r["compound"]}
            for r in chosen
        )
    return picked


def _top_words(rows):
    counts = Counter(term for row in rows for term in row["content"])
    return [{"term": term, "count": count} for term, count in ranked(counts, TOP_WORDS)]


def _collocations(rows):
    """Adjacent word pairs inside one review, ranked by Dunning's log-likelihood ratio."""
    finder = BigramCollocationFinder.from_documents([row["terms"] for row in rows])
    finder.apply_freq_filter(MIN_COLLOCATION_COUNT)
    # Padding between documents is None, which is_content rejects. "not not"-style repeats are noise.
    finder.apply_word_filter(lambda word: not is_content(word))
    finder.apply_ngram_filter(lambda first, second: first == second)
    scored = finder.score_ngrams(BigramAssocMeasures.likelihood_ratio)
    scored.sort(key=lambda item: (-round(item[1], 4), item[0]))
    return [
        {"phrase": " ".join(pair), "count": finder.ngram_fd[pair], "score": round(score, 4)}
        for pair, score in scored[:TOP_COLLOCATIONS]
    ]


def _log_likelihood(a, b, total_a, total_b):
    """Dunning's G2 for one word seen a times in one class and b times in the other."""
    expected_a = total_a * (a + b) / (total_a + total_b)
    expected_b = total_b * (a + b) / (total_a + total_b)
    return 2 * sum(seen * math.log(seen / expected) for seen, expected in ((a, expected_a), (b, expected_b)) if seen)


def _distinctive(rows):
    """Words at least twice as frequent (add-one smoothed) in one labelled class, ranked by G2."""
    counts = {label: Counter(t for r in rows if r["label"] == label for t in r["content"]) for label in (0, 1)}
    totals = {label: sum(counts[label].values()) for label in (0, 1)}
    result = {}
    for name, label in (("positive", 1), ("negative", 0)):
        scored = []
        for term, count in counts[label].items():
            other = counts[1 - label][term]
            ratio = ((count + 1) / (totals[label] + 1)) / ((other + 1) / (totals[1 - label] + 1))
            if count >= MIN_DISTINCTIVE_COUNT and ratio >= MIN_DISTINCTIVE_RATIO:
                scored.append((-_log_likelihood(count, other, totals[label], totals[1 - label]), term, count))
        result[name] = [{"term": term, "count": count} for _, term, count in sorted(scored)[:TOP_DISTINCTIVE]]
    return result


def analyze_reviews(reviews) -> dict:
    rows = [_prepare(review) for review in reviews]
    groups = {"all": rows}
    groups.update({source: [r for r in rows if r["source"] == source] for source in SOURCE_NAMES})

    by_source = []
    for source in SOURCE_NAMES:
        own = groups[source]
        predicted = Counter(row["predicted"] for row in own)
        by_source.append(
            {
                "source": source,
                "reviews": len(own),
                "positive": predicted["positive"],
                "neutral": predicted["neutral"],
                "negative": predicted["negative"],
                "mean_compound": _ratio(sum(row["compound"] for row in own), len(own)),
            }
        )

    return {
        "library": "NLTK",
        "version": nltk.__version__,
        "overall": {
            "reviews": len(rows),
            "tokens": sum(len(row["tokens"]) for row in rows),
            "vocabulary": len({token.lower() for row in rows for token in row["tokens"]}),
        },
        "sentiment": {
            "by_source": by_source,
            "evaluation": {
                "method": METHOD,
                "overall": _metrics(rows),
                "by_source": [{**_metrics(groups[source]), "source": source} for source in SOURCE_NAMES],
                "confusion": _confusion(rows),
            },
            "errors": _errors(rows),
        },
        "top_words": {name: _top_words(group) for name, group in groups.items()},
        "collocations": {name: _collocations(group) for name, group in groups.items()},
        "distinctive_words": _distinctive(rows),
    }
