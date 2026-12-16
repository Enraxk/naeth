# Naeth (c) 2026 Eneko Lapuente Bascuñana. Naeth License 1.0: noncommercial use only, with attribution.
# No AI training; text and data mining rights reserved. https://github.com/Enraxk/naeth/blob/main/LICENSE
"""Dos cierres por variable de entorno, en un middleware ASGI que envuelve la app entera.

- `NAETH_API_READONLY=1`: toda petición a `/api/...` con un método que escribe (lo que no sea
  GET, HEAD ni OPTIONS) contesta 403. Es F0a de la prueba de Hermes (16/12/2026): en Finally el
  8800 de `naeth-api-1` lo alcanza cualquier proceso del host sin login, y el CRUD del visor
  escribía por ahí.
- `NAETH_VIEWER_GATE=<secreto>`: toda petición sin la cabecera `X-Naeth-Gate` con ese secreto
  contesta 403, salvo `/healthz`. Es F0b: el visor de Finally corre con `OAUTH_ENABLED=0` y sirve
  el CRUD y `/mcp` sin login; Caddy es el único que conoce el secreto y lo añade al reenviar.

Sin las dos variables el middleware no hace nada: el PC no las pone y sigue igual.

Notes:
    Por qué un middleware y no un `if` en cada ruta: las rutas de escritura son cinco hoy y
    mañana pueden ser seis, y una ruta nueva que se olvide el `if` reabre el agujero sin que
    ningún test lo vea. Aquí el criterio es el método y el prefijo, así que una ruta nueva entra
    sola. `tests/test_gate.py` además recorre `mcp_server.py` y falla si aparece una ruta de
    escritura fuera de `/api/`.

    Por qué el visor deja libre solo `/healthz`: es lo que consulta el healthcheck de Docker
    desde dentro del contenedor (`docker-compose.yml`), y no toca la base.

    Lo que NO hace: no cierra `/mcp` de `naeth-api-1`, que ya pide OAuth; no distingue quién
    llama (eso lo hace Caddy con `forward_auth` antes de añadir la cabecera); no registra los
    rechazos.

    ⚠ EL SECRETO NUNCA VA EN EL REPO: llega por el entorno, desde `secrets/naeth-viewer-gate.enc.env`
    de CENIT cifrado con sops, igual en el contenedor del visor y en el de Caddy.
"""
from __future__ import annotations

import hmac
import json
import os
from typing import Any, Awaitable, Callable

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
GATE_HEADER = b"x-naeth-gate"
GATE_FREE_PATHS = frozenset({"/healthz"})

Scope = dict[str, Any]
Receive = Callable[[], Awaitable[dict[str, Any]]]
Send = Callable[[dict[str, Any]], Awaitable[None]]
ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]


async def _forbidden(send: Send, reason: str) -> None:
    """Contesta 403 con un JSON corto que dice qué cierre lo paró."""
    body = json.dumps({"error": "prohibido", "motivo": reason}).encode()
    await send({"type": "http.response.start", "status": 403,
                "headers": [(b"content-type", b"application/json"),
                            (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


class Gate:
    """Middleware ASGI con los dos cierres; deja pasar intacto todo lo que no es HTTP.

    Args:
        app: la app ASGI que envuelve.
        readonly: si es cierto, cierra los métodos que escriben bajo `/api/`.
        gate_secret: si no está vacío, exige la cabecera `X-Naeth-Gate` con este valor.

    Notes:
        El tráfico `lifespan` pasa sin tocar: la app de FastMCP arranca su gestor de sesiones ahí,
        y cortarlo dejaría `/mcp` sin arrancar.
    """

    def __init__(self, app: ASGIApp, readonly: bool = False, gate_secret: str = "") -> None:
        self.app = app
        self.readonly = readonly
        self.gate_secret = gate_secret.encode() if gate_secret else b""

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Aplica primero la puerta del visor y después la solo lectura; si las dos pasan, sigue."""
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        if self.gate_secret and path not in GATE_FREE_PATHS:
            given = dict(scope.get("headers") or []).get(GATE_HEADER, b"")
            if not hmac.compare_digest(given, self.gate_secret):
                await _forbidden(send, "visor solo detrás de Caddy")
                return
        if self.readonly and scope.get("method", "GET") not in SAFE_METHODS \
                and (path == "/api" or path.startswith("/api/")):
            await _forbidden(send, "api de solo lectura en este nodo")
            return
        await self.app(scope, receive, send)


def _env_on(name: str) -> bool:
    """Lee una variable de entorno como booleano: `1`, `true` o `yes`, sin mayúsculas."""
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes")


def wrap(app: ASGIApp) -> ASGIApp:
    """Envuelve la app con `Gate` según el entorno; sin ninguna de las dos variables, la devuelve tal cual.

    Args:
        app: la app ASGI del proceso.

    Returns:
        La misma app si no hay nada que cerrar, o la app envuelta.
    """
    readonly = _env_on("NAETH_API_READONLY")
    secret = os.environ.get("NAETH_VIEWER_GATE", "").strip()
    if not readonly and not secret:
        return app
    return Gate(app, readonly=readonly, gate_secret=secret)
