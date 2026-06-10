Backend — Document Copilot

Quick instructions to run and manage the FastAPI backend locally for development.

Prerequisites
- Windows or Unix environment
- Python 3.12+ (3.13 tested in this workspace)
- Git clone of the repository

Recommended dev workflow (project provides `uv` helper)

1. Sync the project venv and install development dependencies:

```powershell
# from repo root
cd backend
uv sync --dev
```

2. Export minimal environment variables (PowerShell):

```powershell
$env:SUPABASE_URL='https://your-project.supabase.co'
$env:SUPABASE_ANON_KEY='anon-key'
$env:SUPABASE_SERVICE_ROLE_KEY='service-role-key'
$env:DATABASE_URL='postgresql://user:pass@host:5432/db'
$env:OPENAI_API_KEY='sk-...'
$env:SECRET_KEY='replace-with-random-secret'
$env:ALLOWED_ORIGINS='http://localhost:5173,http://localhost'
```

3. Run the app (development, reload enabled):

```powershell
uv run uvicorn app.main:app --reload --port 8000
```

4. Health check (once running):

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Alternative (manual venv + pip)

```powershell
# Create venv and install runtime deps
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Notes
- `app/config.py` uses pydantic-settings and will fail-fast if required env vars are missing.
- Keep Supabase service keys only on the backend and never commit them to source control.
- Use `uv run` helpers if present in the repository to ensure the virtualenv and dependencies are managed consistently.

Next steps
- Run `uv run alembic upgrade head` after `DATABASE_URL` and DB access are configured.
- Use `ingest/` scripts to load the sample corpus before testing retrieval and agent flows.
