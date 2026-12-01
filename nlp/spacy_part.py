"""spaCy analysis of the review sentences: entities, aspects, noun chunks and parse examples.

Opinion phrases found through the dependency parse are scored with NLTK VADER ("spaCy + NLTK").
Output follows the spaCy schema in docs/contract.md.
"""
from collections import Counter, defaultdict
from functools import lru_cache

import spacy
from nltk.corpus import stopwords
from nltk.sentiment.vader import SentimentIntensityAnalyzer

MODEL = "en_core_web_sm"
SOURCE_NAMES = ("amazon", "imdb", "yelp")
SOURCES = ("all",) + SOURCE_NAMES

# Domain terms for the EntityRuler. It runs before `ner`, so these spans win over the model.
# Matching ignores case. Words with a common everyday meaning (palm, sprint, apple) are left out.
DOMAIN_TERMS = {
    "ORG": ["motorola", "samsung", "nokia", "jabra", "plantronics", "logitech", "verizon", "cingular",
            "t-mobile", "sony ericsson", "amazon", "netflix"],
    "PRODUCT": ["iphone", "ipod", "blackberry", "razr", "treo", "kindle fire"],
    "TECH": ["bluetooth"],
    "FOOD": ["pho", "sushi", "pizza", "tacos", "burrito", "burritos", "bruschetta", "gyro", "gyros",
             "tiramisu", "ramen", "pad thai", "creme brulee", "bloody mary"],
    "GPE": ["vegas", "las vegas"],
    "PERSON": ["hitchcock"],
}
CUSTOM_LABELS = {
    "TECH": "Technology or standard (added by EntityRuler)",
    "FOOD": "Dish or drink (added by EntityRuler)",
}
# Numbers, dates and amounts are counted by label but kept out of the "top entities" lists.
NUMERIC_LABELS = {"CARDINAL", "ORDINAL", "QUANTITY", "PERCENT", "MONEY", "DATE", "TIME"}

GENERIC_NOUNS = {"thing", "lot", "one", "way", "bit", "kind", "sort", "type", "couple", "rest", "stuff",
                 "something", "anything", "everything", "nothing", "someone", "anyone", "everyone"}
# Generic on their own, but meaningful inside a compound ("talk time").
GENERIC_ALONE = {"time", "piece"}
# Adjectives that only count, order or point at a noun.
NON_OPINION = {"other", "same", "first", "second", "third", "last", "next", "more", "most", "many", "much",
               "few", "several", "own", "such", "whole", "only", "entire", "certain", "another", "previous",
               "past", "main", "overall", "couple", "additional", "single", "different"}
NON_OPINION_VERBS = {"want", "please", "share", "play", "pay", "number", "care", "create"}
NEGATORS = {"not", "n't", "never", "no", "hardly", "nothing"}
# A head noun that VADER already rates this strongly is an opinion ("disappointment"), not an aspect.
OPINION_NOUN_VALENCE = 1.6


@lru_cache(maxsize=1)
def vader():
    return SentimentIntensityAnalyzer()


def ruler_patterns():
    return [{"label": label, "id": "domain",
             "pattern": [{"LOWER": part} for part in _split(term)]}
            for label, terms in DOMAIN_TERMS.items() for term in terms]


def _split(term):
    """Split a term the way spaCy tokenizes it (hyphens are separate tokens)."""
    return term.replace("-", " - ").split()


@lru_cache(maxsize=1)
def load_nlp():
    nlp = spacy.load(MODEL)
    ruler = nlp.add_pipe("entity_ruler", before="ner")
    ruler.add_patterns(ruler_patterns())
    return nlp


@lru_cache(maxsize=1)
def common_words():
    return frozenset(stopwords.words("english"))


def keep_entity(ent):
    """Drop model "names" made only of stop words, sentiment words and numbers ("WOW", "BAD")."""
    if ent.ent_id_ == "domain" or ent.label_ in NUMERIC_LABELS:
        return True
    words = [t.lower_ for t in ent if t.is_alpha]
    # Shouted words ("MOVIE", "FLAVOR") look like names to the model; short acronyms ("HBO") are kept.
    if ent.text.isupper() and any(len(w) > 3 for w in words):
        return False
    return any(w not in common_words() and w not in vader().lexicon for w in words)


def entities(doc):
    return [e for e in doc.ents if keep_entity(e)]


# ---------------------------------------------------------------- aspects

def normalize_word(token):
    return (token.lemma_ or token.text).lower()


def aspect_name(noun):
    """Lemma of the head noun plus any noun compounds ("battery life"). Empty string if not an aspect."""
    if noun.pos_ not in ("NOUN", "PROPN"):
        return ""
    head = normalize_word(noun)
    if (len(head) < 2 or not any(c.isalpha() for c in head) or head in GENERIC_NOUNS
            or head in common_words() or abs(vader().lexicon.get(head, 0.0)) >= OPINION_NOUN_VALENCE):
        return ""
    parts = [normalize_word(c) for c in noun.lefts
             if c.dep_ == "compound" and c.pos_ in ("NOUN", "PROPN") and c.is_alpha
             and c.lower_ not in vader().lexicon and c.lower_ not in common_words()]
    if head in GENERIC_ALONE and not parts:
        return ""
    return " ".join(parts + [head])


def negators(*tokens):
    return [c for t in tokens if t is not None for c in t.children
            if c.lower_ in NEGATORS and c.dep_ in ("neg", "det", "advmod", "preconj")
            # "not only great" and "not just good" are praise, not negation.
            and not (c.i + 1 < len(c.doc) and c.doc[c.i + 1].lower_ in ("only", "just"))]


def is_opinion_adjective(token):
    word = token.lower_
    if word in NON_OPINION or normalize_word(token) in NON_OPINION or not any(c.isalpha() for c in word):
        return False
    # "hands free": the adjective belongs to a compound, not to the noun being reviewed.
    if any(c.dep_ in ("npadvmod", "compound") for c in token.children):
        return False
    # The small model often tags capitalised "Great" as PROPN, so VADER words are accepted too.
    return token.pos_ == "ADJ" or word in vader().lexicon


def phrase(word, negations):
    """Opinion phrase: negators, the word's adverbs and the word, in sentence order."""
    adverbs = [c for c in word.children if c.dep_ == "advmod" and c.i < word.i]
    tokens = sorted({t.i: t for t in [*negations, *adverbs, word]}.values(), key=lambda t: t.i)
    return " ".join("not" if t.lower_ == "n't" else t.lower_ for t in tokens)


def score_phrase(text):
    # VADER does not treat a bare "no" as a negation in every position, so score it as "not".
    words = ["not" if w in ("no", "hardly") else w for w in text.split()]
    return round(vader().polarity_scores(" ".join(words))["compound"], 4)


def opinion_pairs(doc):
    """Yield (noun, opinion word, negator tokens) from the dependency parse."""
    for noun in (chunk.root for chunk in doc.noun_chunks):
        head = noun.head
        # 1. Attributive adjective: "great phone", "not a good place".
        outer = head if noun.dep_ in ("attr", "dobj") else None
        for child in noun.children:
            if child.dep_ == "amod":
                for adj in (child, *child.conjuncts):
                    if is_opinion_adjective(adj):
                        yield noun, adj, negators(adj, child, noun, outer)
        subjects = noun.dep_ in ("nsubj", "nsubjpass")
        if subjects:
            # 2. Predicate adjective: "the food was not good".
            for comp in head.children:
                if comp.dep_ == "acomp":
                    for adj in (comp, *comp.conjuncts):
                        if is_opinion_adjective(adj):
                            yield noun, adj, negators(head, comp, adj, noun)
        # 3. Opinion verb: "I don't like the case", "the service sucks".
        if head.pos_ == "VERB" and head.lower_ in vader().lexicon and normalize_word(head) not in NON_OPINION_VERBS:
            intransitive = not any(c.dep_ in ("dobj", "ccomp", "xcomp", "acomp") for c in head.children)
            if noun.dep_ == "dobj" or (noun.dep_ == "nsubj" and intransitive):
                negations = negators(head, noun)
                # "Don't waste your money" is advice to the reader, so flipping the verb would mislead.
                advice = negations and not any(c.dep_ in ("nsubj", "nsubjpass") for c in head.children)
                if not advice:
                    yield noun, head, negations


def aspects(doc):
    found, seen = [], set()
    for noun, word, negations in opinion_pairs(doc):
        name = aspect_name(noun)
        if not name or word.i == noun.i:
            continue
        text = phrase(word, negations)
        if (name, text) not in seen:
            seen.add((name, text))
            found.append({"aspect": name, "opinion": text, "score": score_phrase(text)})
    return found


def chunk_term(chunk):
    """Noun chunk without determiners, pronouns and numbers, with the head noun lemmatised."""
    root = chunk.root
    head = normalize_word(root)
    if root.pos_ not in ("NOUN", "PROPN") or head in GENERIC_NOUNS or head in common_words() or len(head) < 2:
        return ""
    words = [head if t.i == root.i else t.lower_ for t in chunk
             if t.i == root.i or (t.pos_ not in ("DET", "PRON", "PUNCT", "NUM", "SPACE", "SYM", "CCONJ", "ADV")
                                  and t.lower_ not in common_words() and any(c.isalnum() for c in t.text))]
    return " ".join(words)


# ---------------------------------------------------------------- summaries

def ranked(counter, limit):
    return sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:limit]


def entity_summary(parsed):
    labels = Counter()
    top = {s: Counter() for s in SOURCES}
    forms = defaultdict(Counter)
    for review, doc, _ in parsed:
        for ent in entities(doc):
            labels[ent.label_] += 1
            if ent.label_ in NUMERIC_LABELS:
                continue
            key = (ent.text.lower(), ent.label_)
            forms[key][ent.text] += 1
            for source in ("all", review["source"]):
                top[source][key] += 1
    return {
        "labels": [{"label": label, "count": count,
                    "meaning": CUSTOM_LABELS.get(label) or spacy.explain(label) or label}
                   for label, count in ranked(labels, None)],
        "top": {s: [{"text": ranked(forms[key], 1)[0][0], "label": key[1], "count": count}
                    for key, count in ranked(top[s], 20)] for s in SOURCES},
    }


def polarity(score):
    return "positive" if score >= 0.05 else "negative" if score <= -0.05 else "neutral"


def pick_examples(mentions):
    """Up to 3 different sentences, covering different polarities first, shortest first."""
    ordered = sorted(mentions, key=lambda m: (len(m[1]["text"]), m[1]["id"], m[0]["opinion"]))
    chosen, used = [], set()
    for wanted in ("positive", "negative", "neutral", None, None, None):
        for found, review in ordered:
            if review["id"] not in used and wanted in (None, polarity(found["score"])):
                used.add(review["id"])
                chosen.append({"text": review["text"], "opinion": found["opinion"],
                               "score": found["score"], "source": review["source"]})
                break
        if len(chosen) == 3:
            break
    return chosen


def aspect_summary(parsed):
    grouped = {s: defaultdict(list) for s in SOURCES}
    for review, _, found in parsed:
        for item in found:
            for source in ("all", review["source"]):
                grouped[source][item["aspect"]].append((item, review))
    result = {}
    for source in SOURCES:
        rows = []
        for name, mentions in sorted(grouped[source].items(), key=lambda kv: (-len(kv[1]), kv[0]))[:15]:
            counts = Counter(polarity(m[0]["score"]) for m in mentions)
            rows.append({"aspect": name, "mentions": len(mentions), "positive": counts["positive"],
                         "negative": counts["negative"], "neutral": counts["neutral"],
                         "mean_score": round(sum(m[0]["score"] for m in mentions) / len(mentions), 4),
                         "examples": pick_examples(mentions)})
        result[source] = rows
    return result


def chunk_summary(parsed):
    counts = {s: Counter() for s in SOURCES}
    for review, doc, _ in parsed:
        for chunk in doc.noun_chunks:
            term = chunk_term(chunk)
            if term:
                for source in ("all", review["source"]):
                    counts[source][term] += 1
    return {s: [{"term": term, "count": count} for term, count in ranked(counts[s], 20)] for s in SOURCES}


def parse_examples(parsed):
    """Three short sentences per source: one with an entity, one negated, then any with an aspect."""
    examples = []
    for source in SOURCE_NAMES:
        pool = [p for p in parsed if p[0]["source"] == source and p[2]
                and 5 <= len(p[1]) <= 16 and len(list(p[1].sents)) == 1]
        pool += [p for p in parsed if p[0]["source"] == source and len(p[1]) <= 20 and p not in pool]
        wanted = (lambda p: any(e.label_ not in NUMERIC_LABELS for e in entities(p[1])),
                  lambda p: any("not " in a["opinion"] for a in p[2]),
                  lambda p: True)
        chosen = []
        for test in wanted:
            match = next((p for p in pool if p not in chosen and test(p)), None)
            match = match or next((p for p in pool if p not in chosen), None)
            if match:
                chosen.append(match)
        for review, doc, found in chosen:
            examples.append({
                "source": source, "text": review["text"],
                "entities": [{"start": e.start_char, "end": e.end_char, "label": e.label_, "text": e.text}
                             for e in entities(doc)],
                "aspects": found,
                "tokens": [{"i": t.i, "text": t.text, "lemma": t.lemma_, "pos": t.pos_, "dep": t.dep_,
                            "head": t.head.i} for t in doc],
            })
    return examples


# Mistakes seen by reading real output. Each is re-checked on every run and reported only if it still happens.
# (kind, text in the sentence, span or aspect to look for, wrong label or opinion, explanation)
KNOWN_MISTAKES = [
    ("entity", "hearts of Palm", "Palm", "ORG", "It is a vegetable, not a company."),
    ("entity", "recommend the Halibut", "Halibut", "NORP", "It is a fish, not a nationality or group."),
    ("entity", "Waiter was a jerk", "Waiter", "PERSON", "A capitalised job title was read as a name."),
    ("entity", "Dropped Calls.", "Dropped Calls", "PERSON", "A phone problem was read as a person."),
    ("entity", "Crust is not good", "Crust", "ORG", "A capitalised first word was read as an organisation."),
    ("entity", "The Wind and the Lion is well", "Lion", "ORG", "It is part of a film title."),
    ("entity", "performance by Cole", "Cole", "PRODUCT", "Cole is an actor."),
    ("aspect", "sound quality is great", "quality", "sound",
     "\"Sound\" names the kind of quality; it is not an opinion."),
    ("aspect", "couldn't have been simpler", "setup", "not simpler",
     "The sentence is praise (the setup was very simple), but the negation reads as a complaint."),
    ("aspect", "see a so charismatic actor", "actor", "not so charismatic",
     "The negation belongs to \"see\" in a longer construction; the actor is being praised."),
    ("aspect", "yellowtail carpaccio", "carpaccio", "yellowtail",
     "A fish name was treated as an opinion, and \"fresh\" was missed."),
    ("aspect", "prime rib", "section", "prime", "\"Prime rib\" is a dish, so \"prime\" is not about the section."),
    ("missed", "Waiter was a jerk", "", "",
     "A predicate noun (\"was a jerk\") matches none of the three parse patterns."),
]
GENERAL_LIMITATIONS = [
    "en_core_web_sm was trained on OntoNotes 5 and web text, not on short product, film and restaurant reviews. "
    "These entity and aspect results were not scored against hand labels, so no accuracy is claimed for them.",
    "The EntityRuler only knows the listed domain terms; other brands and dishes can be missed or mislabelled.",
    "Aspects come from three parse patterns (adjective before a noun, adjective after a linking verb, opinion "
    "verb). Implicit opinions (\"I want my money back\"), sarcasm and pronouns (\"it is great\") are skipped.",
    "VADER scores only the short opinion phrase, so words outside its lexicon ('slow' and 'tender', for example) score 0 "
    "and count as neutral.",
    "Numbers, dates, times and money are counted by label but left out of the top entity lists.",
]


def observed_mistakes(parsed):
    notes = []
    for kind, needle, target, wrong, why in KNOWN_MISTAKES:
        for review, doc, found in parsed:
            if needle not in review["text"]:
                continue
            if kind == "entity":
                hit = any(e.text == target and e.label_ == wrong for e in entities(doc))
                seen = f'"{target}" was labelled {wrong}'
            elif kind == "missed":
                hit = not found
                seen = "no aspect was found"
            else:
                hit = any(a["aspect"] == target and a["opinion"] == wrong for a in found)
                seen = f'aspect "{target}" was paired with "{wrong}"'
            if hit:
                notes.append(f'In "{review["text"]}" ({review["source"]}), {seen}. {why}')
                break
    return notes


def analyze_reviews(reviews):
    nlp = load_nlp()
    docs = nlp.pipe((r["text"] for r in reviews), batch_size=128)
    parsed = [(review, doc, aspects(doc)) for review, doc in zip(reviews, docs)]
    return {
        "library": "spaCy",
        "version": spacy.__version__,
        "model": f"{MODEL} {nlp.meta['version']}",
        "ruler_patterns": len(ruler_patterns()),
        "entities": entity_summary(parsed),
        "aspects": aspect_summary(parsed),
        "noun_chunks": chunk_summary(parsed),
        "examples": parse_examples(parsed),
        "limitations": observed_mistakes(parsed) + GENERAL_LIMITATIONS,
    }
