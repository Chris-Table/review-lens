# Claude Code subagent and skill files

## Subagents: `.claude/agents/<name>.md`
- YAML frontmatter, then the system prompt in Markdown.
- Required: `name`, `description`. Optional fields include `tools`, `disallowedTools`, `model`,
  `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `effort`,
  `isolation`, `color`.
- `model`: `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit`.
- `skills` preloads the full content of those skills into the subagent at startup.
- Precedence: managed settings, `--agents` flag, project `.claude/agents/`, `~/.claude/agents/`, plugins.
- Best practice: one focused job, a description that singles out the agent, only the tools it needs,
  files kept in version control.

## Skills: `.claude/skills/<skill-name>/SKILL.md`
- Frontmatter then instructions. `description` is recommended; `name` is optional.
- `description` plus `when_to_use` is truncated at 1,536 characters in the skill listing.
- Normally only descriptions are in context; the body loads when the skill is used.
- Supporting files may sit beside `SKILL.md` and should be referenced from it. Keep it under 500 lines.
- `context: fork` runs a skill in a subagent without conversation history.

## Project-specific traps (`team()` in `pipeline/build.py`)
The frontmatter parser is hand-written, not YAML:
- Every line starting with two spaces and `- ` is counted as a **skill**. Do not write `tools` or other
  fields as block lists; use one line.
- Other values must fit on one `key: value` line.
- `name`, `model`, `description` must exist, or the build fails.
- The first body line must be `# DisplayName (agent-name)`; personality needs `**Personality:**`.
- Notes are listed from `knowledge/<name>/*.md`, so the folder must match `name`.

## Sources
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- Local: `pipeline/build.py`
