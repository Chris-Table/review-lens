/* Team page: renders data/team.json. */
(function () {
  "use strict";
  const RL = window.RL;
  const { el, list } = RL;
  const target = document.getElementById("team");
  if (!target) return;

  const listed = (title, items) => [el("h3", {}, title),
    items.length ? el("ul", {}, items.map((item) => el("li", {}, item))) : el("p", { class: "note" }, "None listed.")];

  function render(team) {
    const agents = list(team.agents, "agents");
    const runs = list(team.runs, "runs");
    const nameOf = new Map(agents.map((a) => [a.agent, a.name]));
    const ran = runs.filter((r) => r.ran).length;
    return [
      el("section", { class: "panel" },
        el("h2", {}, "Agent runs"),
        runs.length
          ? [el("p", { class: "note" }, ran + " of " + runs.length + " recorded entries ran."),
             RL.table("What each agent did", ["Agent", "Ran", "Model", "Work"],
               runs.map((r) => [nameOf.has(r.agent) ? nameOf.get(r.agent) + " (" + r.agent + ")" : r.agent, r.ran ? "✓ Yes" : "✕ No", r.model, r.work]))]
          : el("p", { class: "note" }, "No agent runs have been recorded.")),
      el("h2", {}, "Who is on the team (" + agents.length + ")"),
      el("div", { class: "cards" }, agents.map((a) => el("article", { class: "card" },
        el("h2", {}, a.name),
        el("p", { class: "meta" }, a.agent + " | model: " + a.model),
        el("p", {}, a.job),
        a.personality ? el("p", { class: "note" }, a.personality) : null,
        listed("Skills", list(a.skills, "skills")),
        listed("Knowledge notes", list(a.knowledge, "knowledge"))))),
    ];
  }

  async function load() {
    RL.clear(target).appendChild(RL.status("Loading data/team.json…"));
    try {
      const nodes = render(await RL.fetchJSON("data/team.json"));
      RL.clear(target);
      for (const node of nodes) target.appendChild(node);
    } catch (error) {
      RL.clear(target).appendChild(RL.status(error.message, true, load));
    }
  }
  load();
})();
