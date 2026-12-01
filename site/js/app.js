/* Dashboard: loads data/nltk.json and data/spacy.json and draws the panels for the chosen source. */
(function () {
  "use strict";
  const RL = window.RL;
  const { el, list, obj, num, pct } = RL;
  const NAMES = { all: "All sources", amazon: "Amazon", imdb: "IMDb", yelp: "Yelp" };
  const nameOf = (source) => NAMES[source] || String(source);
  const data = { nltk: null, spacy: null };
  const errors = { nltk: null, spacy: null };
  let source = "all";

  const pick = (rows) => (source === "all" ? rows : rows.filter((row) => row.source === source));
  const note = (text) => el("p", { class: "note" }, text);
  const termBars = (rows, label, tone) => RL.bars(rows.map((r) => ({ label: r.term, value: r.count })), { label, tone });

  const nltkPanels = {
    overview(d) {
      const o = obj(d.overall, "overall");
      return [
        note("Counts for all sources (not filtered). Tokens and vocabulary include punctuation; vocabulary ignores case. NLTK " + (d.version || "version unknown") + "."),
        RL.tiles([["Review sentences", num(o.reviews)], ["Tokens (with punctuation)", num(o.tokens)], ["Vocabulary (with punctuation)", num(o.vocabulary)]]),
      ];
    },
    sentiment(d) {
      const rows = pick(list(obj(d.sentiment, "sentiment").by_source, "sentiment.by_source"));
      if (!rows.length) return [note("No sentiment rows for " + nameOf(source) + ".")];
      return [
        note("VADER labels each sentence: compound 0.05 or higher is positive, -0.05 or lower is negative, otherwise neutral."),
        el("div", {}, rows.map((r) => RL.stack(nameOf(r.source), num(r.reviews) + " sentences, mean compound " + num(r.mean_compound), r))),
      ];
    },
    evaluation(d) {
      const s = obj(d.sentiment, "sentiment");
      const ev = obj(s.evaluation, "sentiment.evaluation");
      const bySource = list(ev.by_source, "evaluation.by_source");
      const m = source === "all" ? obj(ev.overall, "evaluation.overall") : bySource.find((r) => r.source === source);
      const out = [note(ev.method || "No method description was provided.")];
      out.push(el("h3", {}, "Scores: " + nameOf(source)));
      if (m) {
        out.push(RL.tiles([
          ["Accuracy", pct(m.accuracy)], ["Baseline accuracy", pct(m.baseline_accuracy)], ["Precision (positive)", pct(m.precision)],
          ["Recall (positive)", pct(m.recall)], ["F1 (positive)", pct(m.f1)], ["Neutral rate", pct(m.neutral_rate)],
        ]));
      } else out.push(note("No scores for this source."));
      const all = [Object.assign({ source: "all" }, ev.overall), ...bySource];
      out.push(RL.table("Scores for every source", ["Source", "Accuracy", "Precision", "Recall", "F1", "Neutral", "Baseline"],
        all.map((r) => [nameOf(r.source), pct(r.accuracy), pct(r.precision), pct(r.recall), pct(r.f1), pct(r.neutral_rate), pct(r.baseline_accuracy)])));
      const c = obj(ev.confusion, "evaluation.confusion");
      out.push(el("h3", {}, "Confusion counts: all sources"));
      out.push(RL.table("True label (rows) against VADER prediction (columns)", ["True label", "Predicted positive", "Predicted neutral", "Predicted negative"],
        [["Positive", c.tp, c.neutral_pos, c.fn], ["Negative", c.fp, c.neutral_neg, c.tn]]));
      const wrong = pick(list(s.errors, "sentiment.errors"));
      out.push(el("h3", {}, "Real errors: " + nameOf(source)));
      out.push(note("Examples picked by rule, not at random: for each source, the most confident wrong-sign mistakes plus some neutral misses."));
      out.push(wrong.length
        ? el("ul", { class: "quotes" }, wrong.map((e) => el("li", {},
            el("p", {}, e.text),
            el("p", { class: "meta" }, nameOf(e.source) + " | true label: " + (e.label === 1 ? "positive" : "negative") + " | VADER compound: " + num(e.compound)))))
        : note("No error examples for this source."));
      return out;
    },
    words(d) {
      const rows = list(obj(d.top_words, "top_words")[source], "top_words." + source);
      return [note("Most frequent words after removing punctuation and stopwords. Negations are kept, and \"n't\" counts as \"not\". " + nameOf(source) + "."), termBars(rows, "Top words")];
    },
    collocations(d) {
      const rows = list(obj(d.collocations, "collocations")[source], "collocations." + source);
      return [
        note("Adjacent word pairs seen at least 3 times, listed by log-likelihood association score (under each pair). Bar length is the count; \"n't\" counts as \"not\". " + nameOf(source) + "."),
        RL.bars(rows.map((r) => ({ label: r.phrase, sub: "score " + num(r.score), value: r.count })), { label: "Collocations" }),
      ];
    },
    distinctive(d) {
      const w = obj(d.distinctive_words, "distinctive_words");
      return [
        note("Words at least twice as frequent in one class of the dataset's own labels (not VADER's predictions), ordered by log-likelihood; bars show counts. All sources (not filtered)."),
        el("div", { class: "columns" },
          el("div", {}, el("h3", {}, "+ Positive reviews"), termBars(list(w.positive, "distinctive_words.positive"), "Distinctive positive words")),
          el("div", {}, el("h3", {}, "− Negative reviews"), termBars(list(w.negative, "distinctive_words.negative"), "Distinctive negative words", "neg"))),
      ];
    },
  };

  /* Entity offsets count Unicode characters (Python), so slice by code point, not UTF-16 unit. */
  function highlight(text, entities) {
    const chars = Array.from(String(text));
    const line = el("p", {});
    let at = 0;
    const plain = (from, to) => { if (to > from) line.appendChild(el("span", {}, chars.slice(from, to).join(""))); };
    for (const e of [...entities].sort((a, b) => a.start - b.start)) {
      if (!(e.start >= at && e.end > e.start && e.end <= chars.length)) continue;
      plain(at, e.start);
      line.appendChild(el("mark", {}, chars.slice(e.start, e.end).join(""), el("b", {}, e.label)));
      at = e.end;
    }
    plain(at, chars.length);
    return line;
  }

  const spacyPanels = {
    aspects(d) {
      const rows = list(obj(d.aspects, "aspects")[source], "aspects." + source);
      if (!rows.length) return [note("No aspects found for " + nameOf(source) + ".")];
      return [
        note("spaCy finds the aspects and opinion words; NLTK VADER scores the opinions. " + nameOf(source) + "."),
        el("div", {}, rows.map((a) => {
          const row = RL.stack(a.aspect, num(a.mentions) + " mentions, mean score " + num(a.mean_score), a);
          const examples = list(a.examples, "aspect examples");
          if (examples.length) {
            row.appendChild(el("details", {},
              el("summary", {}, "Examples for " + a.aspect + " (" + examples.length + ")"),
              el("ul", { class: "quotes" }, examples.map((x) => el("li", {}, el("p", {}, x.text),
                el("p", { class: "meta" }, nameOf(x.source) + " | opinion: " + x.opinion + " | score " + num(x.score)))))));
          }
          return row;
        })),
      ];
    },
    entities(d) {
      const ent = obj(d.entities, "entities");
      const top = list(obj(ent.top, "entities.top")[source], "entities.top." + source);
      return [
        note("spaCy " + (d.version || "") + ", model " + (d.model || "unknown") + ", " + num(d.ruler_patterns) + " custom ruler patterns."),
        el("div", { class: "columns" },
          el("div", {}, el("h3", {}, "Top entities: " + nameOf(source)),
            RL.bars(top.map((r) => ({ label: r.text, sub: r.label, value: r.count })), { label: "Top entities", empty: "No entities for this source." })),
          el("div", {}, el("h3", {}, "Entity types: all sources"),
            RL.bars(list(ent.labels, "entities.labels").map((r) => ({ label: r.label, sub: r.meaning, value: r.count })), { label: "Entity types" }))),
      ];
    },
    chunks(d) {
      const rows = list(obj(d.noun_chunks, "noun_chunks")[source], "noun_chunks." + source);
      return [note("Most frequent noun phrases, with counts. " + nameOf(source) + "."), termBars(rows, "Noun chunks")];
    },
    examples(d) {
      const rows = pick(list(d.examples, "examples"));
      if (!rows.length) return [note("No parse examples for " + nameOf(source) + ".")];
      return [
        note("Highlighted text is an entity, followed by its type. Open a token table to see lemma, part of speech and dependency."),
        el("ul", { class: "quotes" }, rows.map((x, index) => {
          const tokens = list(x.tokens, "example tokens");
          const byIndex = new Map(tokens.map((t) => [t.i, t.text]));
          const aspects = list(x.aspects, "example aspects");
          return el("li", {},
            highlight(x.text, list(x.entities, "example entities")),
            el("p", { class: "meta" }, nameOf(x.source) + " | " + (aspects.length
              ? "aspects: " + aspects.map((a) => a.aspect + " / " + a.opinion + " (score " + num(a.score) + ")").join("; ")
              : "no aspects found")),
            el("details", {}, el("summary", {}, "Token table for example " + (index + 1)),
              RL.table("Parse of example " + (index + 1), ["Token", "Lemma", "Part of speech", "Dependency", "Head"],
                tokens.map((t) => [t.text, t.lemma, t.pos, t.dep, byIndex.has(t.head) ? byIndex.get(t.head) : String(t.head)]))));
        })),
      ];
    },
    limitations(d) {
      const rows = list(d.limitations, "limitations");
      return [rows.length ? el("ul", {}, rows.map((text) => el("li", {}, text))) : note("No limitations were recorded.")];
    },
  };

  const LIBRARIES = { nltk: nltkPanels, spacy: spacyPanels };

  function draw(library) {
    for (const [key, render] of Object.entries(LIBRARIES[library])) {
      const body = document.querySelector('[data-panel="' + key + '"]');
      if (!body) continue;
      RL.clear(body);
      if (errors[library]) {
        body.appendChild(RL.status(errors[library], true, () => load(library)));
      } else if (!data[library]) {
        body.appendChild(RL.status("Loading data/" + library + ".json…"));
      } else {
        try {
          for (const node of render(data[library])) body.appendChild(node);
        } catch (error) {
          RL.clear(body).appendChild(RL.status("This panel could not be shown (" + error.message + ").", true));
        }
      }
    }
  }

  async function load(library) {
    errors[library] = null;
    data[library] = null;
    draw(library);
    try {
      data[library] = obj(await RL.fetchJSON("data/" + library + ".json"), library + ".json");
    } catch (error) {
      errors[library] = error.message;
    }
    draw(library);
  }

  function setSource(value) {
    source = value;
    draw("nltk");
    draw("spacy");
    const live = document.getElementById("filter-status");
    if (live) live.textContent = "Showing " + nameOf(source);
  }

  for (const input of document.querySelectorAll('input[name="source"]')) {
    input.addEventListener("change", () => { if (input.checked) setSource(input.value); });
    /* Browsers may restore the checked radio after a reload. */
    if (input.checked) source = input.value;
  }
  load("nltk");
  load("spacy");
})();
