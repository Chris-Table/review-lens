"""The browser data zip must work whether or not the NLTK downloader unpacked VADER."""
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline import build  # noqa: E402

CHECK = """
import sys, nltk
nltk.data.path[:] = [sys.argv[1]]
sys.path.insert(0, sys.argv[2])
from live_nltk import analyze_text
assert analyze_text("The pizza was delicious.")["overall"]["label"] == "positive"
"""


class BrowserZip(unittest.TestCase):
    def test_zip_works_when_vader_was_also_unpacked(self):
        original = build.NLTK_DIR
        with tempfile.TemporaryDirectory() as temp:
            data = Path(temp) / "downloaded"
            shutil.copytree(original, data)
            with zipfile.ZipFile(data / "sentiment" / "vader_lexicon.zip") as archive:
                archive.extractall(data / "sentiment")
            build.NLTK_DIR = data
            try:
                build.zip_nltk_data(Path(temp) / "browser.zip")
            finally:
                build.NLTK_DIR = original
            browser = Path(temp) / "browser"
            with zipfile.ZipFile(Path(temp) / "browser.zip") as archive:
                archive.extractall(browser)
            result = subprocess.run([sys.executable, "-c", CHECK, str(browser), str(ROOT / "nlp")],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
