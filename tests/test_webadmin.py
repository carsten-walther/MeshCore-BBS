"""Focused tests for the web administration authentication boundary."""
from fastapi.testclient import TestClient

from webadmin import _WEB


def test_web_admin_requires_basic_auth(monkeypatch):
    monkeypatch.setenv("BBS_WEB_ADMIN_PASSWORD", "test-secret")
    client = TestClient(_WEB)
    response = client.get("/")
    assert response.status_code == 401


def test_web_admin_rejects_wrong_password(monkeypatch):
    monkeypatch.setenv("BBS_WEB_ADMIN_PASSWORD", "test-secret")
    client = TestClient(_WEB)
    response = client.get("/", auth=("admin", "wrong"))
    assert response.status_code == 401


def test_web_admin_rejects_non_admin_user(monkeypatch):
    monkeypatch.setenv("BBS_WEB_ADMIN_PASSWORD", "test-secret")
    client = TestClient(_WEB)
    response = client.get("/", auth=("operator", "test-secret"))
    assert response.status_code == 401


def test_web_admin_accepts_configured_admin(monkeypatch):
    monkeypatch.setenv("BBS_WEB_ADMIN_PASSWORD", "test-secret")
    client = TestClient(_WEB)
    response = client.get("/", auth=("admin", "test-secret"))
    assert response.status_code == 200
    assert "MeshCore BBS" in response.text

def test_web_admin_is_disabled_without_password(monkeypatch):
    monkeypatch.delenv("BBS_WEB_ADMIN_PASSWORD", raising=False)
    client = TestClient(_WEB)
    response = client.get("/", auth=("admin", "irrelevant"))
    assert response.status_code == 503
