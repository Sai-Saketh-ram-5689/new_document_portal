# tests/test_routes.py
# Auth and API routing tests. They use a temporary SQLite database and never call an LLM:
# the document endpoints are only checked for authentication and input validation.

import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api import main

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'users.db'}", connect_args={"check_same_thread": False})
    main.Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[main.get_db] = override_get_db
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()
    engine.dispose()


def signup(client, username="alice", email="alice@example.com", password="correct-horse-battery"):
    return client.post("/auth/signup", data={"username": username, "email": email, "password": password})


def login(client, username="alice", password="correct-horse-battery"):
    return client.post("/auth/login", data={"username": username, "password": password})


def auth_header(client):
    signup(client)
    token = login(client).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "service": "document-portal"}


def test_signup_login_me(client):
    r = signup(client)
    assert r.status_code == 200 and r.json()["msg"] == "User created successfully"

    r = login(client)
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"})
    assert me.status_code == 200
    assert me.json()["username"] == "alice" and me.json()["email"] == "alice@example.com"


def test_duplicate_email_rejected(client):
    signup(client)
    r = signup(client, username="alice2")
    assert r.status_code == 400 and r.json()["detail"] == "Email already registered"


def test_wrong_password_rejected(client):
    signup(client)
    assert login(client, password="wrong").status_code == 401


def test_invalid_and_foreign_tokens_rejected(client):
    assert client.get("/auth/me", headers={"Authorization": "Bearer not-a-token"}).status_code == 401
    forged = main.jwt.encode({"sub": "alice"}, "some-other-key", algorithm=main.ALGORITHM)
    signup(client)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


@pytest.mark.parametrize("path", ["/analyze", "/compare", "/chat/index", "/chat/query"])
def test_document_endpoints_require_login(client, path):
    assert client.post(path).status_code == 401


def test_chat_query_requires_session_id(client):
    r = client.post("/chat/query", data={"question": "hi"}, headers=auth_header(client))
    assert r.status_code == 400


def test_chat_query_unknown_session_is_404(client, tmp_path, monkeypatch):
    monkeypatch.setattr(main, "FAISS_BASE", str(tmp_path / "faiss"))
    r = client.post("/chat/query", data={"question": "hi", "session_id": "missing"}, headers=auth_header(client))
    assert r.status_code == 404


def _import_app(env_overrides, tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in ("JWT_SECRET_KEY", "ENV")}
    env.update(env_overrides)
    return subprocess.run(
        [sys.executable, "-c", "import api.main"],
        cwd=tmp_path, env={**env, "PYTHONPATH": str(REPO_ROOT)}, capture_output=True, text=True,
    )


def test_production_requires_jwt_secret(tmp_path):
    result = _import_app({"ENV": "production"}, tmp_path)
    assert result.returncode != 0
    assert "JWT_SECRET_KEY must be set when ENV=production" in result.stderr


def test_production_starts_with_jwt_secret(tmp_path):
    result = _import_app({"ENV": "production", "JWT_SECRET_KEY": "test-only-secret"}, tmp_path)
    assert result.returncode == 0, result.stderr
