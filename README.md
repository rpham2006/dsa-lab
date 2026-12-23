# DSA Lab

A website that teaches data structures and algorithms. Watch an algorithm run one step at a time, answer "what happens next?" quizzes, and save your progress to an account.

**Live demo:** https://dsa-lab-8vgr.onrender.com (free hosting: the first visit after a quiet spell takes about a minute to wake up).

**Built with:** FastAPI, SQLAlchemy, Alembic, Postgres, React, TypeScript, Vite. See `DESIGN.md` for the main design decisions.

## Run it locally

Backend (from `backend/`):

```powershell
uv venv --python 3.12
uv pip install -r requirements.txt
.venv\Scripts\alembic.exe upgrade head
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Frontend (from `frontend/`):

```powershell
npm install
npm run dev
```

Open http://localhost:5174. The dev server forwards `/api` to the backend on port 8001.

## Settings (environment variables)

| Name | Meaning | Default |
| --- | --- | --- |
| `DATABASE_URL` | SQLite file or Postgres URL | `dsa_lab.db` in `backend/` |
| `SECRET_KEY` | Signs quiz questions. Set it in production | random on each start |
| `COOKIE_SECURE` | `true` when served over HTTPS | `false` |
| `ALLOWED_ORIGINS` | Extra origins allowed to post, comma separated | none |

## Quizzes and progress

Each algorithm page has a "Quiz me on this" link. Guests are graded but nothing is saved. Logged-in learners get their answers recorded and see a dashboard with watched algorithms, accuracy, mastered topics and weak spots.

## Deploying

The Dockerfile builds the website and serves it from the API on port 8000. Set these on the host (never commit them):

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres URL (`postgres://` is accepted) |
| `SECRET_KEY` | Long random string; signs quiz tokens |
| `COOKIE_SECURE` | `true` when served over HTTPS |

Migrations run on start. See `DESIGN.md` for the reasoning behind the main choices and `.env.example` for local use.
