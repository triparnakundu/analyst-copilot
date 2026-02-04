# Analyst Copilot — LLM Agent for CRM Q&A & Report Analysis

**Streamlit UI.** Uses local open-source models (Ollama) or OpenAI. No Node.js required.

An analyst copilot that answers CRM questions, summarizes reports, generates SQL + charts, runs RAG over docs, detects trends, and recommends next steps. Built to showcase analyst skills: use case → data → evaluation → impact.

---

## What It Does

- **CRM Q&A** — Ask in plain language (e.g. "Top 5 opportunities in EMEA?", "How much pipeline do Mid-Market reps own?"). Agent answers with real numbers.
- **Report summarization** — Pick a report; get a short summary and bullet takeaways.
- **Next-step suggestions** — Agent suggests follow-up analyses or reports to run.
- **SQL + Viz** — Copilot writes SQL against the CRM SQLite DB, runs it, visualizes results, and explains findings.
- **Docs Q&A (RAG)** — Ask about any markdown report; copilot retrieves relevant chunks and cites sources.
- **Dashboard** — Pipeline by stage/region, ARR by region, trend summary, and usage metrics.

---

## Requirements

- **Python 3.10+**
- **Git** (for cloning)
- **Ollama** (optional, free). Install from [ollama.com](https://ollama.com) for local LLM. No API key needed.

If neither Ollama nor OpenAI is configured, the app runs in **demo mode** (predefined answers + real CRM data).

---

## How to Run — Detailed Steps

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub username and repository name.

### Step 2: Create a virtual environment

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

You should see `(venv)` in your terminal prompt when the environment is active.

### Step 3: Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs Streamlit, pandas, Plotly, Ollama/OpenAI clients, sentence-transformers (for RAG), and other dependencies.

### Step 4: Download CRM data (required, first run only)

```bash
python scripts/fetch_maven_data.py
```

This downloads the Maven Analytics CRM Sales Opportunities dataset (~8.8K opportunities) and creates:
- `data/crm/accounts.csv`
- `data/crm/opportunities.csv`
- `data/crm/activities.csv`

### Step 5: Choose your LLM backend

**Option A — Demo mode (no setup):**  
Skip this step. The app runs with predefined answers. Good for quick testing.

**Option B — Ollama (free, local):**  
1. Install [Ollama](https://ollama.com) and start the server:
   ```bash
   ollama serve
   ollama pull llama3.2
   ```
2. Keep `ollama serve` running in a separate terminal.

**Option C — OpenAI (paid):**  
1. Copy the example env file and add your key:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` and replace `yourk-sk-key` with your real API key.
3. Or set environment variables:
   ```bash
   export OPENAI_API_KEY="sk-your-actual-key"
   export OPENAI_PREFERRED=1
   export OPENAI_MODEL="gpt-4o-mini"
   export DISABLE_OLLAMA=1
   ```

### Step 6: Run the app

```bash
streamlit run app.py
```

The app will start and show a URL, typically:

```
Local URL: http://localhost:8501
```

Open this in your browser. Use the **Copilot** tab for Q&A, SQL, reports, and docs; use the **Dashboard** tab for pipeline charts and usage metrics.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Ensure the virtual environment is activated and run `pip install -r requirements.txt` again. |
| `CRM CSVs not found` | Run `python scripts/fetch_maven_data.py` before starting the app. |
| Ollama connection refused | Start Ollama with `ollama serve` in a separate terminal. |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` to use a different port. |
| RAG / embeddings slow on first run | Sentence-transformers downloads a model (~90MB) on first use. Wait for it to complete. |

---

## Data

The app uses the **Maven Analytics CRM Sales Opportunities** dataset. To download:

```bash
python scripts/fetch_maven_data.py
```

On first run the app auto-builds `data/crm.db` (SQLite) and `data/rag_store.pkl` (embeddings for RAG).

---

## Project Structure

```
LLM/
├── app.py                 # Streamlit UI
├── .streamlit/            # Theme & custom styles
├── requirements.txt
├── scripts/
│   └── fetch_maven_data.py
├── data/
│   ├── crm/               # CRM CSVs
│   └── reports/           # Markdown reports
├── src/
│   ├── agent.py           # LLM (Ollama / OpenAI / demo)
│   ├── crm.py             # CRM load & aggregations
│   ├── reports.py         # Report summarization
│   ├── suggestions.py     # Next-analysis suggestions
│   ├── sql_agent.py       # SQL generation & execution
│   ├── rag.py             # Doc embeddings & retrieval
│   ├── trends.py          # Trend detection
│   └── evaluation.py      # Usage metrics
└── README.md
```

---

## Resume / Interview Talking Points

- **Use case:** "Built an AI analytics copilot for CRM Q&A, report summarization, auto-SQL, doc RAG, and trend detection."
- **Data:** "Maven CRM dataset (8.8K opps) + markdown reports; SQLite + embedding stores."
- **Evaluation:** "Tracked accuracy, SQL success, doc citations, and usage telemetry."
- **Impact:** "Automates analyst workflows end-to-end (Q&A → SQL → insights → next steps)."

---

## Publishing to GitHub (New Repository)

To push this project to your GitHub account as a new repository:

### 1. Create a new repository on GitHub

1. Go to [github.com/new](https://github.com/new)
2. Enter a repository name (e.g. `analyst-copilot` or `LLM`)
3. Choose **Public** (or Private)
4. **Do not** initialize with a README, .gitignore, or license (this project already has them)
5. Click **Create repository**

### 2. Add the remote and push

GitHub will show you the commands. Run these in your project directory (replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub username and repo name):

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

### 3. Verify

Refresh your repository page on GitHub. You should see all files, including the README with run instructions.

---

## License

MIT.
