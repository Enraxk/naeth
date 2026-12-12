# Rutas movidas

El 12/12/2026 se ordenó `docs\` según las normas de la casa (`~/.claude/CONVENTIONS.md`, v1), con
el mapa que Eneko aprobó ese día. Dentro del repo se corrigieron las referencias. Lo que cita las
rutas viejas desde fuera (notas de Naeth, informes, briefs, memorias de otras sesiones) no se
reescribe: esta tabla es la que traduce.

| Ruta vieja | Ruta nueva |
|---|---|
| `docs/img/` | `docs/assets/img/` |
| `docs/diagrams/` | `docs/assets/diagrams/` |
| `docs/lab/animacion/` | `labs/animacion/` |
| `docs/design/` (todo: `.pen`, `exports/`, `prototipos/`, `tania/`, brief de Tania) | `docs/planning/2026-09-14-cda-vista-diseno/` |
| `docs/plan/cda-vista-diseno-brief-2026-09-14.md` | `docs/planning/2026-09-14-cda-vista-diseno/` |
| `docs/plan/visor-v2-cierre.md` | `docs/planning/2026-08-22-visor-v2-cierre/` |
| `docs/plan/plan-fases-2026-08-28.md` | `docs/planning/2026-08-28-plan-fases/` |
| `docs/plan/fase-4-0-tope-y-prioridad.md` | `docs/planning/2026-08-28-plan-fases/` |
| `docs/plan/pendientes.md` | `docs/planning/2026-08-28-plan-fases/` |
| `docs/plan/notas-a-revisar.md` | `docs/planning/2026-08-28-plan-fases/` |
| `docs/plan/digests-backfill.tsv` | `docs/planning/2026-08-28-plan-fases/` |
| `docs/handoff/camino-de-lectura-2026-08-28.md` | `docs/planning/2026-08-28-camino-de-lectura/` |
| `docs/plan/grafo-2026-09-04.md` | `docs/planning/2026-09-04-grafo/` |
| `docs/plan/grafo-vivo-2026-09-05.md` | `docs/planning/2026-09-04-grafo/` |
| `docs/plan/grafo-lo-que-queremos.md` | `docs/planning/2026-09-04-grafo/` |
| `docs/plan/ajustes-grafo-2026-09-06.md` | `docs/planning/2026-09-04-grafo/` |
| `docs/plan/mapa.md` | `docs/planning/2026-09-06-mapa-y-roadmap/` |
| `docs/plan/naeth-ideas-2026-09-06.md` | `docs/planning/2026-09-06-mapa-y-roadmap/` |
| `docs/plan/roadmap-producto-2026-09-09.md` | `docs/planning/2026-09-06-mapa-y-roadmap/` |
| `docs/plan/cuaderno-codigo-*` (3) | `docs/planning/2026-09-10-cuaderno-y-biblioteca-codigo/` |
| `docs/plan/biblioteca-codigo-*` (3) | `docs/planning/2026-09-10-cuaderno-y-biblioteca-codigo/` |
| `docs/handoff/Símbolo de marca Naeth-handoff/` y su `.zip` (sin versionar) | `docs/archive/2026-08-28-simbolo-de-marca-handoff/` |
| `docs/arquitectura-objetivo-mcp.md` | `docs/reports/2026-07-07-seguridad-mcp/` |
| `docs/investigacion-seguridad-centralizacion.md` | `docs/reports/2026-07-07-seguridad-mcp/` |
| `docs/investigacion-seguridad-RESULTADO.md` | `docs/reports/2026-07-07-seguridad-mcp/` |
| `docs/mcp-auth-centralisation-research.en.md` | `docs/reports/2026-07-07-seguridad-mcp/` |
| `docs/vision-sistema-modular.md` | `docs/reports/2026-07-07-seguridad-mcp/` |
| `docs/guia-documentacion.md` | `docs/references/guia-documentacion.md` |
| `docs/mcp-behind-a-real-idp.md` | `docs/references/mcp-behind-a-real-idp.md` |
| `docs/retrospective.md` | `docs/references/retrospective.md` |

En cada fila de carpeta, el fichero conserva su nombre.

## Lo que dentro del repo sigue citando la ruta vieja, a propósito

- `naeth/db/migrations/006-digest.sql:10`: una migración aplicada no se edita.
- `docs/planning/2026-08-28-plan-fases/digests-backfill.tsv`: es una copia de notas de Naeth.
- `docs/planning/2026-09-14-cda-vista-diseno/cda-ficha.pen`: Pencil solo se toca por su MCP.
- Los comandos citados como evidencia (`grep ... docs/plan/`), las menciones a la carpeta
  `docs/plan/` como tal y el «Destino sugerido» del camino de lectura: registran lo que había ese día.
