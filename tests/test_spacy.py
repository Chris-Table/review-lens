"""Tests for nlp/spacy_part.py: parse rules, EntityRuler and the schema in docs/contract.md."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import nltk  # noqa: E402

nltk.data.path.insert(0, str(ROOT / ".nltk_data"))

from nlp import spacy_part  # noqa: E402
from pipeline.build import load_reviews  # noqa: E402

SOURCES = {"all", "amazon", "imdb", "yelp"}


def pairs(text):
    return {(a["aspect"], a["opinion"]): a["score"] for a in spacy_part.aspects(spacy_part.load_nlp()(text))}


def found_entities(text):
    return {(e.text, e.label_) for e in spacy_part.entities(spacy_part.load_nlp()(text))}


class ParseRules(unittest.TestCase):
    def test_attributive_adjective(self):
        self.assertGreater(pairs("This is a great phone.")[("phone", "great")], 0)

    def test_predicate_adjective_negated(self):
        self.assertLess(pairs("The food was not good.")[("food", "not good")], 0)

    def test_contracted_negation(self):
        self.assertLess(pairs("The food wasn't good.")[("food", "not good")], 0)

    def test_not_only_is_not_negation(self):
        found = pairs("Not only did the software do a great job of this, it was cheap.")
        self.assertIn(("job", "great"), found)
        self.assertNotIn(("job", "not great"), found)

    def test_opinion_verb(self):
        self.assertGreater(pairs("I love this place.")[("place", "love")], 0)

    def test_negated_advice_is_skipped(self):
        self.assertFalse([k for k in pairs("Don't waste your money.") if "waste" in k[1]])

    def test_lemma_and_compound(self):
        self.assertIn("character", {a for a, _ in pairs("The characters were awful.")})
        self.assertIn("battery life", {a for a, _ in pairs("The battery life is terrible.")})

    def test_pronouns_and_generic_nouns_dropped(self):
        for text in ("It is great.", "This is a good thing.", "We had a great time.", "They are awful."):
            self.assertEqual(pairs(text), {}, text)


class Entities(unittest.TestCase):
    def test_ruler_terms_ignore_case(self):
        found = found_entities("My motorola works with BLUETOOTH in Vegas and the pho was fine.")
        for expected in (("motorola", "ORG"), ("BLUETOOTH", "TECH"), ("Vegas", "GPE"), ("pho", "FOOD")):
            self.assertIn(expected, found)

    def test_hyphenated_term(self):
        self.assertIn(("T-Mobile", "ORG"), found_entities("I switched to T-Mobile last year."))

    def test_sentiment_words_are_not_names(self):
        for text in ("WOW.", "BAD."):
            names = {e for e in found_entities(text) if e[1] not in spacy_part.NUMERIC_LABELS}
            self.assertEqual(names, set(), text)


class FullOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviews = load_reviews()
        cls.out = spacy_part.analyze_reviews(cls.reviews)

    def test_input_size(self):
        self.assertEqual(len(self.reviews), 3000)

    def test_top_level_keys(self):
        self.assertEqual(set(self.out), {"library", "version", "model", "ruler_patterns", "entities", "aspects",
                                         "noun_chunks", "examples", "limitations"})
        self.assertEqual(self.out["library"], "spaCy")
        self.assertEqual(self.out["ruler_patterns"], len(spacy_part.ruler_patterns()))
        json.dumps(self.out)

    def test_entities(self):
        entities = self.out["entities"]
        self.assertEqual(set(entities), {"labels", "top"})
        for row in entities["labels"]:
            self.assertEqual(set(row), {"label", "count", "meaning"})
            self.assertTrue(row["meaning"])
        self.assertEqual(set(entities["top"]), SOURCES)
        for rows in entities["top"].values():
            self.assertTrue(0 < len(rows) <= 20)
            for row in rows:
                self.assertEqual(set(row), {"text", "label", "count"})

    def test_aspects(self):
        self.assertEqual(set(self.out["aspects"]), SOURCES)
        for source, rows in self.out["aspects"].items():
            self.assertTrue(0 < len(rows) <= 15)
            for row in rows:
                self.assertEqual(set(row), {"aspect", "mentions", "positive", "negative", "neutral",
                                            "mean_score", "examples"})
                self.assertEqual(row["mentions"], row["positive"] + row["negative"] + row["neutral"])
                self.assertNotIn(row["aspect"], spacy_part.GENERIC_NOUNS | {"", "i", "it", "they"})
                self.assertTrue(-1 <= row["mean_score"] <= 1)
                self.assertEqual(row["mean_score"], round(row["mean_score"], 4))
                self.assertTrue(0 < len(row["examples"]) <= 3)
                for example in row["examples"]:
                    self.assertEqual(set(example), {"text", "opinion", "score", "source"})
                    if source != "all":
                        self.assertEqual(example["source"], source)

    def test_noun_chunks(self):
        self.assertEqual(set(self.out["noun_chunks"]), SOURCES)
        for rows in self.out["noun_chunks"].values():
            self.assertTrue(0 < len(rows) <= 20)
            for row in rows:
                self.assertEqual(set(row), {"term", "count"})
                self.assertTrue(row["term"])

    def test_examples(self):
        examples = self.out["examples"]
        self.assertEqual([e["source"] for e in examples], ["amazon"] * 3 + ["imdb"] * 3 + ["yelp"] * 3)
        self.assertEqual(len({e["text"] for e in examples}), 9)
        for example in examples:
            self.assertEqual(set(example), {"source", "text", "entities", "aspects", "tokens"})
            for entity in example["entities"]:
                self.assertEqual(set(entity), {"start", "end", "label", "text"})
                self.assertEqual(example["text"][entity["start"]:entity["end"]], entity["text"])
            for aspect in example["aspects"]:
                self.assertEqual(set(aspect), {"aspect", "opinion", "score"})
            for i, token in enumerate(example["tokens"]):
                self.assertEqual(set(token), {"i", "text", "lemma", "pos", "dep", "head"})
                self.assertEqual(token["i"], i)
                self.assertTrue(0 <= token["head"] < len(example["tokens"]))

    def test_limitations_quote_real_sentences(self):
        texts = {r["text"] for r in self.reviews}
        observed = [n for n in self.out["limitations"] if n.startswith('In "')]
        self.assertTrue(observed)
        for note in observed:
            self.assertTrue(any(note.startswith(f'In "{t}"') for t in texts), note)

    def test_deterministic(self):
        again = spacy_part.analyze_reviews(self.reviews)
        self.assertEqual(json.dumps(self.out), json.dumps(again))


if __name__ == "__main__":
    unittest.main()
