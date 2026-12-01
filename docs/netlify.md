# What Netlify can and cannot run

Research date: 2026-11-30. Nothing here was confirmed by an actual Netlify deploy.

## Build time: Python is available
- Current build image: Ubuntu 24.04 ("Noble").
- Python default is listed as `3.x`; available versions: "any official Python version".
- Set it with `PYTHON_VERSION`, a `runtime.txt` (content `x.y`, no trailing newline) or a `Pipfile`.
- Netlify's blog uses exactly `PYTHON_VERSION = "3.13"` in `netlify.toml`.
- A `requirements.txt` in the base directory is installed with pip. pip matches the Python version.
- The build command runs in Bash. Values in `netlify.toml` override the same settings in the UI.
- Installed dependencies are cached between builds; retry with a cleared cache if a build acts strangely.
- Older sites can sit on another image: check Project configuration > Build image selection.
- Build time and memory limits: **not verified** (not on the pages opened).

## Check of this repo's configuration
| Item | Result |
| --- | --- |
| `PYTHON_VERSION = "3.13"` | Supported per docs and blog |
| `publish = "site"` | Valid; relative to the base directory |
| `command` | Valid. The explicit `pip install` repeats Netlify's automatic install; harmless |
| `nltk==3.10.4` | Pure-Python wheel, requires >=3.10 |
| `spacy==3.8.18` | cp313 manylinux x86_64 wheel exists; requires >=3.10,<3.16 |
| thinc 8.3.14, blis 1.3.4, cymem 2.0.16, preshed 3.0.15, murmurhash 1.0.16, srsly 2.5.6 | cp313 manylinux x86_64 wheels exist |
| `en_core_web_sm` 3.8.0 URL | Listed release asset (`py3-none-any`, 12.2 MB); spaCy range >=3.8.0,<3.9.0 |

**Verdict: no required change found.** Residual risks (not verified):
- numpy, pydantic-core, regex and other dependencies' Linux wheels were not checked individually.
- Sub-dependencies are unpinned, so Netlify may resolve newer ones than the local machine. Optional:
  pin them with a constraints file generated on Linux.
- The build downloads from GitHub (model) and NLTK's data server; either can fail the build.
- NLTK 3.10 path security (see `docs/nltk.md`) has not been exercised on Netlify's file permissions.

## Run time: no Python
- The publish folder is served as static files from the CDN.
- Netlify Functions pages document **TypeScript and JavaScript**, plus **Go** through the Lambda-compatible
  API (that mode is marked deprecated as of 1 July 2027). Python is not listed on the pages read.
- So NLTK and spaCy cannot run as a Netlify server endpoint with these documented options.
- Project rule: no functions, no server, no secrets.

## Python in the browser: Pyodide
- Pyodide runs Python as WebAssembly in the visitor's browser. Docs version read: **314.0.8**.
- Pinned CDN base: `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/`
- `pyodide.loadPackage("nltk")` loads packages built for Pyodide; it does not resolve dependencies for
  custom wheel URLs. `micropip` installs pure-Python wheels and wasm wheels.
- Listed there: `nltk` **3.9.4** (differs from our build's 3.10.4) and `regex`. spaCy, thinc, blis and
  `en_core_web_sm` are not listed.
- `pyodide.unpackArchive(buffer, "zip", {extractDir: "/nltk_data"})` unpacks our data zip into the
  in-memory file system; files vanish on reload. `/nltk_data` is our example path.
- Startup downloads several MB, so load only on demand with loading and error states (exact size not measured).

## Recommended architecture
1. Netlify build: `pip install`, then `python pipeline/build.py` runs NLTK and spaCy over 3,000 sentences.
2. Output: static JSON, a small NLTK data zip and `live_nltk.py` in `site/`.
3. Browser: plain HTML/CSS/JS reads the JSON; "Analyze your own review" loads Pyodide and runs NLTK only.
4. No backend, database or keys. A visitor's typed text stays in the browser (inferred from the design).

## Sources
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/build/configure-builds/overview/
- https://docs.netlify.com/build/configure-builds/file-based-configuration/
- https://www.netlify.com/blog/announcing-configurable-python-versions-in-netlify-builds/
- https://docs.netlify.com/build/functions/overview/
- https://docs.netlify.com/build/functions/get-started/
- https://docs.netlify.com/build/functions/lambda-compatibility/?fn-language=go
- https://pypi.org/pypi/spacy/3.8.18/json and https://pypi.org/pypi/nltk/3.10.4/json
- https://pypi.org/pypi/thinc/8.3.14/json, https://pypi.org/pypi/blis/1.3.4/json,
  https://pypi.org/pypi/cymem/2.0.16/json, https://pypi.org/pypi/preshed/3.0.15/json,
  https://pypi.org/pypi/murmurhash/1.0.16/json, https://pypi.org/pypi/srsly/2.5.6/json
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pyodide.org/en/stable/usage/loading-packages.html
- https://pyodide.org/en/stable/usage/downloading-and-deploying.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/file-system.html
