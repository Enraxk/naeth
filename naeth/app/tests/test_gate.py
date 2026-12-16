# Naeth (c) 2026 Eneko Lapuente Bascuñana. Naeth License 1.0: noncommercial use only, with attribution.
# No AI training; text and data mining rights reserved. https://github.com/Enraxk/naeth/blob/main/LICENSE
"""Tests de `app.gate`: la `/api` de solo lectura (F0a) y el visor solo detrás de Caddy (F0b).

Van contra una app ASGI de juguete que contesta 200 a todo, así que no necesitan la base ni el
modelo, y corren también con `pytest --noconftest app/tests/test_gate.py`.

Notes:
    Punto ciego: no prueban la app real montada por uvicorn ni el `lifespan` de FastMCP; eso lo
    cubre `check-f0.sh` en Finally con `curl` contra los contenedores. Tampoco prueban Caddy: la
    cabecera que añade la vigila `test_caddy_finally.py` en CENIT.
"""
from __future__ import annotations

import asyncio
import re
from pathlib import Path

import pytest

from app.gate import Gate, wrap

WRITE_ROUTES = [
    ("POST", "/api/memory"),
    ("POST", "/api/memory/abc/supersede"),
    ("DELETE", "/api/memory/abc"),
    ("POST", "/api/relation"),
    ("DELETE", "/api/relation/abc"),
]
READ_ROUTES = [
    ("GET", "/api/search"),
    ("GET", "/api/memory/abc"),
    ("GET", "/api/tree"),
    ("HEAD", "/api/status"),
]
SECRET = "secreto-de-prueba"


async def _ok_app(scope, receive, send):
    """App de juguete: 200 con cuerpo vacío a cualquier petición HTTP."""
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b""})


def _status(app, method: str, path: str, headers: dict[str, str] | None = None) -> int:
    """Lanza una petición HTTP contra `app` y devuelve el código de estado."""
    sent: list[dict] = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        sent.append(msg)

    scope = {"type": "http", "method": method, "path": path,
             "headers": [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]}
    asyncio.run(app(scope, receive, send))
    return next(m["status"] for m in sent if m["type"] == "http.response.start")


@pytest.mark.parametrize("method,path", WRITE_ROUTES)
def test_solo_lectura_cierra_cada_ruta_de_escritura(method, path):
    assert _status(Gate(_ok_app, readonly=True), method, path) == 403


@pytest.mark.parametrize("method,path", WRITE_ROUTES)
def test_sin_solo_lectura_las_rutas_de_escritura_pasan(method, path):
    assert _status(Gate(_ok_app), method, path) == 200


@pytest.mark.parametrize("method,path", READ_ROUTES)
def test_solo_lectura_deja_leer(method, path):
    assert _status(Gate(_ok_app, readonly=True), method, path) == 200


def test_solo_lectura_no_toca_mcp_ni_login():
    """`/mcp` de `naeth-api-1` ya pide OAuth, y el login es un POST legítimo."""
    app = Gate(_ok_app, readonly=True)
    assert _status(app, "POST", "/mcp") == 200
    assert _status(app, "POST", "/login") == 200


def test_la_puerta_rechaza_sin_cabecera():
    app = Gate(_ok_app, gate_secret=SECRET)
    assert _status(app, "GET", "/api/tree") == 403
    assert _status(app, "GET", "/") == 403
    assert _status(app, "POST", "/mcp") == 403


def test_la_puerta_rechaza_con_cabecera_equivocada():
    app = Gate(_ok_app, gate_secret=SECRET)
    assert _status(app, "GET", "/api/tree", {"X-Naeth-Gate": "otro"}) == 403


def test_la_puerta_deja_pasar_con_la_cabecera_buena():
    app = Gate(_ok_app, gate_secret=SECRET)
    assert _status(app, "GET", "/api/tree", {"X-Naeth-Gate": SECRET}) == 200
    assert _status(app, "POST", "/api/memory", {"X-Naeth-Gate": SECRET}) == 200


def test_la_puerta_deja_libre_healthz():
    assert _status(Gate(_ok_app, gate_secret=SECRET), "GET", "/healthz") == 200


def test_lifespan_pasa_sin_tocar():
    seen = []

    async def app(scope, receive, send):
        seen.append(scope["type"])

    async def noop(*_):
        return {}

    asyncio.run(Gate(app, readonly=True, gate_secret=SECRET)({"type": "lifespan"}, noop, noop))
    assert seen == ["lifespan"]


def test_wrap_sin_variables_devuelve_la_misma_app(monkeypatch):
    monkeypatch.delenv("NAETH_API_READONLY", raising=False)
    monkeypatch.delenv("NAETH_VIEWER_GATE", raising=False)
    assert wrap(_ok_app) is _ok_app


def test_wrap_con_variables_cierra(monkeypatch):
    monkeypatch.setenv("NAETH_API_READONLY", "1")
    monkeypatch.setenv("NAETH_VIEWER_GATE", SECRET)
    app = wrap(_ok_app)
    assert _status(app, "POST", "/api/relation", {"X-Naeth-Gate": SECRET}) == 403
    assert _status(app, "GET", "/api/tree") == 403


def test_toda_ruta_de_escritura_de_mcp_server_cae_bajo_api():
    """Si alguien añade una ruta que escribe fuera de `/api/`, la solo lectura no la cubriría."""
    src = (Path(__file__).resolve().parents[1] / "mcp_server.py").read_text(encoding="utf-8")
    routes = re.findall(r'custom_route\("([^"]+)",\s*methods=\[([^\]]+)\]', src)
    writes = [(p, m) for p, m in routes if re.search(r'"(POST|PUT|PATCH|DELETE)"', m)]
    outside = [p for p, _ in writes if not p.startswith("/api/") and p != "/login"]
    assert writes, "no se encontró ninguna ruta de escritura: el patrón ya no casa"
    assert outside == []
    assert {p for p, _ in writes if p.startswith("/api/")} == {
        "/api/memory", "/api/memory/{memory_id}/supersede", "/api/memory/{memory_id}",
        "/api/relation", "/api/relation/{relation_id}"}
