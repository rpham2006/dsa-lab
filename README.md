# DSA Lab

A website that teaches data structures and algorithms. Watch an algorithm run one step at a time, answer "what happens next?" quizzes, and save your progress to an account.

Work in progress.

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
