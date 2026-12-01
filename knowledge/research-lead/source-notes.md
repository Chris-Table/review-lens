# Source notes (checked 2026-11-30)

## Where facts came from, and traps
- nltk.org API pages are labelled 3.9.2 while the project pins 3.10.4. Use the repository ChangeLog and
  PyPI JSON for 3.10 facts, or read the installed code.
- nltk.org news stops at 3.9.2.
- `https://pypi.org/pypi/<package>/<version>/json` answers wheel and `requires_python` questions.
- spacy.io/models/en did not show model version or scores; the GitHub release page for the model did.
- Netlify docs say Python "any official version"; they do not list build limits on the pages read.
- Pyodide now uses version numbers like 314.0.8; re-check the stable docs before changing the pin.

## Still unverified
- A real Netlify build of this repo.
- Netlify build time and memory limits.
- Linux wheels for numpy, pydantic-core, regex and remaining sub-dependencies.
- NLTK 3.10 path security behaviour on Netlify.
- Which Python version Pyodide 314.0.8 ships, and its download size.
- Whether `live_nltk.py` gives identical output under NLTK 3.9.4 and 3.10.4.

## Rule of thumb
Label every claim as documented, measured locally, or inferred.

## Sources
- https://www.nltk.org/news.html
- https://raw.githubusercontent.com/nltk/nltk/develop/ChangeLog
- https://spacy.io/models/en
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
