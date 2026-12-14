# AI Career Navigator — Autonomous Career Agent

A polished, offline-first career exploration app for students. Upload a PDF/TXT resume, see a skill-aware career shortlist, select a role, and receive a personalized 30-day roadmap and interview practice set.

## What it includes

- Five independent specialist agents coordinated by `orchestrator.py`:
  Resume Analyzer → Career Recommendation → Career Selection → Skill Gap Analysis → Learning Roadmap → Interview Preparation.
- Resume extraction for PDF (text-based) and TXT, with size/type validation.
- Rule-based demo recommendations that work without credentials or network calls to an AI provider.
- Optional OpenAI-powered career-fit summary when `OPENAI_API_KEY` is configured. The API key remains on the server.
- Flask JSON endpoints, signed session identifiers with server-side in-memory state, roadmap progress tracking, and session reset.
- Responsive dark dashboard, career cards, skill coverage, weekly/daily plan, revealable answers, and mock interview practice.

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Python 3.9+ is recommended.

The `.env` file is optional for the offline demo. For an OpenAI-assisted summary, add your key to `.env`:

```env
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4o-mini
FLASK_SECRET_KEY=use-a-long-random-value
```

The interface clearly labels offline demo recommendations. If the optional AI request fails, deterministic recommendations and all other agents continue to work.

## API

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/state` | Restore current session state |
| POST multipart | `/api/upload` | Validate and extract PDF/TXT resume |
| POST JSON | `/api/analyze` | Analyze profile and rank career paths |
| POST JSON | `/api/career/select` | Select a recommended career and calculate skill gaps |
| POST JSON | `/api/roadmap` | Generate a 30-day, four-week plan |
| POST JSON | `/api/interview` | Generate ten career-specific questions |
| POST JSON | `/api/tasks/complete` | Save a roadmap task checkbox |
| POST | `/api/reset` | Clear this browser session |

Analysis accepts `resume_text`, `education`, and `interests` as JSON. Uploaded file text and analysis are held in process memory and associated with a signed, opaque session identifier; data clears when the server restarts or the session is reset. This single-process demo storage is not a production persistence layer. For production, use a shared server-side session store, encrypted storage, HTTPS, and a retention policy.

## Architecture

- `agents/resume_analyzer.py` extracts profile evidence and strengths/opportunities.
- `agents/career_recommender.py` ranks role definitions using the profile and interests.
- `agents/skill_gap_analyzer.py` compares actual profile skills against selected-role requirements.
- `agents/learning_roadmap.py` creates a four-week plan from the identified missing skills.
- `agents/interview_prep.py` tailors questions and answer guidance to the selected career.
- `orchestrator.py` passes structured output between agents; Flask session state keeps their results connected.
