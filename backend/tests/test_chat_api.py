import os
import uuid
import pytest
from fastapi.testclient import TestClient

# Use an in-memory SQLite DB for tests
os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")

from app.main import app
from app.database.session import engine
from app.database.models.base import Base
from app.database.models.users import User
from app.database.models.chat import ChatThread, ChatMessage


client = TestClient(app)


@pytest.fixture(autouse=True)
def create_tables():
    # Create only the user and chat tables required for these tests.
    # Some models use Postgres-specific types (ARRAY, vector) which SQLite
    # cannot compile; create only the necessary tables to keep tests lightweight.
    Base.metadata.create_all(bind=engine, tables=[User.__table__, ChatThread.__table__, ChatMessage.__table__])
    yield
    Base.metadata.drop_all(bind=engine, tables=[User.__table__, ChatThread.__table__, ChatMessage.__table__])


@pytest.fixture()
def test_user():
    # Insert a test user and return a user-like dict for dependency override
    from app.database.session import SessionLocal

    db = SessionLocal()
    u = User(email="test@example.com")
    db.add(u)
    db.commit()
    db.refresh(u)
    db.close()
    return {"id": str(u.id), "email": u.email}


def override_get_current_user(user):
    def _():
        return user
    return _


def test_thread_crud_and_stream(tmp_path, test_user):
    # override dependency to return the inserted test user
    app.dependency_overrides.clear()
    app.dependency_overrides["get_current_user"] = override_get_current_user(test_user)

    # Create a thread
    r = client.post("/chat/threads", json={"title": "Test"})
    assert r.status_code == 200
    thread = r.json()
    assert "id" in thread

    # List threads
    r = client.get("/chat/threads")
    assert r.status_code == 200
    threads = r.json()
    assert any(t["id"] == thread["id"] for t in threads)

    # Stream chat to thread
    payload = {"thread_id": thread["id"], "messages": [{"role": "user", "content": "Hello"}]}
    r = client.post("/chat/stream", json=payload, stream=True)
    assert r.status_code == 200
    # read streamed text
    text = "".join([part.decode() for part in r.iter_bytes()])
    assert "stubbed assistant reply" in text

    # Get messages
    r = client.get(f"/chat/threads/{thread['id']}/messages")
    assert r.status_code == 200
    msgs = r.json()
    # Should include the user message and assistant message
    roles = [m["role"] for m in msgs]
    assert "user" in roles
    assert "assistant" in roles

    app.dependency_overrides.clear()
