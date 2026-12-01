# Expert roster

Decision: everything runs on Netlify. NLTK and spaCy process the dataset at build time; NLTK also runs in the
browser through Pyodide. There is no server or database, so there is no backend or database role.

| Agent | One-line job | Skills |
| --- | --- | --- |
| orchestrator | Plans the work, fixes the interfaces, hands tasks to experts and accepts or rejects results. | orchestration, interface-contract, cite-sources |
| meta-agent | Creates and maintains the agent and skill definitions. | agent-maintenance, cite-sources |
| research-lead | Researches the use case, the dataset and the platform limits from official documentation. | cite-sources, netlify-static-deploy |
| nltk-expert | Builds the NLTK part: tokenizing, stopwords, VADER sentiment, frequencies, collocations, live browser analysis. | nltk-sentiment, nltk-text-stats, pyodide-live, evaluation-honesty, interface-contract, cite-sources |
| spacy-expert | Builds the spaCy part: named entities, EntityRuler, noun-chunk aspects, dependency parsing. | spacy-entities, spacy-aspects, evaluation-honesty, interface-contract, cite-sources |
| frontend-engineer | Builds the static web app and the Pyodide loader. | static-ui, pyodide-live, interface-contract, cite-sources |
| netlify-engineer | Configures the Netlify Python build and publish folder. | netlify-static-deploy, cite-sources |
| qa-engineer | Tests the pipeline, the numbers and the web app, and reviews the other experts' work. | evaluation-honesty, static-ui, netlify-static-deploy, interface-contract |

## Shared skills
| Skill | Agents |
| --- | --- |
| orchestration | orchestrator |
| interface-contract | orchestrator, nltk-expert, spacy-expert, frontend-engineer, qa-engineer |
| cite-sources | orchestrator, meta-agent, research-lead, nltk-expert, spacy-expert, frontend-engineer, netlify-engineer |
| agent-maintenance | meta-agent |
| nltk-sentiment | nltk-expert |
| nltk-text-stats | nltk-expert |
| spacy-entities | spacy-expert |
| spacy-aspects | spacy-expert |
| pyodide-live | nltk-expert, frontend-engineer |
| static-ui | frontend-engineer, qa-engineer |
| netlify-static-deploy | research-lead, netlify-engineer, qa-engineer |
| evaluation-honesty | nltk-expert, spacy-expert, qa-engineer |
