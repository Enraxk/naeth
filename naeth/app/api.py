# Naeth (c) 2026 Eneko Lapuente Bascuñana. Naeth License 1.0: noncommercial use only, with attribution.
# No AI training; text and data mining rights reserved. https://github.com/Enraxk/naeth/blob/main/LICENSE
"""Punto de entrada del proceso FastAPI/uvicorn (compose: `uvicorn app.api:app`).

La app principal es el http_app de FastMCP (app/mcp_server.py): un solo proceso sirve el
endpoint MCP en /mcp, las rutas OAuth en raiz (cuando OAUTH_ENABLED) y el visor + CRUD
como custom_route. Asi el discovery OAuth (RFC 8414/9728) queda en la raiz del host, que
es donde claude.ai lo busca (Paso 7 §5).

Desde el 16/12/2026 la app sale envuelta por `app.gate.wrap`: con `NAETH_API_READONLY` o
`NAETH_VIEWER_GATE` en el entorno (solo en Finally) cierra la escritura de `/api` o exige la
cabecera de Caddy; sin ellas es la misma app de siempre.
"""
from __future__ import annotations

from app.gate import wrap
from app.mcp_server import app as mcp_app

app = wrap(mcp_app)  # lo sirve uvicorn
