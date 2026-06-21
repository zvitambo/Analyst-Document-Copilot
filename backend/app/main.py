from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.auth.dependencies import get_current_user
from app.api import chat as chat_api


app = FastAPI(title="Document Copilot Backend")


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "env": settings.APP_ENV}


@app.get('/me')
def me(current_user=Depends(get_current_user)):
    """Protected test endpoint returning the authenticated Supabase user payload."""
    return {"user": current_user}


app.include_router(chat_api.router)
