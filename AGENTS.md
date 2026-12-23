# Contributor guide

Use English for code, comments, documentation and commits. Keep UI messages available in English and Vietnamese. Use only invented examples in tests, datasets, reports and screenshots. Do not commit documents, local history, credentials, models or environments.

Run `python -m pytest -q`, `ruff check .` and `ruff format --check .` before a release. Regenerate benchmark reports when matching changes. Keep held-out evaluation independent of training and tuning. Keep named skills as the only scoring inputs and never interpret a match as a hiring probability. Avoid network calls from analysis paths.
