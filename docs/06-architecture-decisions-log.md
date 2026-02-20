# AI Tool Radar - Architecture Decisions Log (ADR-lite)

Estado: Active  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Proposito

Registrar decisiones tecnicas clave, su racional y el criterio para revisarlas.

## 2. Decision log

### ADR-001 Entrada de datos MVP

- Fecha: 2026-02-20
- Estado: Accepted
- Decision: ingestion manual por URL en MVP.
- Racional: maximiza foco y valida utilidad sin sobreautomatizar.
- Consecuencia: menor cobertura inicial de fuentes.
- Trigger de revision: cuando exista backlog estable de fuentes repetitivas.

### ADR-002 Orquestacion MVP

- Fecha: 2026-02-20
- Estado: Accepted
- Decision: n8n + Supabase + frontend.
- Racional: velocidad de iteracion y menor coste de arranque.
- Consecuencia: parte de la logica queda en workflows (menos testable que codigo puro).
- Trigger de revision: logica de parsing/validacion crece y dificulta mantenimiento.

### ADR-003 Estrategia de clasificacion

- Fecha: 2026-02-20
- Estado: Accepted
- Decision: taxonomia cerrada v1.
- Racional: consistencia y filtros robustos en MVP.
- Consecuencia: algunas herramientas quedaran "forzadas" a la categoria mas cercana.
- Trigger de revision: cobertura < 90% en prueba de 50 enlaces.

### ADR-004 Politica de publicacion

- Fecha: 2026-02-20
- Estado: Accepted
- Decision: auto-publicacion con guardrails.
- Racional: throughput alto para aprender rapido.
- Consecuencia: riesgo de ruido en catalogo.
- Trigger de revision: items `needs_review` > 30% sostenido.

### ADR-005 Vector/RAG

- Fecha: 2026-02-20
- Estado: Deferred
- Decision: no bloquear MVP por vector search; preparar modelo para activarlo en v1.5.
- Racional: full-text + filtros cubre fase inicial con menor complejidad/coste.
- Consecuencia: algunas queries semanticas tendran precision limitada al inicio.
- Trigger de activacion: catalogo > 150 tools o consultas ambiguas recurrentes.

## 3. Regla de cambio de decisiones

Para cambiar un ADR Accepted:

1. Definir problema observado con metrica.
2. Proponer alternativa concreta.
3. Estimar impacto en scope/plazo.
4. Aprobar cambio y actualizar documentos afectados (`00` a `05`).

## 4. Checklist de coherencia antes de implementar

- [ ] ADRs alineados con `04-mvp-scope.md`.
- [ ] Tareas `P0` cubren todas las decisiones Accepted.
- [ ] Criterios de aceptacion medibles por cada flujo critico.
- [ ] Riesgos con owner y accion de contencion.
