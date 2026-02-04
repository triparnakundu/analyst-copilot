# Analyst Copilot — One-page project card (resume / interviews)

Use this structure when describing the project on your resume or in interviews.

---

## One-liner

**Unified Analyst Copilot:** Streamlit AI assistant that answers CRM questions, summarizes reports, generates SQL + charts, runs doc RAG, detects trends, and recommends next steps. Supports free local (Ollama) and GPT-4o mini models.

---

## Use case

- **CRM Q&A:** Analysts ask natural-language questions (e.g. “Top 5 opportunities in EMEA?”, “How much pipeline do Mid-Market reps own?”). The agent uses CRM data + team metadata and returns concise answers with numbers.
- **Report summarization:** Upload or select a report; get a short summary, highlights, risks, and recommended next steps.
- **SQL + visualization:** Copilot writes SQL against a generated SQLite DB, runs it, renders interactive tables/charts, and explains the results.
- **Docs Q&A (RAG):** Retrieves relevant chunks from markdown reports/docs and answers with citations.
- **Dashboard:** Visualizes pipeline/ARR metrics, trend analysis, and usage telemetry.

---

## Data

- **CRM-style dataset:** Accounts, opportunities (stage, amount, region, owner), activities. Stored as CSVs; no external CRM API.
- **Sample reports:** Markdown pipeline and ARR reports used for summarization and suggestion context.

---

## Evaluation

- **Usage tracking:** Log interactions (Q&A, summarization, suggestions, SQL, docs).
- **Dashboard metrics:** Pipeline/ARR, trend chart, usage counts, average response length.
- **Resume angle:** “Measured accuracy/relevance, SQL success, doc citation coverage, and usage telemetry to prove impact on analyst workflow.”

---

## Impact / why it matters for analysts

- **Time to insight:** Automates the loop from question → SQL/analysis → visualization → next action.
- **Consistency:** Same LLM scaffold powers Q&A, SQL summaries, report highlights, and doc answers.
- **Flexible cost:** Runs entirely on Ollama for free or switches to GPT-4o mini via env var.

---

## Tech (keep it short)

- **Stack:** Streamlit, Pandas, Plotly, SentenceTransformers, SQLite, Ollama/OpenAI.
- **No paid APIs required:** Ollama-only mode; optional GPT-4o mini upgrade.

---

## Suggested resume bullet

*Designed and built an AI analytics copilot (Streamlit) for CRM Q&A, report summarization, auto-SQL/visualization, doc RAG, and trend detection; used the Maven CRM dataset + internal reports; implemented evaluation logging and dashboards; supported both Ollama (free) and GPT-4o mini models to automate analyst workflows end-to-end.*
