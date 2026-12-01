# ReviewLens: customer review analyzer

NLP final project: NLTK and spaCy in one static app on Netlify.

## Team
Agents are in `.claude/agents/`, shared skills in `.claude/skills/`, reference notes in `knowledge/<agent>/`.
See `docs/expert-roster.md` and `docs/agent-brains.md`. Every agent reads its knowledge folder before answering.

## Rules
- Follow `docs/contract.md`. Edit only the files your role owns.
- Netlify runs Python only at build time. No server, no API keys.
- Report measured results and failures honestly.

## Build
`pip install -r requirements.txt` then `python pipeline/build.py`, then serve `site/`.
