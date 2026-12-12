"""Authenticated LAN-only web administration for MeshCore BBS.

The web process shares the BBS admin Unix socket; it never opens SQLite or
creates a second MeshCore radio connection.
"""
from __future__ import annotations

import asyncio
import hmac
import json
import logging
import os
import socket
from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from bbs.adminserver import socket_path
from bbs.config import DEFAULT_CONFIG_PATH, load_config

_LOGGER = logging.getLogger(__name__)
_SECURITY = HTTPBasic()
_APP_DIR = Path(__file__).resolve().parent
_WEB = FastAPI(title="MeshCore BBS Admin", docs_url=None, redoc_url=None)


def _password() -> str:
    return os.environ.get("BBS_WEB_ADMIN_PASSWORD", "")


def _authenticate(credentials: Annotated[HTTPBasicCredentials, Depends(_SECURITY)]) -> str:
    expected = _password()
    if not expected:
        raise HTTPException(status_code=503, detail="Web administration is not configured")
    user_ok = hmac.compare_digest(credentials.username.encode(), b"admin")
    pass_ok = hmac.compare_digest(credentials.password.encode(), expected.encode())
    if not (user_ok and pass_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants invalides",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


def _rpc_sync(cmd: str, args: dict | None = None) -> object:
    config_path = os.environ.get("BBS_CONFIG", str(DEFAULT_CONFIG_PATH))
    cfg = load_config(config_path)
    path = socket_path(cfg.bbs.storage.db_path)
    request = json.dumps({"cmd": cmd, "args": args or {}}) + "\n"
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.settimeout(70.0)
            sock.connect(str(path))
            sock.sendall(request.encode())
            line = sock.makefile("rb").readline()
    except OSError as exc:
        raise HTTPException(status_code=503, detail="Serveur BBS indisponible") from exc
    if not line:
        raise HTTPException(status_code=503, detail="Réponse BBS vide")
    try:
        response = json.loads(line)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="Réponse BBS invalide") from exc
    if not response.get("ok"):
        raise HTTPException(status_code=502, detail=response.get("error", "Erreur BBS"))
    return response.get("data")


async def _rpc(cmd: str, args: dict | None = None) -> object:
    return await asyncio.to_thread(_rpc_sync, cmd, args)


@_WEB.get("/", include_in_schema=False)
async def index(_: str = Depends(_authenticate)):
    return FileResponse(_APP_DIR / "web" / "index.html")


@_WEB.get("/api/dashboard")
async def dashboard(_: str = Depends(_authenticate)):
    return await _rpc("web-dashboard")


@_WEB.get("/api/users")
async def users(_: str = Depends(_authenticate)):
    return await _rpc("web-users")


@_WEB.get("/api/rooms")
async def rooms(_: str = Depends(_authenticate)):
    return await _rpc("web-rooms")


@_WEB.get("/api/posts")
async def posts(room: str, limit: int = 50, _: str = Depends(_authenticate)):
    if not room.strip():
        raise HTTPException(status_code=400, detail="Salon requis")
    if not 1 <= limit <= 100:
        raise HTTPException(status_code=400, detail="Limite invalide (1–100)")
    return await _rpc("web-posts", {"room": room, "limit": limit})


@_WEB.get("/api/device")
async def device(_: str = Depends(_authenticate)):
    return await _rpc("device-info")


async def run_web_admin() -> None:
    """Start the optional LAN web UI when an administrator password is set."""
    if not _password():
        _LOGGER.info("Web administration disabled (set BBS_WEB_ADMIN_PASSWORD to enable).")
        return
    host = os.environ.get("BBS_WEB_ADMIN_HOST", "0.0.0.0")
    port = int(os.environ.get("BBS_WEB_ADMIN_PORT", "8080"))
    if not 1 <= port <= 65535:
        raise ValueError("BBS_WEB_ADMIN_PORT must be between 1 and 65535")
    config = uvicorn.Config(_WEB, host=host, port=port, log_level="info", access_log=False)
    server = uvicorn.Server(config)
    _LOGGER.info("Web administration listening on http://%s:%s (LAN deployment).", host, port)
    await server.serve()
