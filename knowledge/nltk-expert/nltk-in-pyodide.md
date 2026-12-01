# Running NLTK in Pyodide

## Verified in the docs
- Pyodide starts with only the standard library. Load other packages with `pyodide.loadPackage` or `micropip`.
  Packages from the Pyodide distribution load their dependencies automatically.
- The Pyodide recipes repository (main branch) packages `nltk` 3.9.4 with `regex` as its run dependency.
- Files can be written with `pyodide.FS.writeFile` or Python file APIs. The default file system is in memory,
  so it is lost on reload.

## Steps for this app
1. Load a pinned Pyodide version, only when the user asks.
2. `await pyodide.loadPackage("nltk")`.
3. Unpack `data/nltk_data.zip` into a folder in the virtual file system.
4. Append that folder to `nltk.data.path`.
5. Write `py/live_nltk.py` into the file system, import it, call `analyze_text(text)`.

## Checked locally
`tests/test_nltk.py` builds the browser zip with `pipeline/build.py`, extracts it, makes it the only
`nltk.data.path` entry and runs `analyze_text` (CPython, NLTK 3.10.4).

## Unverified
- Not run inside Pyodide yet.
- Which `nltk` version the pinned Pyodide release ships. The build uses 3.10.4, so live and prebuilt results
  could differ.
- `pyodide.unpackArchive` behaviour, and whether the pinned release needs any extra package to import `nltk`
  (pyodide.org did not resolve while writing this).

## Sources
- https://raw.githubusercontent.com/pyodide/pyodide/main/docs/usage/loading-packages.md
- https://raw.githubusercontent.com/pyodide/pyodide/main/docs/usage/file-system.md
- https://raw.githubusercontent.com/pyodide/pyodide-recipes/main/packages/nltk/meta.yaml
- https://www.nltk.org/api/nltk.data.html
