# Hand-off log (2026-11-30)

How the team ran: the main Claude Code session acted as the orchestrator. Each expert ran as a general-purpose
Claude Code subagent (model Sonnet) told to read and follow its file in `.claude/agents/`, its skills and the
contract. The netlify-engineer and meta-agent definitions were not run; the orchestrator did that work.

| Step | From → to | Deliverable | Verdict |
| --- | --- | --- | --- |
| 1 | orchestrator | `docs/contract.md`, `pipeline/build.py`, agents, skills, `netlify.toml` | Written before the experts started |
| 2 | orchestrator → research-lead, nltk-expert, spacy-expert, frontend-engineer | Launched in parallel against the contract | All four reported back |
| 3 | nltk-expert → orchestrator | NLTK analysis, live analysis, 13 tests | Accepted: tests rerun and passed |
| 4 | research-lead → orchestrator | Research notes, knowledge notes | Accepted: no change to Netlify settings needed (documentation check) |
| 5 | frontend-engineer → orchestrator | Web app | Accepted after a real-browser test (it had only been tested with a stub) |
| 6 | spacy-expert → orchestrator | spaCy analysis, 19 tests | Accepted: tests rerun and passed |
| 7 | orchestrator | Full build, 32 tests, browser test of all pages, live NLTK in Pyodide, 375 px width | Passed, no console errors |
| 8 | orchestrator → qa-engineer | Independent review | No blocker; seven labelling defects fixed (`docs/qa-report.md`) |
| 9 | orchestrator | Added the run record the QA report asked for | Done |
| 10 | orchestrator | Compared 32 sentences analyzed in the browser (NLTK 3.9.4) with the build code (3.10.4) | All 32 compound scores matched |
| 11 | orchestrator | First Netlify deploy, live test | **Defect:** "Analyze your own review" failed. Netlify's Linux build unpacked the VADER lexicon, so the browser zip lacked `vader_lexicon.zip`. Local tests and QA did not catch it. Fixed in `pipeline/build.py` with a test (`tests/test_build.py`) that fails without the fix |
| 12 | orchestrator | Retest of https://review-lens-nlp.netlify.app: live analysis, all source filters, Team and Resources pages, 375 px width | Passed, no console errors |

## Known issues left open
- The small spaCy model mislabels some words (for example "Boy" and "Filet" as people, "AZ" as an organization).
- "film" and "movie" are counted as separate aspects, and some opinion pairings are noisy.
- The browser runs the NLTK version bundled with Pyodide (3.9.4); the build uses 3.10.4.
- Only direct dependencies are pinned.
