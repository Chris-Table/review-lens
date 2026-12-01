"""Live NLTK analysis of one piece of text. Runs in CPython and in Pyodide.

Needs only nltk, the standard library and the punkt_tab, stopwords and vader_lexicon data.
Output schema: docs/contract.md.
"""
import re
from collections import Counter
from functools import lru_cache

from nltk.corpus import stopwords
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.tokenize import sent_tokenize, word_tokenize

TOP_WORDS = 15
TOP_BIGRAMS = 10

# These are in NLTK's English stopword list (or act like it) but flip meaning, so they stay.
NEGATIONS = frozenset({"not", "no", "nor", "never"})
# Contractions typed without an apostrophe, which the tokenizer leaves whole.
BARE_NEGATIONS = frozenset(
    "aint arent cant couldnt didnt doesnt dont hadnt hasnt havent isnt shouldnt wasnt werent wont wouldnt".split()
)
# Filler that NLTK's list misses, plus halves of "gonna", "wanna" and "gotta".
EXTRA_STOPWORDS = frozenset("also could would us one even ever really gon na wan ta got get".split())
# Curly apostrophes and the Windows-1252 control characters found in some review files.
CHARACTERS = str.maketrans(
    {"’": "'", "‘": "'", "\x92": "'", "\x85": "...", "\x96": " - ", "\x97": " - "}
)
WORD = re.compile(r"[^\W\d_]+(?:['-][^\W\d_]+)*")


@lru_cache(maxsize=None)
def analyzer():
    return SentimentIntensityAnalyzer()


@lru_cache(maxsize=None)
def stop_set():
    return (frozenset(stopwords.words("english")) | EXTRA_STOPWORDS) - NEGATIONS


def clean_text(text):
    return text.translate(CHARACTERS)


def label_for(compound):
    if compound >= 0.05:
        return "positive"
    if compound <= -0.05:
        return "negative"
    return "neutral"


def normalize_tokens(tokens):
    """Lowercase, turn n't into "not", and split tokens glued by periods or slashes.

    Punctuation stays in the stream so that bigrams never jump across it.
    """
    terms = []
    for index, token in enumerate(tokens):
        lower = token.lower()
        following = tokens[index + 1].lower() if index + 1 < len(tokens) else ""
        if lower == "n't" or lower in BARE_NEGATIONS:
            terms.append("not")
        elif following == "n't" and lower in ("ca", "wo", "sha"):
            terms.append({"ca": "can", "wo": "will", "sha": "shall"}[lower])
        else:
            for piece in re.split(r"(\.+|/)", lower):
                if piece:
                    terms.append(piece.strip("'-") or piece)
    return terms


def is_content(term):
    """True for a real word that is not a stopword. Negations count as content."""
    return (
        term is not None
        and len(term) > 1
        and term not in stop_set()
        and WORD.fullmatch(term) is not None
    )


def ranked(counts, limit):
    """Highest count first, ties alphabetical, so output is deterministic."""
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:limit]


def analyze_text(text: str) -> dict:
    text = clean_text(text or "").strip()
    tokens, filtered, sentences = [], [], []
    words, bigrams = Counter(), Counter()
    for sentence in sent_tokenize(text) if text else []:
        scores = analyzer().polarity_scores(sentence)
        sentences.append(
            {
                "text": sentence,
                "compound": round(scores["compound"], 4),
                "pos": round(scores["pos"], 4),
                "neu": round(scores["neu"], 4),
                "neg": round(scores["neg"], 4),
                "label": label_for(scores["compound"]),
            }
        )
        found = word_tokenize(sentence, preserve_line=True)
        tokens.extend(found)
        terms = normalize_tokens(found)
        content = [term for term in terms if is_content(term)]
        filtered.extend(content)
        words.update(content)
        bigrams.update(
            f"{first} {second}"
            for first, second in zip(terms, terms[1:])
            if is_content(first) and is_content(second)
        )
    compound = round(analyzer().polarity_scores(text)["compound"], 4) if text else 0.0
    return {
        "tokens": tokens,
        "filtered_tokens": filtered,
        "sentences": sentences,
        "overall": {"compound": compound, "label": label_for(compound)},
        "top_words": [{"term": term, "count": count} for term, count in ranked(words, TOP_WORDS)],
        "bigrams": [{"phrase": phrase, "count": count} for phrase, count in ranked(bigrams, TOP_BIGRAMS)],
    }
