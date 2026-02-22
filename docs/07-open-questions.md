# AI Tool Radar - Open Questions & Sanity Check

Estado: Active  
Ultima actualizacion: 2026-02-22  
Owner: Jose / Core Team

## 1. Objetivo

Mantener visibles las preguntas abiertas que pueden bloquear calidad, coste o plazo del MVP.

## 2. Preguntas abiertas (priorizadas)

### Q-001 Proveedor LLM y modelo inicial

- Prioridad: Alta
- Impacto: coste, latencia, calidad de clasificacion
- Estado: Parcialmente resuelto — 2026-02-22
- Decision: pydantic-ai abstrae el proveedor. Modelo configurable via LLM_MODEL en .env.
  Default: anthropic:claude-sonnet-4-6. Fallback: anthropic:claude-haiku-4-5-20251001.
- Pendiente: confirmar presupuesto mensual objetivo antes de T-013.

### Q-002 Umbral de `confidence_score`

- Prioridad: Alta
- Impacto: ruido en catalogo vs velocidad
- Decision pendiente:
  - threshold inicial (propuesto 0.70)
  - regla de escalado a revision manual
- Due date sugerida: antes de T-014

### Q-003 Fuente de scraping para URLs complejas

- Prioridad: Alta
- Impacto: tasa de exito ingestion
- Decision pendiente:
  - extractor principal
  - fallback para paginas con JS pesado
- Due date sugerida: antes de T-012

### Q-004 Auth en MVP

- Prioridad: Media
- Impacto: seguridad y complejidad frontend
- Decision pendiente:
  - sin auth (entorno privado) o auth minima Supabase
- Due date sugerida: antes de T-020

### Q-005 Politica de merge en dedupe ambiguo

- Prioridad: Media
- Impacto: calidad de datos
- Decision pendiente:
  - cuando mergear automatico
  - cuando marcar `needs_review`
- Due date sugerida: antes de T-016

### Q-006 Alcance exacto de chat baseline

- Prioridad: Media
- Impacto: plazo sprint 4
- Estado: Resuelto — 2026-02-22
- Decision: endpoint POST /v1/chat en FastAPI. chat_service traduce query a filtros
  + query embedding. search_service ejecuta busqueda hibrida (vector + metadata + text).
  Agente pydantic-ai simple para intent parsing y justificacion.

## 3. Riesgos de inconsistencia detectados (sanity check)

- R-001 Estado de revision definido en varios docs con distinta granularidad.
  - Accion: unificar enum canonico en modelo de datos y scope.
- R-002 `resource_type` y `main_category` pueden solaparse semanticamente.
  - Accion: fijar reglas de desempate en prompt y validadores.
- R-003 Objetivo de rapidez puede chocar con calidad en auto-publicacion.
  - Accion: monitorizar ratio `needs_review` semanal.

## 4. Decisiones rapidas recomendadas (para no frenar sprint 1)

1. Confirmar stack operativo:
   - FastAPI + pydantic-ai + Supabase + Next.js.
2. Confirmar proveedor LLM v1 y presupuesto mensual.
3. Confirmar extractor web principal y fallback.
4. Confirmar auth: desactivada en MVP interno o minima con Supabase.

## 5. Registro de resolucion

Formato sugerido por item:

- `Q-XXX`
- Fecha de cierre
- Decision tomada
- Documento actualizado
