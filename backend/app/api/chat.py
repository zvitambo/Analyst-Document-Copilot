from typing import Any
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.database.models.chat import ChatThread, ChatMessage
from app.database.supabase import create_client_from_access_token, get_service_client

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/threads")
def list_threads(request: Request, current_user: Any = Depends(get_current_user), db=Depends(get_db)):
    """List threads for the current user. Prefer Supabase user-scoped client when
    Authorization header is provided so RLS applies; otherwise fall back to SQLAlchemy.
    """
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(None, 1)[1]
        user_client = create_client_from_access_token(token)
        resp = user_client.table("chat_threads").select("id,title,created_at").execute()
        data = resp.data or []
        return [
            {"id": str(d.get("id")), "title": d.get("title"), "created_at": d.get("created_at")} for d in data
        ]

    # Fallback to SQLAlchemy
    rows = db.query(ChatThread).filter(ChatThread.user_id == current_user["id"]).all()
    return [
        {"id": str(r.id), "title": r.title, "created_at": r.created_at.isoformat()} for r in rows
    ]


@router.post("/threads")
def create_thread(request: Request, payload: dict, current_user: Any = Depends(get_current_user), db=Depends(get_db)):
    """Create a thread. Use user-scoped Supabase client when Authorization header
    is present so RLS and policies apply; otherwise use SQLAlchemy fallback.
    """
    title = payload.get("title")
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(None, 1)[1]
        user_client = create_client_from_access_token(token)
        # Insert using the user-scoped client so RLS can enforce ownership
        resp = user_client.table("chat_threads").insert({"title": title}).execute()
        created = resp.data[0] if resp.data else None
        return {"id": str(created.get("id")), "title": created.get("title")} if created else {"id": None, "title": title}

    # Fallback to SQLAlchemy
    thread = ChatThread(user_id=current_user["id"], title=title)
    db.add(thread)
    db.commit()
    db.refresh(thread)
    return {"id": str(thread.id), "title": thread.title}


@router.get("/threads/{thread_id}/messages")
def get_messages(request: Request, thread_id: str, current_user: Any = Depends(get_current_user), db=Depends(get_db)):
    """Return messages for a thread. When Authorization header present, use
    user-scoped Supabase client (RLS); otherwise fall back to SQLAlchemy.
    """
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(None, 1)[1]
        user_client = create_client_from_access_token(token)

        # Use service client to check existence and owner for clearer errors
        svc = get_service_client()
        svc_resp = svc.table("chat_threads").select("id,user_id").eq("id", thread_id).execute()
        if not svc_resp.data:
            raise HTTPException(status_code=404, detail="Thread not found")
        owner_id = svc_resp.data[0].get("user_id")
        if str(owner_id) != str(current_user["id"]):
            raise HTTPException(status_code=403, detail="Forbidden")

        resp = user_client.table("chat_messages").select("id,role,content,created_at").eq("thread_id", thread_id).order("created_at", asc=True).execute()
        data = resp.data or []
        return [{"id": str(d.get("id")), "role": d.get("role"), "content": d.get("content"), "created_at": d.get("created_at")} for d in data]

    # Fallback to SQLAlchemy
    thr = db.query(ChatThread).filter(ChatThread.id == uuid.UUID(thread_id)).first()
    if thr is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    if str(thr.user_id) != str(current_user["id"]):
        raise HTTPException(status_code=403, detail="Forbidden")

    msgs = db.query(ChatMessage).filter(ChatMessage.thread_id == thr.id).order_by(ChatMessage.created_at.asc()).all()
    return [{"id": str(m.id), "role": m.role, "content": m.content, "created_at": m.created_at.isoformat()} for m in msgs]


@router.post("/stream")
def stream_chat(request: Request, payload: dict, current_user: Any = Depends(get_current_user), db=Depends(get_db)):
    """Accepts a message payload and streams a stubbed assistant reply.

    Body format: { "thread_id": "<uuid>", "messages": [{"role":"user","content":"..."}] }
    """
    thread_id = payload.get("thread_id")
    if not thread_id:
        raise HTTPException(status_code=400, detail="thread_id required")

    auth = request.headers.get("authorization")
    user_messages = payload.get("messages", [])

    # A simple stubbed assistant response pieces
    assistant_chunks = [
        "Hello — this is a stubbed assistant reply.",
        "It responds in multiple chunks to simulate a stream.",
        "End of response."
    ]

    # If a bearer token is provided, use Supabase client for persistence (RLS applies).
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(None, 1)[1]
        user_client = create_client_from_access_token(token)
        svc = get_service_client()

        # Verify thread exists and owner via service client
        svc_resp = svc.table("chat_threads").select("id,user_id").eq("id", thread_id).execute()
        if not svc_resp.data:
            raise HTTPException(status_code=404, detail="Thread not found")
        owner_id = svc_resp.data[0].get("user_id")
        if str(owner_id) != str(current_user["id"]):
            raise HTTPException(status_code=403, detail="Forbidden")

        def event_stream():
            for chunk in assistant_chunks:
                yield chunk + "\n"

            # Persist user messages via user-scoped client so RLS policies apply
            to_insert = []
            for um in user_messages:
                to_insert.append({"thread_id": thread_id, "role": um.get("role", "user"), "content": um.get("content", "")})
            if to_insert:
                user_client.table("chat_messages").insert(to_insert).execute()

            assistant_full = "\n".join(assistant_chunks)
            user_client.table("chat_messages").insert({"thread_id": thread_id, "role": "assistant", "content": assistant_full}).execute()

        return StreamingResponse(event_stream(), media_type="text/plain")

    # No bearer token: fallback to SQLAlchemy persistence (used by tests/environment)
    thr = db.query(ChatThread).filter(ChatThread.id == uuid.UUID(thread_id)).first()
    if thr is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    if str(thr.user_id) != str(current_user["id"]):
        raise HTTPException(status_code=403, detail="Forbidden")

    def event_stream():
        for chunk in assistant_chunks:
            yield chunk + "\n"

        for um in user_messages:
            m = ChatMessage(thread_id=thr.id, role=um.get("role", "user"), content=um.get("content", ""))
            db.add(m)

        assistant_full = "\n".join(assistant_chunks)
        assistant_msg = ChatMessage(thread_id=thr.id, role="assistant", content=assistant_full)
        db.add(assistant_msg)
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/plain")
