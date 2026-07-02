"""
victim/app.py — Serviço-vítima deliberadamente fraco (ambiente controlado).

Expõe endpoints que registam eventos estruturados (JSON lines) num log
partilhado. NÃO contém malware nem serve ficheiros arbitrários — as tentativas
de path traversal são detetadas e bloqueadas, mas registadas para o detetor.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

LOG_PATH = os.getenv("LOG_PATH", "/logs/victim.log")
# credencial fraca propositada (só existe neste lab)
WEAK_USER, WEAK_PASS = "admin", "password123"
# padrões de path traversal a detetar
TRAVERSAL = ("..", "/etc/passwd", "%2e%2e", "..%2f")

app = FastAPI(title="Vulnerable Victim Service")


def log_event(event: dict) -> None:
    """Escreve um evento estruturado (uma linha JSON) no log partilhado."""
    event["ts"] = datetime.now(timezone.utc).isoformat()
    Path(LOG_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


class Login(BaseModel):
    username: str
    password: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index(request: Request):
    log_event({"event": "http_request", "src_ip": client_ip(request), "path": "/"})
    return {"service": "victim", "hint": "tenta /admin e /login"}


@app.get("/admin")
def admin(request: Request):
    log_event({"event": "http_request", "src_ip": client_ip(request), "path": "/admin"})
    return JSONResponse({"error": "unauthorized"}, status_code=401)


@app.post("/login")
def login(body: Login, request: Request):
    success = body.username == WEAK_USER and body.password == WEAK_PASS
    log_event({
        "event": "auth_attempt", "src_ip": client_ip(request),
        "user": body.username, "success": success, "path": "/login",
    })
    if success:
        return {"token": "demo-session-token"}
    return JSONResponse({"error": "invalid credentials"}, status_code=401)


@app.get("/files")
def files(request: Request, name: str = "readme.txt"):
    lowered = name.lower()
    traversal = any(p in lowered for p in TRAVERSAL)
    log_event({
        "event": "file_access", "src_ip": client_ip(request),
        "path": "/files", "requested": name, "traversal_attempt": traversal,
    })
    if traversal:
        # bloqueado — mas o evento fica registado para o detetor
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"file": name, "content": "conteúdo de exemplo"}
