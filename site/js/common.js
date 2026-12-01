/* Shared helpers. Data only ever reaches the page through textContent / text nodes. */
(function () {
  "use strict";
  const RL = (window.RL = window.RL || {});

  /* el("p", {class: "note"}, "text", childNode, ...) */
  RL.el = function (tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value !== null && value !== undefined && value !== false) node.setAttribute(key, String(value));
    }
    for (const child of children.flat()) {
      if (child === null || child === undefined || child === false) continue;
      /* Anything that is not a node becomes a text node, so markup in data stays text. */
      node.appendChild(typeof child === "object" ? child : document.createTextNode(String(child)));
    }
    return node;
  };

  RL.clear = function (node) {
    node.textContent = "";
    return node;
  };

  /* Throw a readable error when a field the contract promises is missing. */
  RL.list = function (value, name) {
    if (!Array.isArray(value)) throw new Error("missing list: " + name);
    return value;
  };
  RL.obj = function (value, name) {
    if (!value || typeof value !== "object") throw new Error("missing object: " + name);
    return value;
  };

  RL.num = function (value) {
    return typeof value === "number" && Number.isFinite(value) ? value.toLocaleString("en-US", { maximumFractionDigits: 4 }) : "n/a";
  };
  RL.pct = function (value) {
    return typeof value === "number" && Number.isFinite(value) ? (value * 100).toFixed(1) + "%" : "n/a";
  };

  RL.status = function (message, isError, retry) {
    const box = RL.el("div", { class: isError ? "status error" : "status", role: isError ? "alert" : "status" });
    box.appendChild(RL.el("div", {}, (isError ? "Error: " : "") + message));
    if (retry) {
      const button = RL.el("button", { type: "button" }, "Try again");
      button.addEventListener("click", retry);
      box.appendChild(button);
    }
    return box;
  };

  RL.fetchJSON = async function (path) {
    let response;
    try {
      response = await fetch(path, { cache: "no-cache" });
    } catch (error) {
      throw new Error("Could not load " + path + ". The site must be served over http, not opened as a file.");
    }
    if (!response.ok) {
      throw new Error("Could not load " + path + " (HTTP " + response.status + "). Run python pipeline/build.py to create it.");
    }
    try {
      return await response.json();
    } catch (error) {
      throw new Error(path + " is not valid JSON. Run the build again.");
    }
  };

  /* Horizontal bar list: [{label, sub, value, text}]. The value is always printed. */
  RL.bars = function (items, options) {
    const opts = options || {};
    if (!items.length) return RL.el("p", { class: "note" }, opts.empty || "Nothing to show.");
    const max = Math.max(...items.map((item) => Number(item.value) || 0), 0) || 1;
    return RL.el(
      "ol",
      { class: "bars", "aria-label": opts.label },
      items.map((item) => {
        const fill = RL.el("span", { class: opts.tone === "neg" ? "fill neg" : "fill" });
        fill.style.width = Math.max(0, ((Number(item.value) || 0) / max) * 100) + "%";
        return RL.el(
          "li",
          {},
          RL.el("span", { class: "bar-label" }, item.label, item.sub ? RL.el("small", {}, item.sub) : null),
          RL.el("span", { class: "track", "aria-hidden": "true" }, fill),
          RL.el("span", { class: "bar-value" }, item.text !== undefined ? item.text : RL.num(item.value))
        );
      })
    );
  };

  /* Positive / neutral / negative split, with the counts written out. */
  RL.stack = function (title, aside, counts) {
    const parts = [
      ["pos", "+ Positive", counts.positive],
      ["neu", "= Neutral", counts.neutral],
      ["neg", "− Negative", counts.negative],
    ];
    const total = parts.reduce((sum, part) => sum + (Number(part[2]) || 0), 0);
    const bar = RL.el("div", { class: "stack", "aria-hidden": "true" });
    for (const [tone, , count] of parts) {
      if (!count) continue;
      const segment = RL.el("span", { class: "seg " + tone });
      segment.style.flex = count + " 1 0";
      bar.appendChild(segment);
    }
    return RL.el(
      "div",
      { class: "stack-row" },
      RL.el("div", { class: "stack-title" }, RL.el("span", {}, title), aside ? RL.el("span", {}, aside) : null),
      bar,
      RL.el(
        "div",
        { class: "counts" },
        parts.map(([tone, name, count]) =>
          RL.el(
            "span",
            {},
            RL.el("span", { class: "key " + tone, "aria-hidden": "true" }),
            name + " " + RL.num(count) + (total ? " (" + RL.pct((Number(count) || 0) / total) + ")" : "")
          )
        )
      )
    );
  };

  RL.tiles = function (pairs) {
    return RL.el(
      "dl",
      { class: "tiles" },
      pairs.map(([name, value]) => RL.el("div", { class: "tile" }, RL.el("dt", {}, name), RL.el("dd", {}, value)))
    );
  };

  /* columns: ["Name", ...]; rows: arrays of cells; the first cell of a row is its header. */
  RL.table = function (caption, columns, rows) {
    return RL.el(
      "div",
      { class: "table-wrap", tabindex: "0", role: "region", "aria-label": caption },
      RL.el(
        "table",
        {},
        RL.el("caption", {}, caption),
        RL.el("thead", {}, RL.el("tr", {}, columns.map((name) => RL.el("th", { scope: "col" }, name)))),
        RL.el(
          "tbody",
          {},
          rows.map((row) =>
            RL.el(
              "tr",
              {},
              row.map((cell, index) =>
                index === 0 ? RL.el("th", { scope: "row" }, cell) : RL.el("td", { class: typeof cell === "number" ? "num" : null }, typeof cell === "number" ? RL.num(cell) : cell)
              )
            )
          )
        )
      )
    );
  };
})();
