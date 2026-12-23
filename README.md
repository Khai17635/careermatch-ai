# CareerMatch AI — Intelligent Resume Matching & Skill Gap Analysis

**English and Vietnamese · Windows · CPU-only · Local by default**

Compare a resume against your own job descriptions, review the skills behind each score and schedule practice for missing skills. The Streamlit app and FastAPI service share a Python engine. You can run either independently. No account, GPU, Docker, paid API or remote inference service is required.

**Scores describe skill overlap on a heuristic 0–100 scale. They do not predict hiring outcomes or reproduce an official ATS score.** A skill absent from the extracted text may still be part of your experience.

![Job matching dashboard showing a synthetic analyst profile](docs/screenshots/matching.png)

[Vietnamese analyzer](docs/screenshots/analyzer.png) · [Ranked opportunities](docs/screenshots/ranking.png) · [Evaluation dashboard](docs/screenshots/evaluation.png) · [Benchmark methodology and results](reports/EVALUATION.md) · [Release status](PROJECT_STATUS.md)

## Windows quick start

Use 64-bit Python 3.12. Clone the repository in PowerShell or open PowerShell in an extracted source ZIP and skip the first two commands.

```powershell
git clone https://github.com/Khai17635/careermatch-ai.git
Set-Location careermatch-ai
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [the local dashboard](http://127.0.0.1:8501). Use Ctrl+C to stop. If you already have the prepared environment, only the final command is needed. A 32-bit Python installation cannot use the selected Windows wheels. Install a 64-bit interpreter separately or use `uv venv --python 3.12` followed by `uv pip install -e ".[dev]"`. For a smaller runtime, install `-e .` without the development extra.

Start in demo mode with fictional data. Choose **English** or **Tiếng Việt** from the sidebar. On narrow screens, open the sidebar with the menu in the top left.

| Page | Workflow |
| --- | --- |
| Resume Analyzer | Expand the editor, choose a file and click **Read file**, or paste text and select **Use this resume**. Check detected skills, section text and suggestions against the source. |
| Job Matching | Add a title and description or import one file per job. Use separate lines headed `Required` and `Preferred` or `Yêu cầu` and `Ưu tiên`. Choose a role and method. Export the breakdown, checks and roadmap as JSON. |
| Job Recommendations | Rank the loaded openings and export the ordered list. Demo openings disappear when you switch to your own resume. There is no external job feed. |
| Skill Gap Analysis | Inspect the matched and missing groups by priority. Check unusual wording manually. |
| Career Roadmap | Set hours available per week. Eight practice hours per missing required skill and four per preferred skill are editable in the engine. These are planning estimates. |
| Resume Comparison | Supply version B as a document or text. Both versions use the same target, method and IDF reference. Review the delta and skill changes before editing. |
| Evaluation Dashboard | Explore measured results and download the JSON. The bundled report includes the optional model even when it is absent locally. |
| Settings & History | Opt in, then save individual summaries from Job Matching. Delete one or all summaries. Clear session separately to reset inputs. |

Use UTF-8 or BOM-marked UTF-16 TXT, standard DOCX body paragraphs and tables, or unlocked text PDFs of up to 30 pages. The limit is 5 MiB and 60,000 extracted characters per document. The UI accepts up to 44 custom jobs plus six sample roles in demo mode. OCR, scanned pages, some text boxes, headers, footers and complex PDF reading orders are outside the parser's scope.

## Architecture

```mermaid
flowchart LR
  U[Streamlit UI] --> D[Document parsers]
  A[FastAPI] --> D
  D --> N[Section parser and bilingual skill catalog]
  N --> Q[Evidence checks]
  N --> M[Skill matching engine]
  M --> R[Rankings and gaps]
  R --> L[Practice plan and comparison]
  Q --> X[JSON reports]
  L --> X
  U -->|Manual numeric summary| S[(SQLite)]
  E[Synthetic evaluation] --> M
```

```mermaid
flowchart TD
  C[Canonical resume skills] --> K[Weighted overlap]
  J[Required and preferred job skills] --> K
  C --> T[Fixed vocabulary TF-IDF]
  J --> T
  C --> O[Optional multilingual MiniLM]
  J --> O
  T --> TC[Cosine]
  O --> OC[Cosine]
  K --> H[Selected score and component weights]
  TC --> H
  OC --> H
```

## Scoring and limits

- A controlled [skill dictionary](src/careermatch/skills.py) recognizes bilingual terms, aliases and punctuation such as C++, C# and Node.js. Word boundaries keep Java distinct from JavaScript. Unmarked job skills default to required. Required mentions take priority over repeated preferred mentions.
- Keyword coverage equals `(2 × matched required + matched preferred) / (2 × required + preferred)`. A resume listing only SQL against required SQL and preferred Excel scores 66.67 by this method.
- TF-IDF uses one feature per unique canonical skill, a fixed set of independent reference lists, smoothed IDF, L2 normalization and cosine. Extra skills can reduce cosine. Neither user documents nor evaluation rows are used for fitting.
- Semantic mode encodes sorted canonical skill names with the quantized ONNX export of a multilingual Sentence Transformer, mean-pools tokens in chunks of up to 12 skills and averages chunk vectors. Cosines are clipped to [0, 1]. This approach intentionally discards free-form context.
- Hybrid uses 65% keyword and 35% TF-IDF. Hybrid + semantic uses 55%, 25% and 20% respectively. Components are combined before final rounding. Empty detected skill sets yield zero. Ranking preserves input order on ties.
- Names, age, gender, nationality, contact details, education, school prestige and years of experience are never scoring features. Only skill identifiers reach the scorers. Common labeled personal lines, emails and URLs are filtered. A word matching a skill in unrelated prose can still trigger a false positive. Remove personal details and review the detected skills first.
- Section checks look for recognized headings, a numeric outcome cue and overlap between the skill list and work examples. They cannot validate truth, proficiency, complex negation or occupational eligibility. Suggestions are prompts to verify evidence. Never add invented achievements.

## Local API

```powershell
.\.venv\Scripts\python.exe -m uvicorn careermatch.api:app --host 127.0.0.1 --port 8000 --workers 1
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or the [OpenAPI schema](http://127.0.0.1:8000/openapi.json). Swagger UI may fetch its browser assets from a CDN. Local requests work offline. In a second PowerShell window run

```powershell
$body = @{
    resume = "Skills: Python, SQL"
    job = @{ title = "Data Analyst"; description = "Required: SQL, Excel; Preferred: Python" }
    method = "hybrid"
    hours = 4
    lang = "en"
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/match -ContentType "application/json" -Body $body
```

| Method and path | Input and result |
| --- | --- |
| GET `/health` | Process health |
| POST `/parse` | Multipart `file` returns extracted text |
| POST `/analyze` | JSON `resume`, optional `lang` returns original sections, skills and checks |
| POST `/match` | The example above returns the complete skill report |
| POST `/rank` | `resume`, `jobs` array of 1–50 job objects and optional `method` |
| POST `/compare` | Match request plus `second` resume text |

Use `keyword`, `tfidf`, `hybrid`, `semantic` or `hybrid_semantic`. Invalid inputs return 422. Unavailable semantic inference returns 503. The API has no history endpoints and never saves a submission.

## Optional CPU semantic model

The primary path needs no weights. For an AVX2-capable Windows CPU, install the optional inference libraries and explicitly download the pinned [multilingual MiniLM checkpoint](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). The script requests public model metadata, the tokenizer and a quantized ONNX file. No document text is sent. Keep these files local.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[semantic]"
.\.venv\Scripts\python.exe scripts/download_model.py
```

Restart the application and choose a semantic method. The installer targets `models/minilm`. Use `CAREERMATCH_MODEL` to read a different local copy. Inference uses one CPU thread and one sequence per call. The loaded session is reused until process exit. On a memory-constrained machine, run only the UI or API, keep Hybrid selected and restart after trying semantic mode to release model memory.

## Privacy

Use this on a trusted single-user machine. Both services bind to loopback by default in the documented commands. There is no authentication or isolation between local users of the same history file. Do not expose either server to a network. Only process trusted files. Upload handling may use temporary storage. Original text appears in the analyzer and parsing responses. Browser downloads, backups and OS caches are outside the deletion controls.

History is off by default. Manual saves contain a timestamp, generated ID, scoring method, score and total matched and missing counts. The local SQLite database is unencrypted. Job titles including imported file stems and detected skill names appear in exports. Review exports before sharing. See [.env.example](.env.example) for shell variables. No automatic dotenv loading is performed.

## Reproduce and test

Run from the repository root with the development dependencies installed.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m evaluation.dataset
.\.venv\Scripts\python.exe -m evaluation.benchmark
.\.venv\Scripts\python.exe -m build --wheel
```

Add `--semantic` to the benchmark command after installing the optional model to include all five methods. A run replaces `reports/benchmark.json`. Timing and memory vary. To regenerate screenshots, install Playwright with `python -m pip install playwright` in the active environment, install Chrome and run `python scripts/screenshots.py`. It uses a fresh session and synthetic data.

GitHub Actions runs lint, tests, a baseline benchmark and a wheel build on Windows and Linux. Version tags also package a source ZIP and wheel as workflow artifacts. The wheel contains the library and API. Use the repository or source ZIP for the dashboard, evaluation, scripts and screenshots.

## License

[MIT](LICENSE) applies to the project code. Third-party libraries and optional model files retain their own licenses.
