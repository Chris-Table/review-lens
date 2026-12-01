/* "Analyze your own review": NLTK in the browser through Pyodide, loaded only when asked. */
(function () {
  "use strict";
  const RL = window.RL;
  const { el, list, obj, num } = RL;
  /* Pinned Pyodide release. See knowledge/frontend-engineer/pyodide-loading.md before changing it. */
  const PYODIDE_BASE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
  const form = document.getElementById("live-form");
  if (!form) return;
  const input = document.getElementById("live-text");
  const button = document.getElementById("live-run");
  const status = document.getElementById("live-status");
  const results = document.getElementById("live-results");
  let engine = null;

  const say = (message) => {
    RL.clear(status).appendChild(el("div", { class: "status" }, message));
  };

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = src;
      script.onload = resolve;
      script.onerror = () => {
        script.remove();
        reject(new Error("Could not download Pyodide from cdn.jsdelivr.net. Check your connection."));
      };
      document.head.appendChild(script);
    });
  }

  async function fetchFile(path, type) {
    const response = await fetch(path, { cache: "no-cache" });
    if (!response.ok) throw new Error("Could not load " + path + " (HTTP " + response.status + "). Run python pipeline/build.py to create it.");
    return type === "text" ? response.text() : response.arrayBuffer();
  }

  async function start() {
    say("Step 1 of 4: checking the NLTK files…");
    /* Fetch our own files first so a missing build fails fast, before the large download. */
    const [zip, code] = await Promise.all([fetchFile("data/nltk_data.zip", "buffer"), fetchFile("py/live_nltk.py", "text")]);
    say("Step 2 of 4: downloading Python (Pyodide). The first time can take a while…");
    if (typeof window.loadPyodide !== "function") await loadScript(PYODIDE_BASE + "pyodide.js");
    const pyodide = await window.loadPyodide({ indexURL: PYODIDE_BASE });
    say("Step 3 of 4: loading the NLTK package…");
    const failures = [];
    await pyodide.loadPackage("nltk", { errorCallback: (message) => failures.push(message) });
    say("Step 4 of 4: unpacking language data…");
    pyodide.FS.mkdirTree("/nltk_data");
    pyodide.unpackArchive(zip, "zip", { extractDir: "/nltk_data" });
    pyodide.FS.mkdirTree("/reviewlens");
    pyodide.FS.writeFile("/reviewlens/live_nltk.py", code, { encoding: "utf8" });
    try {
      pyodide.runPython([
        "import importlib, json, sys",
        "sys.path.insert(0, '/reviewlens')",
        "importlib.invalidate_caches()",
        "import nltk",
        "nltk.data.path.insert(0, '/nltk_data')",
        "import live_nltk",
        "def reviewlens_analyze(text):",
        "    return json.dumps(live_nltk.analyze_text(text))",
      ].join("\n"));
    } catch (error) {
      throw new Error([shortMessage(error), ...failures].join(" ").replace(/\s+/g, " "));
    }
    const analyze = pyodide.globals.get("reviewlens_analyze");
    return (text) => JSON.parse(analyze(text));
  }

  /* The last line of a Python traceback is the readable part. */
  const shortMessage = (error) => String((error && error.message) || error).trim().split("\n").pop();

  const mood = (label) => (label === "positive" ? "+ Positive" : label === "negative" ? "− Negative" : "= Neutral");
  const chips = (title, tokens) => el("details", {}, el("summary", {}, title + " (" + tokens.length + ")"),
    el("ul", { class: "chips" }, tokens.map((token) => el("li", {}, token))));

  function show(result) {
    const overall = obj(result.overall, "overall");
    const sentences = list(result.sentences, "sentences");
    const nodes = [
      el("h3", {}, "Result"),
      RL.tiles([["Overall", mood(overall.label)], ["Compound score", num(overall.compound)], ["Sentences", num(sentences.length)]]),
      el("ul", { class: "quotes" }, sentences.map((s) => el("li", {}, el("p", {}, s.text),
        el("p", { class: "meta" }, mood(s.label) + " | compound " + num(s.compound) + " | positive " + num(s.pos) + ", neutral " + num(s.neu) + ", negative " + num(s.neg))))),
      el("div", { class: "columns" },
        el("div", {}, el("h3", {}, "Top words"), RL.bars(list(result.top_words, "top_words").map((r) => ({ label: r.term, value: r.count })), { label: "Top words in your text" })),
        el("div", {}, el("h3", {}, "Bigrams"), RL.bars(list(result.bigrams, "bigrams").map((r) => ({ label: r.phrase, value: r.count })), { label: "Bigrams in your text" }))),
      chips("All tokens", list(result.tokens, "tokens")),
      chips("Tokens after filtering", list(result.filtered_tokens, "filtered_tokens")),
    ];
    RL.clear(results);
    for (const node of nodes) results.appendChild(node);
  }

  async function run() {
    const text = input.value.trim();
    RL.clear(results);
    if (!text) {
      say("Type or paste a review first.");
      input.focus();
      return;
    }
    /* aria-disabled keeps keyboard focus on the button while it works. */
    if (button.getAttribute("aria-disabled") === "true") return;
    button.setAttribute("aria-disabled", "true");
    button.textContent = "Working…";
    try {
      if (!engine) {
        engine = start();
        engine.catch(() => { engine = null; });
      }
      const analyze = await engine;
      say("Analyzing…");
      show(analyze(text));
      say("Done. Results are below. Your text stayed in this browser.");
    } catch (error) {
      RL.clear(results);
      RL.clear(status).appendChild(RL.status(shortMessage(error), true, run));
    } finally {
      button.removeAttribute("aria-disabled");
      button.textContent = "Analyze review";
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    run();
  });
  document.getElementById("live-sample").addEventListener("click", () => {
    input.value = "The battery life is great and setup was easy. The screen scratches far too quickly, though.";
    input.focus();
  });
  button.disabled = false;
})();
