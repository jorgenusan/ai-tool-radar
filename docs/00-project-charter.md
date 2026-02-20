# AI Tool Radar - Project Charter (v0.1)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Contexto del problema

En el dia a dia se comparten enlaces de herramientas y novedades de IA (Slack, WhatsApp, X, newsletters, conversaciones directas).  
La informacion queda dispersa, no se clasifica de forma consistente y se pierde trazabilidad de que era util.

## 2. Objetivo del proyecto

Construir una "memoria operativa" de herramientas de IA que permita:

- Capturar enlaces de forma simple.
- Extraer y estructurar metadata con LLM.
- Clasificar con taxonomia controlada.
- Consultar por filtros y lenguaje natural.

## 3. Objetivos medibles (primeros 60 dias)

- Ingestar y procesar al menos 100 enlaces reales.
- Mantener menos de 10% de duplicados visibles.
- Lograr que al menos 60% de busquedas internas devuelvan un resultado util en menos de 2 minutos.
- Tener una revision manual ligera antes de publicar en catalogo final.

## 4. No-objetivos (fase inicial)

- No construir un "Product Hunt clone".
- No hacer crawling masivo de X/web abierta desde el dia 1.
- No priorizar growth/comunidad antes de validar utilidad interna.
- No hacer recomendaciones avanzadas con ML propio en MVP.

## 5. Usuarios y casos de uso

Usuarios primarios:

- Equipo interno que descubre herramientas de IA.
- Perfil builder/dev que necesita recuperar herramientas por tarea.

Casos de uso top:

- "Necesito una tool para X, que tenemos ya indexado?"
- "Que vimos esta semana en Agents/Automation?"
- "Que opciones open source tenemos para este tipo de problema?"

## 6. Decisiones fundacionales (para cerrar antes del doc general)

### 6.1 Entrada de datos inicial

- [x] Solo entrada manual por URL (recomendado para MVP).
- [ ] Manual + import CSV inicial.
- [ ] Ingestion automatica de fuentes (post-MVP).

Decision: entrada manual por URL en MVP, con arquitectura preparada para auto-ingest futuro.

Razon: minimiza complejidad inicial y permite validar utilidad real sin bloquear futura automatizacion.

### 6.2 Arquitectura MVP

- [x] n8n + Supabase + Frontend (recomendado para velocidad).
- [ ] Backend Python (FastAPI) + Supabase + Frontend.
- [ ] Hibrido: n8n orquesta, servicio Python para parsing/validacion.

Decision: n8n + Supabase + frontend para MVP.

Razon: reduce tiempo a primer flujo funcional.  
Nota de evolucion: evaluar arquitectura hibrida cuando aparezca logica compleja de parsing/validacion/versionado de prompts (n8n orquesta y servicio Python encapsula logica critica).

### 6.3 Modelo de clasificacion

- [x] Taxonomia cerrada v1 (recomendado).
- [ ] Taxonomia semiabierta.

Decision: taxonomia cerrada v1.

Razon: evita deriva semantica, facilita filtros y permite medir calidad de clasificacion desde el inicio.

### 6.4 Politica de publicacion

- [ ] Human-in-the-loop obligatorio antes de publicar (recomendado).
- [x] Publicacion automatica con correccion posterior.

Decision: publicacion automatica en MVP.

Razon: prioriza velocidad de ingesta. Se recomienda mantener estado de confianza y capacidad de edicion manual para corregir clasificaciones.

## 7. Riesgos principales y mitigaciones tempranas

- Duplicados y ruido de datos.
  - Mitigacion: canonical URL + normalizacion de nombre + estado de revision.
- Extraccion incompleta por contenido pobre.
  - Mitigacion: fallback a OG metadata + marcado de "low confidence".
- Drift de taxonomia.
  - Mitigacion: lista cerrada + governance de cambios.
- Sobreingenieria.
  - Mitigacion: hitos por entregable funcional y metricas de uso reales.

## 8. Entregables de documentacion (orden propuesto)

1. `00-project-charter.md` (este documento).
2. `01-taxonomy-v1.md` (categorias, definiciones, ejemplos limite).
3. `02-data-model-v1.md` (entidades, relaciones, constraints, dedupe).
4. `03-system-flows-mvp.md` (ingestion, clasificacion, revision, consulta).
5. `04-mvp-scope.md` (in/out, criterios de aceptacion, metricas).
6. `05-mvp-task-breakdown.md` (backlog por prioridad y estimacion).

## 9. Criterios de salida de esta fase de definicion

Para pasar de "focalizacion" a implementacion, deben quedar cerrados:

- Decision de arquitectura MVP.
- Taxonomia v1 aprobada.
- Modelo de datos v1 aprobado.
- Flujo end-to-end MVP definido con estados y ownership.
- Definicion clara de "MVP done".

## 10. Preguntas abiertas

- Cual sera exactamente la unidad canonica: "tool" vs "release/news item"?
- Que nivel de precision minimo exigimos al LLM para autoguardado?
- Que campos son obligatorios vs opcionales para publicar?
- Queremos auth desde el inicio o solo entorno privado?
- Cual es el presupuesto maximo mensual para LLM/infra en MVP?
