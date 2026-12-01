import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import nltk

nltk.data.path.insert(0, str(ROOT / ".nltk_data"))

from nlp import live_nltk, nltk_part

SOURCES = ("amazon", "imdb", "yelp")
METRICS = {"accuracy", "precision", "recall", "f1", "neutral_rate", "baseline_accuracy"}


def load_reviews():
    reviews = []
    for source, name in zip(SOURCES, ("amazon_cells", "imdb", "yelp")):
        path = ROOT / "data" / "reviews" / f"{name}_labelled.txt"
        # Split on "\n" only, as pipeline/build.py does.
        for line in path.read_text(encoding="utf-8").split("\n"):
            if "\t" in line:
                text, label = line.rsplit("\t", 1)
                reviews.append({"id": len(reviews), "source": source, "text": text.strip(), "label": int(label)})
    return reviews


class LiveTest(unittest.TestCase):
    def test_schema(self):
        out = live_nltk.analyze_text("The food was great. The service was not good!")
        self.assertEqual(
            set(out), {"tokens", "filtered_tokens", "sentences", "overall", "top_words", "bigrams"}
        )
        self.assertEqual(len(out["sentences"]), 2)
        self.assertEqual(set(out["sentences"][0]), {"text", "compound", "pos", "neu", "neg", "label"})
        self.assertEqual([s["label"] for s in out["sentences"]], ["positive", "negative"])
        self.assertEqual(set(out["overall"]), {"compound", "label"})
        self.assertEqual(set(out["top_words"][0]), {"term", "count"})
        self.assertIn({"phrase": "not good", "count": 1}, out["bigrams"])
        json.dumps(out)

    def test_empty(self):
        for text in ("", "   \n "):
            self.assertEqual(
                live_nltk.analyze_text(text),
                {
                    "tokens": [],
                    "filtered_tokens": [],
                    "sentences": [],
                    "overall": {"compound": 0.0, "label": "neutral"},
                    "top_words": [],
                    "bigrams": [],
                },
            )

    def test_negations_survive_filtering(self):
        out = live_nltk.analyze_text("I don't like it, I can't use it and I will never buy it. No.")
        filtered = out["filtered_tokens"]
        self.assertEqual(filtered.count("not"), 2)
        self.assertIn("never", filtered)
        self.assertIn("no", filtered)
        for junk in ("n't", "ca", "i", "it"):
            self.assertNotIn(junk, filtered)

    def test_curly_apostrophe_negates(self):
        out = live_nltk.analyze_text("This isn’t good.")
        self.assertEqual(out["overall"]["label"], "negative")

    def test_bigrams_do_not_cross_punctuation(self):
        out = live_nltk.analyze_text("Great food, friendly staff.")
        self.assertEqual({b["phrase"] for b in out["bigrams"]}, {"great food", "friendly staff"})

    def test_thresholds(self):
        self.assertEqual(live_nltk.label_for(0.05), "positive")
        self.assertEqual(live_nltk.label_for(-0.05), "negative")
        self.assertEqual(live_nltk.label_for(0.0499), "neutral")

    def test_runs_with_only_the_browser_data_zip(self):
        from pipeline.build import zip_nltk_data

        saved = list(nltk.data.path)
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "nltk_data.zip"
            zip_nltk_data(archive)
            data = Path(folder) / "data"
            with zipfile.ZipFile(archive) as zipped:
                zipped.extractall(data)
            try:
                nltk.data.path[:] = [str(data)]
                self._clear_caches()
                out = live_nltk.analyze_text("Good phone. Bad battery.")
                self.assertEqual([s["label"] for s in out["sentences"]], ["positive", "negative"])
            finally:
                nltk.data.path[:] = saved
                self._clear_caches()

    @staticmethod
    def _clear_caches():
        from nltk.corpus import stopwords
        from nltk.tokenize import _get_punkt_tokenizer

        live_nltk.analyzer.cache_clear()
        live_nltk.stop_set.cache_clear()
        _get_punkt_tokenizer.cache_clear()
        nltk.data.clear_cache()
        # Drop an already loaded corpus reader so it is looked up again.
        if type(stopwords).__name__ != "LazyCorpusLoader":
            stopwords._unload()


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviews = load_reviews()
        cls.out = nltk_part.analyze_reviews(cls.reviews)

    def test_dataset(self):
        self.assertEqual(len(self.reviews), 3000)
        self.assertEqual(self.out["overall"]["reviews"], 3000)

    def test_schema(self):
        self.assertEqual(
            set(self.out),
            {"library", "version", "overall", "sentiment", "top_words", "collocations", "distinctive_words"},
        )
        self.assertEqual(set(self.out["overall"]), {"reviews", "tokens", "vocabulary"})
        sentiment = self.out["sentiment"]
        self.assertEqual(set(sentiment), {"by_source", "evaluation", "errors"})
        for row in sentiment["by_source"]:
            self.assertEqual(
                set(row), {"source", "reviews", "positive", "neutral", "negative", "mean_compound"}
            )
        evaluation = sentiment["evaluation"]
        self.assertEqual(set(evaluation), {"method", "overall", "by_source", "confusion"})
        self.assertEqual(set(evaluation["overall"]), METRICS)
        self.assertEqual([row["source"] for row in evaluation["by_source"]], list(SOURCES))
        for row in evaluation["by_source"]:
            self.assertEqual(set(row), METRICS | {"source"})
        self.assertEqual(set(evaluation["confusion"]), {"tp", "fp", "tn", "fn", "neutral_pos", "neutral_neg"})

    def test_evaluation_is_consistent(self):
        evaluation = self.out["sentiment"]["evaluation"]
        c, overall = evaluation["confusion"], evaluation["overall"]
        self.assertEqual(sum(c.values()), 3000)
        self.assertEqual(c["tp"] + c["fn"] + c["neutral_pos"], 1500)
        self.assertEqual(overall["accuracy"], round((c["tp"] + c["tn"]) / 3000, 4))
        self.assertEqual(overall["precision"], round(c["tp"] / (c["tp"] + c["fp"]), 4))
        self.assertEqual(overall["recall"], round(c["tp"] / 1500, 4))
        self.assertEqual(overall["neutral_rate"], round((c["neutral_pos"] + c["neutral_neg"]) / 3000, 4))
        self.assertEqual(overall["baseline_accuracy"], 0.5)
        self.assertGreater(overall["accuracy"], overall["baseline_accuracy"])

    def test_errors_are_real_mistakes(self):
        errors = self.out["sentiment"]["errors"]
        self.assertLessEqual(len(errors), 24)
        known = {(r["source"], r["text"], r["label"]) for r in self.reviews}
        for error in errors:
            self.assertIn((error["source"], error["text"], error["label"]), known)
            expected = "positive" if error["label"] else "negative"
            self.assertNotEqual(live_nltk.label_for(error["compound"]), expected)
        self.assertEqual({e["source"] for e in errors}, set(SOURCES))

    def test_lists(self):
        keys = {"all", *SOURCES}
        self.assertEqual(set(self.out["top_words"]), keys)
        self.assertEqual(set(self.out["collocations"]), keys)
        junk = {"n't", "'s", "the", "one", "would"}
        for rows in self.out["top_words"].values():
            self.assertEqual(len(rows), 20)
            self.assertFalse(junk & {row["term"] for row in rows})
        self.assertIn("not", {row["term"] for row in self.out["top_words"]["all"]})
        for rows in self.out["collocations"].values():
            self.assertTrue(0 < len(rows) <= 15)
            for row in rows:
                self.assertEqual(set(row), {"phrase", "count", "score"})
                self.assertGreaterEqual(row["count"], 3)
        self.assertEqual(set(self.out["distinctive_words"]), {"positive", "negative"})
        for rows in self.out["distinctive_words"].values():
            self.assertTrue(0 < len(rows) <= 15)

    def test_deterministic_and_serializable(self):
        again = nltk_part.analyze_reviews(self.reviews)
        self.assertEqual(json.dumps(self.out), json.dumps(again))


if __name__ == "__main__":
    unittest.main()
