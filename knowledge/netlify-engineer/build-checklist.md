# Netlify build checklist

## Facts
- Build image: Ubuntu 24.04. Python set by `PYTHON_VERSION`, `runtime.txt` (`x.y`, no newline) or `Pipfile`.
- `requirements.txt` is installed with pip. `netlify.toml` overrides matching UI settings.
- Current config (`PYTHON_VERSION = "3.13"`, spaCy 3.8.18, NLTK 3.10.4, model 3.8.0): no required change
  found on 2026-11-30. Not yet proven by a deploy.
- Functions: TypeScript, JavaScript, Go (Lambda-compatible mode, deprecated from 1 July 2027). No Python
  listed. This project uses no functions.

## Check in the first deploy log
1. Python reported is 3.13.x and the build image is Noble.
2. pip installs wheels; no package is compiled from source (spaCy, thinc, blis).
3. The `en_core_web_sm` wheel downloads from GitHub.
4. NLTK downloads succeed; watch for `pathsec` warnings, skipped data roots or refused proxy fetches.
5. "Site data written to" appears and `site/data/` files are served.

## If it fails
- Retry the deploy with the build cache cleared.
- A refused NLTK proxy fetch has a documented switch, `NLTK_ALLOW_PROXIED_URLOPEN=1`; set it only if the
  log shows that exact refusal and the proxy is trusted.
- Report the exact log line to the orchestrator before changing pins.

## Sources
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/
- https://docs.netlify.com/build/configure-builds/file-based-configuration/
- https://docs.netlify.com/build/functions/lambda-compatibility/?fn-language=go
- https://raw.githubusercontent.com/nltk/nltk/develop/ChangeLog
