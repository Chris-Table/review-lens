# Pyodide: loading NLTK and unpacking data

Checked 2026-11-30 against the stable docs (version 314.0.8). Used in `site/js/live.js`.

## Pinned version
- `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.js` defines the async `loadPyodide()`.
- Its lock file lists Python 3.14.2 and `nltk` 3.9.4 (depends on `regex`).
- To upgrade: change `PYODIDE_BASE` in `live.js`, check the lock file still lists `nltk`, retest in a browser.

## Loading order
1. Inject the script only when the user asks, then `await loadPyodide({ indexURL })`.
2. `await pyodide.loadPackage("nltk", { errorCallback })`. Dependencies in the distribution load too.
3. `pyodide.FS.mkdirTree("/nltk_data")`, then
   `pyodide.unpackArchive(arrayBuffer, "zip", { extractDir: "/nltk_data" })`.
   The buffer may be an ArrayBuffer or TypedArray; formats follow `shutil.unpack_archive`.
4. `pyodide.FS.writeFile(path, source, { encoding: "utf8" })` for `live_nltk.py`; add its folder to `sys.path`.
5. `nltk.data.path.insert(0, "/nltk_data")`, import, call `analyze_text`.

## Our choices (not from the docs)
- Return `json.dumps(result)` to JavaScript, so there are no result proxies to destroy.
- Import `nltk` right after `loadPackage`, so a failed package download surfaces as an error.
- Cache the load promise; clear it on failure so "Try again" works.
- The default file system is in memory, so a page reload starts over.

## Unverified
- The whole sequence has not been run in a real browser by this role (only against a fake Pyodide object).
- Whether NLTK 3.9.4 in Pyodide reads the nested `vader_lexicon.zip` from `/nltk_data` as it does locally.

## Sources
- https://pyodide.org/en/stable/usage/quickstart.html
- https://pyodide.org/en/stable/usage/loading-packages.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/file-system.html
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide-lock.json
