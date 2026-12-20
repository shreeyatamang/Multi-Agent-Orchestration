# Multi-Agent Research Orchestrator

A multi-agent system built with LangGraph. A **supervisor** delegates work to a **researcher** (web search) and a **writer**, remembers past reports, and **pauses for human approval** before anything is saved. Tasks run in the background through a queue and are controlled from a web UI.


## Architecture

```
Streamlit UI ──► FastAPI ──► Redis (queue) ──► Celery worker ──► LangGraph agents
                                                                      │
                                    ┌─────────────────────────────────┤
                                    ▼                                 ▼
                         Postgres (task state)              ChromaDB (long-term memory)
```

```
START ► supervisor ─► researcher ─┐
            ▲   │                 │
            │   └─► writer ─► approval ─► (approve) ─► save to memory ─► END
            └───────────────────┘             │
                                              └─► (feedback) ─► writer
```

## Features

- **Supervisor delegation:** one agent decides who works next; workers never talk to each other directly.
- **Tool use:** the researcher searches the web (DuckDuckGo via `ddgs`).
- **Short-term memory:** every step of a task is checkpointed to Postgres, so a task can pause and resume.
- **Long-term memory:** approved reports are stored in ChromaDB and recalled by meaning for related future tasks.
- **Human-in-the-loop:** the graph pauses on the finished report. You approve it or type feedback for a rewrite.
- **Background jobs:** Celery + Redis keep the API responsive while agents work.

## Tech stack

| Layer | Tool |
|---|---|
| Orchestration | Python, LangGraph |
| LLM | Groq (free tier), swappable in `app/llm.py` |
| Short-term memory | PostgreSQL (Neon) |
| Long-term memory | ChromaDB |
| Queue | Redis (Upstash) + Celery |
| API | FastAPI |
| Frontend | Streamlit |

## Setup

**Requirements:** Python 3.10+, and free accounts at [Groq](https://console.groq.com), [Neon](https://neon.tech) and [Upstash](https://upstash.com).

```powershell
git clone https://github.com/shreeyatamang/Multi-Agent-Orchestration.git
cd Multi-Agent-Orchestration
python -m venv .venv
.\.venv\Scripts\Activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values:

```
GROQ_API_KEY=your-key-here
LLM_PROVIDER=groq
DATABASE_URL=postgresql://...        # from Neon
REDIS_URL=rediss://default:...       # from Upstash, note the two s's
```

Pick a current chat model name from your Groq account and set it in `app/llm.py`.

## Run

Use three terminals, each with the virtual environment activated:

```powershell
celery -A app.celery_app worker -P solo --loglevel=info    # Mac/Linux: drop "-P solo"
```

```powershell
uvicorn app.api:api
```

```powershell
streamlit run ui.py
```

Open http://localhost:8501, enter a topic, wait for the report, then approve it or request a rewrite.

## Tests

```powershell
python -m pytest tests -v
```

## Project layout

```
app/
  supervisor.py   graph: supervisor, workers, approval step
  researcher.py   agent with web search tool
  writer.py       agent that writes the report
  memory.py       ChromaDB long-term memory
  db.py           Postgres checkpointer (connection pool)
  celery_app.py   background tasks
  api.py          FastAPI endpoints
  llm.py          model provider switch
ui.py             Streamlit frontend
tests/            pytest tests
```

## Notes

- Free-tier services have rate limits, and a full task takes roughly 30 to 60 seconds.
- Each new task gets its own thread ID; a finished thread stays finished.
- Never commit `.env`. It holds your keys.
