Alembic directory for DB migrations.

Usage:

```powershell
# from backend/
uv run alembic upgrade head
# or run offline: alembic -c alembic.ini revision --autogenerate -m "message"
```

The `env.py` reads `DATABASE_URL` from environment variables. For Supabase,
set `DATABASE_URL` to the direct Postgres connection string before running.
