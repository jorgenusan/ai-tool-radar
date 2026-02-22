# AI Tool Radar - MVP Scope (v1)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Objetivo del MVP

Validar que el producto resuelve el problema principal: guardar, clasificar y recuperar resources de IA de forma util y rapida en el contexto real de trabajo.

## 2. Problema que SI resuelve el MVP

- Evitar perder resources relevantes compartidos por links.
- Tener catalogo estructurado y consultable.
- Permitir busqueda rapida por categoria, tags y texto.
- Permitir consulta tipo chat con shortlist util.

## 3. In-Scope (MVP)

### 3.1 Ingestion y procesamiento

- Entrada manual de URL.
- Pipeline automatizado de extraccion + clasificacion LLM.
- Validacion de schema y taxonomia cerrada.
- Guardado en Supabase (`resources`, `resource_sources`, `ingestions`).
- Dedupe basico por URL canonica y nombre normalizado.

### 3.2 Catalogo y consulta

- Listado de resources.
- Filtros por categoria/subcategoria.
- Busqueda full-text.
- Vista detalle de cada resource.

### 3.3 Calidad y control

- `confidence_score`.
- `needs_review` y `review_status`.
- Edicion manual de registros.
- Auditoria minima por ingestion.

### 3.4 Chat baseline

- Query en lenguaje natural.
- Traduccion simple a filtros + full-text.
- Respuesta con shortlist de resources y links.

## 4. Out-of-Scope (MVP)

- Scraping automatico de X/Twitter.
- Crawling masivo de web abierta.
- Integracion nativa con Slack/WhatsApp.
- Multiusuario avanzado/roles complejos.
- Sistema de ranking social o votaciones.
- Recomendador ML propio.
- API publica externa.
- Monitorizacion de cambios de resources en background.

## 5. Requisitos funcionales minimos

- RF-01: El usuario puede enviar una URL y obtener resource creado/actualizado.
- RF-02: Cada resource tiene `main_category` valida de taxonomia v1.
- RF-03: El sistema evita duplicados evidentes por URL canonica.
- RF-04: El usuario puede buscar por texto y filtrar por categoria.
- RF-05: El usuario puede editar resource clasificado de forma incorrecta.
- RF-06: El sistema registra estado de cada ingestion.
- RF-07: El chat devuelve al menos 3 resultados relevantes cuando existen.

## 6. Requisitos no funcionales minimos

- RNF-01: Tiempo medio de ingestion por URL menor a 25s.
- RNF-02: Tasa de exito de ingestion mayor o igual a 85%.
- RNF-03: Errores de schema LLM menores al 10%.
- RNF-04: UI utilizable en desktop y mobile.
- RNF-05: Coste controlado para uso MVP (presupuesto mensual definido).

## 7. Supuestos operativos

- Uso inicial interno (no publico masivo).
- Volumen inicial moderado (50-300 resources en primeras semanas).
- Fuentes iniciales de calidad variable (mucho ruido en links).
- Equipo puede hacer revision ligera periodica.

## 8. Dependencias

- Supabase (DB + opcional auth).
- FastAPI + pydantic-ai (backend, reemplaza n8n — ver ADR-006).
- Proveedor LLM: Anthropic / OpenAI / Gemini (configurable via .env).
- Jina AI (scraping de URLs).
- Next.js (frontend, en frontend/ del monorepo).

## 9. Riesgos MVP y plan de contencion

- Riesgo: clasificacion inconsistente.
  - Contencion: taxonomia cerrada + validacion + edicion manual.

- Riesgo: duplicados frecuentes.
  - Contencion: canonicalizacion + review en colisiones.

- Riesgo: baja calidad de texto fuente.
  - Contencion: fallback OG + flag `needs_review`.

- Riesgo: sobrecoste LLM.
  - Contencion: truncado, limites de tokens, logs de coste por ingestion.

## 10. Criterios de aceptacion (Definition of Done MVP)

El MVP se considera "done" cuando:

1. Se pueden procesar 30 URLs reales end-to-end sin intervencion tecnica.
2. Al menos 85% terminan en `ingestions.status = success`.
3. La taxonomia v1 cubre al menos 90% de items sin crear categorias nuevas.
4. El catalogo permite localizar resources relevantes en menos de 2 minutos.
5. El chat baseline responde queries tipicas con resultados utiles para el equipo.
6. Existe documentacion tecnica minima para operar y extender el sistema.

## 11. Demo script recomendado (aceptacion practica)

Escenario de demo:

1. Cargar 5 URLs nuevas.
2. Mostrar que se crean resources con categoria y metadata.
3. Corregir 1 resource mal clasificado desde UI.
4. Buscar por filtro (`agents`) y por query libre.
5. Lanzar pregunta de chat y mostrar shortlist final.

Si el flujo completo funciona sin intervencion de codigo, MVP validado.
