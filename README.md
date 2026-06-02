# Executive Meeting Summarizer
## Executive Meeting Summarizer

Executive Meeting Summarizer converts meeting transcripts and audio recordings into concise executive reports, extracts action items and decisions, scores sentiment, and supports exporting to Markdown, JSON, HTML, Notion, Jira, and email.

Features
- Transcript ingestion (paste, upload text, or upload audio)
- Local LLM support via Ollama (defaults to `gemma4`)
- Whisper-based audio transcription (optional; requires `openai-whisper` and `ffmpeg`)
- Structured `MeetingSummary` dataclass and formatters (`to_markdown`, `to_json`, `to_html`)
- Exporters: save to file, Notion pages, create Jira issues, send HTML email
- Streamlit-based Web UI for interactive use
- CLI for scripted runs: `main.py`
- Unit and integration tests (pytest) with mocked external services

Quickstart
1. Create and activate a virtual environment, then install dependencies:

```bash
bash setup.sh    # creates ./venv and installs requirements
source venv/bin/activate   # on Windows use: .\venv\Scripts\activate
```

2. Start Ollama (local LLM server) and pull the recommended model:

```bash
ollama serve
ollama pull gemma4
```

3. Run the Streamlit web UI:

```bash
streamlit run src/web/ui.py
# or use the helper script:
./run_web.sh
```

Environment variables & Integrations
Set integrations only when you intend to use them. Store secrets securely (do NOT commit `.env` to git). Example variables (use a `.env` file or your CI secrets):

- `SMTP_USER` — SMTP username (e.g. Gmail address)
- `SMTP_PASSWORD` — SMTP password (Gmail: App Password recommended)
- `EMAIL_TO` — Default comma-separated recipients for quick tests
- `NOTION_TOKEN` — Notion integration token
- `NOTION_DATABASE_ID` — Notion database id
- `JIRA_URL` — Jira instance URL (e.g. `https://your-domain.atlassian.net`)
- `JIRA_EMAIL` — Jira account email
- `JIRA_TOKEN` — Jira API token

Gmail App Password (recommended): enable 2FA and create an App Password for SMTP in Google Account > Security > App passwords. Use `SMTP_USER` = your Gmail and `SMTP_PASSWORD` = app password.

CLI Usage

```bash
python main.py data/summaries/sample-speech-1m.txt --format markdown json --email you@example.com
```

Testing
- Run unit tests: `pytest -q`
- Manual web test instructions: `tests/manual_web_test.md`

Contributing & License
- Add features via PRs. Please avoid committing secrets. The project includes a `setup.sh` for local dev convenience.
- (Add license file – MIT recommended)

CI
- Consider enabling GitHub Actions to run tests on push. A recommended workflow lives in `.github/workflows/python-tests.yml`.

Support
- For issues, open a GitHub issue after I create the remote repository.


## Screenshot

UI is ready. To view the app, run Streamlit and open http://localhost:8501. (Add a screenshot here after launching the app.)

