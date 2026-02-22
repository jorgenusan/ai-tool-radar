# AI Tool Radar - Architecture Decisions Log (ADR-lite)

Estado: Active  
Ultima actualizacion: 2026-02-22  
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
- Estado: Superseded por ADR-006
- Decision original: n8n + Supabase + frontend.
- Motivo de cambio: la logica de clasificacion, guardrails y versionado de prompts no
  es mantenible ni testeable en nodos visuales. El trigger de revision se alcanzo antes
  de escribir codigo.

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

- Fecha: 2026-02-22
- Estado: Accepted
- Decision: Hybrid Search (vector + metadata filters + text signals) es parte del MVP y del estandar de producto.
- Racional:
  - El manifesto del producto exige recomendaciones justificadas por capa semantica.
  - El caso de uso principal ("que herramienta tenemos para X") pierde calidad sin vector search.
  - Implementarlo desde el inicio evita deuda de reindexado, backfills y cambios de contrato en API/chat.
- Consecuencia:
  - La ingestion queda incompleta si no se genera embedding; se requiere estado explicito de reintento.
  - Se agrega complejidad operativa moderada (proveedor de embeddings, observabilidad de fallos).
- Trigger de revision: si el coste/latencia del pipeline de embeddings degrada SLOs -> optimizar proveedor, batching o estrategia de indexacion; no eliminar la capa vectorial.

### ADR-006 Backend: FastAPI + pydantic-ai

- Fecha: 2026-02-22
- Estado: Accepted
- Decision: FastAPI + pydantic-ai + Supabase + Next.js (frontend separado).
- Racional:
  - Pipeline de ingestion es I/O puro y logica de negocio testeable: FastAPI es el fit natural.
  - pydantic-ai cubre Anthropic, OpenAI y Gemini de forma nativa; cambio de proveedor via .env.
  - LangChain descartado: abstraccion costosa, API historicamente inestable.
  - LangGraph descartado para MVP: no hay grafo de estados complejo; revisitar si la logica
    del agente crece a bifurcaciones o multi-agente.
  - LiteLLM descartado: pydantic-ai ya abstrae los proveedores objetivo sin intermediarios.
- Consecuencia: requiere reorganizar el repo (frontend/ + api/).
- Trigger de revision: si se necesita routing a >3 proveedores exoticos o proxy centralizado
  de costes → evaluar LiteLLM como capa de infra.
- Referencia: docs/08-backend-architecture.md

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
