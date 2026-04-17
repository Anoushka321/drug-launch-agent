# Drug Launch Intelligence Agent

An autonomous AI agent that monitors FDA approvals, clinical trial pipelines, and pharma industry news — then generates a weekly competitive intelligence brief using Claude.

## What it does

- Pulls live data from the **FDA API**, **ClinicalTrials.gov API**, and **pharma RSS feeds**
- Stores everything in a local **SQLite database**
- Uses a **LangChain agent** with tool-calling to query data, search the web, and summarize findings
- Generates a structured **weekly brief** (Markdown + PDF) every Monday via GitHub Actions
- Provides a **Streamlit dashboard** for interactive exploration and natural language Q&A

## Project structure

```
drug-launch-agent/
├── app.py                        # Streamlit dashboard
├── agent.py                      # LangChain orchestrator + tools
├── brief_generator.py            # Weekly brief writer (MD + PDF)
├── db.py                         # SQLite schema + query helpers
├── scheduler.py                  # Full pipeline runner
├── collectors/
│   ├── fda.py                    # FDA drug approvals collector
│   ├── trials.py                 # ClinicalTrials.gov collector
│   └── news.py                   # RSS news feed collector
├── briefs/                       # Auto-generated weekly briefs
├── requirements.txt
├── .env.example
└── .github/workflows/
    └── weekly_run.yml            # GitHub Actions cron job
```

## Quickstart

### 1. Clone and install

```bash
git clone https://github.com/yourusername/drug-launch-agent.git
cd drug-launch-agent
pip install -r requirements.txt
```

### 2. Set up your API key

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

### 3. Run the pipeline (seeds the database + generates first brief)

```bash
python scheduler.py
```

### 4. Launch the dashboard

```bash
streamlit run app.py
```

## Deploy on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app → point to `app.py`
3. Add `ANTHROPIC_API_KEY` in the Secrets section
4. Add `ANTHROPIC_API_KEY` as a GitHub Actions secret for the weekly scheduler

## Agent tools

| Tool | What it does |
|------|-------------|
| `query_database(sql)` | Runs SQL against local SQLite — FDA, trials, news tables |
| `search_web(query)` | Live DuckDuckGo search for very recent events |
| `summarize_text(text)` | Uses Claude Haiku to condense verbose results |

## Data sources

| Source | Data | Update frequency |
|--------|------|-----------------|
| FDA API (openfda.gov) | Drug approvals, NDA/BLA submissions | Weekly |
| ClinicalTrials.gov API v2 | Trial status, phase, sponsor | Weekly |
| Pharma RSS feeds | Press releases, industry news | Weekly |

## Business impact

This agent automates competitive intelligence work that would take a pharma analyst 3-5 hours per week — monitoring approvals, tracking competitor pipelines, and synthesizing findings into an executive-ready brief.

## Sample questions to ask the agent

- "What oncology drugs were approved in the last 30 days?"
- "Which Phase 3 trials are completing this quarter?"
- "Summarize the competitive landscape for GLP-1 receptor agonists"
- "Are there any new rare disease approvals from small biotechs?"
