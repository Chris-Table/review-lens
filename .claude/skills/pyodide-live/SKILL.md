---
name: pyodide-live
description: Run NLTK in the browser with Pyodide.
---

# pyodide-live

Pin the Pyodide version. Load it only when the user asks. Load the nltk package, unpack site/data/nltk_data.zip into the virtual file system, add it to nltk.data.path, then call analyze_text. Show loading and error states.
