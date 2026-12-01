# Delegation and acceptance

## Delegating (Claude Code subagents)
- Claude chooses a subagent from its `description`, so name the right role in each hand-off.
- Edits to an agent file are picked up within a few seconds for the next delegation (with some documented
  exceptions, such as directories added with `--add-dir`).
- Subagents can spawn their own subagents, up to three layers below the main conversation by default.
  Keep this project flat: experts do their own work (project choice).
- Give each hand-off its inputs, owned files and the matching section of `docs/contract.md` (project practice).

## Acceptance checks
1. `pip install -r requirements.txt` then `python pipeline/build.py` finishes.
2. `site/data/` holds `nltk.json`, `spacy.json`, `team.json`, `nltk_data.zip`; `site/py/live_nltk.py` exists.
3. JSON field names match the contract exactly.
4. Serve `site/` over HTTP and try the live analysis, including empty input.
5. Reject any number that cannot be traced to build output.

`build.py` imports both NLP modules before writing results, so one broken module stops the whole build.
`team.json` runs come from `docs/agent-runs.json`; if the file is missing the list is empty. Record only
agents that really ran.

## Sources
- https://code.claude.com/docs/en/sub-agents
- Local: `pipeline/build.py`, `docs/contract.md`, `.claude/skills/orchestration/SKILL.md`
