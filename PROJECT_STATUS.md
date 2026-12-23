# CareerMatch AI development status

**v1.0.0 · [Source](https://github.com/Khai17635/careermatch-ai/tree/v1.0.0) · [Continuous integration](https://github.com/Khai17635/careermatch-ai/actions)**

| Phase | Delivered | Local verification |
| --- | --- | --- |
| 1 | Package setup, size limits, PDF, DOCX, TXT and bilingual sections | 9 tests passed after correcting the synthetic PDF font |
| 2 | Controlled vocabulary, requirement groups and five scoring configurations | 14 tests passed, then a real CPU MiniLM smoke run |
| 3 | Ranking, evidence review, comparison, practice schedules, exports and optional SQLite summaries | 16 tests passed |
| 4 | FastAPI, OpenAPI and eight Streamlit views | 19 tests passed after resolving the UI test path |
| 5 | Seeded bilingual synthetic benchmark with isolated processes | 21 tests passed and all five methods measured |
| 6 | UI flows, privacy checks, model availability, screenshots, packaging and release documentation | 25 tests passed with weights. Baseline environment passed 24 and skipped the optional inference test |

## Release checks

- Windows 10 x64, Python 3.12, CPU only. The isolated environment leaves the machine's existing Python installation in place.
- Ruff lint and formatting, dependency consistency, FastAPI TestClient, Streamlit AppTest and local wheel build checked. Set `CAREERMATCH_TEST_MODEL=1` in the shell to include the real inference test after installing the semantic extra and weights.
- Chrome captured four live dashboard pages in a fresh session. The analyzer was also checked for horizontal page overflow at a 390 px viewport.
- Reviewed staged paths, text and screenshots for private information, secrets and incomplete implementations. Local environments, credentials, history, original documents, model weights and generated distributions stay out of Git. The only profile data in the repository is fictional.
- GitHub Actions checks Windows and Linux builds. The table above records local results. Check the linked workflow runs for hosted results.

## Scope and remaining limitations

This release supports personal exploration and manual review. Section headings and the skill catalog are finite. PDF scans require external OCR. Summary deletion applies to local SQLite rows only. Benchmark results reflect the public synthetic family labels. Independent, consented data would be necessary to measure effectiveness in real use. See the [evaluation report](reports/EVALUATION.md) and [usage guide](README.md).
