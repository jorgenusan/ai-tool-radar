# AI Tool Radar - Taxonomy v1 (MVP)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Objetivo

Definir una taxonomia cerrada para clasificar herramientas y recursos de IA de forma consistente en el MVP.

Principio: cada item debe tener entre 1 y 2 categorias principales (`main_categories`).
La segunda solo se asigna si el item cubre genuinamente dos funcionalidades core distintas (no secundarias).
Opcionalmente puede tener hasta 3 subcategorias y hasta 10 tags libres.

## 2. Tipos de recurso (resource_type)

Valores permitidos:

- `tool`
- `model`
- `api`
- `framework`
- `dataset`
- `paper`
- `newsletter`
- `repo`

Regla:

- Si el enlace describe un producto utilizable, priorizar `tool`.
- Si describe una capacidad base consumida por terceros, priorizar `model` o `api`.
- Si es contenido informativo (no producto), usar `paper` o `newsletter`.

## 3. Categorias principales (main_category)

Valores cerrados v1:

- `text-generation`
- `image-generation`
- `video-generation`
- `audio-voice`
- `agents`
- `automation`
- `developer-tools`
- `model-hosting-serving`
- `fine-tuning`
- `embeddings-vector-search`
- `evaluation-observability`
- `data-datasets`
- `infra-deployment`
- `prompt-engineering`
- `research`

## 4. Definiciones operativas por categoria

### `text-generation`
Herramientas centradas en generacion, transformacion o edicion de texto.

Incluye: copywriting, resumen, traduccion, reescritura.
No incluye: chatbots agenticos complejos (usar `agents`).

### `image-generation`
Generacion o edicion principal de imagenes.

Incluye: text-to-image, inpainting, upscaling creativo.
No incluye: edicion audiovisual con foco en video (usar `video-generation`).

### `video-generation`
Generacion, edicion o transformacion principal de video.

Incluye: text-to-video, image-to-video, video avatar.
No incluye: solo TTS o audio (usar `audio-voice`).

### `audio-voice`
Voz, audio sintetico, transcripcion, clonacion de voz.

Incluye: TTS, STT, voice agents enfocados en telefonia.
No incluye: orquestacion general de workflows (usar `automation`).

### `agents`
Sistemas agenticos con planificacion, herramientas y ejecucion multi-paso.

Incluye: AI agents de tarea compleja, copilots autonomos.
No incluye: automatizaciones deterministas simples (usar `automation`).

### `automation`
Automatizacion de procesos con nodos, triggers e integraciones.

Incluye: n8n/zapier-like, flujos no-code con IA.
No incluye: framework de desarrollo de agentes (usar `developer-tools` o `agents` segun foco).

### `developer-tools`
Herramientas para construir software con IA.

Incluye: SDKs, IDE assistants, testing helpers, prompt tooling para dev.
No incluye: hosting/inferencia como servicio (usar `model-hosting-serving`).

### `model-hosting-serving`
Plataformas para servir modelos, inferencia y endpoints.

Incluye: model APIs, serverless inference, gateways.
No incluye: entrenamiento/fine-tuning (usar `fine-tuning`).

### `fine-tuning`
Entrenamiento, adaptacion y personalizacion de modelos.

Incluye: LoRA, FT pipelines, evaluacion de checkpoints durante entrenamiento.
No incluye: simple prompt optimization sin entrenamiento (usar `prompt-engineering`).

### `embeddings-vector-search`
Embedding, indexing semantico y recuperacion vectorial.

Incluye: vector DB, semantic search toolkit, rerankers.
No incluye: observabilidad de prompts/modelos (usar `evaluation-observability`).

### `evaluation-observability`
Calidad, monitoreo y trazabilidad de sistemas IA.

Incluye: eval harnesses, prompt/version tracing, guardrails/monitoring.
No incluye: despliegue infra puro (usar `infra-deployment`).

### `data-datasets`
Preparacion de datos, curacion y catalogacion de datasets.

Incluye: synthetic data pipelines, labeling, dataset hubs.
No incluye: papers sobre datasets sin producto operativo (usar `research` o `paper` type).

### `infra-deployment`
Infraestructura, despliegue y operaciones de sistemas IA.

Incluye: CI/CD para modelos, GPU orchestration, runtime infra.
No incluye: servicio de inferencia managed como producto principal (usar `model-hosting-serving`).

### `prompt-engineering`
Herramientas y metodos para diseno, gestion y optimizacion de prompts.

Incluye: prompt libraries, prompt testing UIs.
No incluye: evaluacion end-to-end de aplicaciones IA (usar `evaluation-observability`).

### `research`
Avances de investigacion, papers, benchmarks y prototipos no productizados.

Incluye: lanzamientos academicos, repos experimentales.
No incluye: productos listos para uso comercial (usar categoria funcional correspondiente).

## 5. Subcategorias (closed set v1)

Valores permitidos (max 3 por item):

- `chat-assistant`
- `content-marketing`
- `social-media`
- `design-creative`
- `avatar-generation`
- `speech-to-text`
- `text-to-speech`
- `voice-cloning`
- `workflow-builder`
- `multi-step-reasoning`
- `coding-assistant`
- `api-gateway`
- `model-router`
- `lora-finetuning`
- `rag-pipelines`
- `reranking`
- `prompt-testing`
- `llm-evals`
- `monitoring-alerting`
- `dataset-labeling`
- `synthetic-data`
- `gpu-orchestration`
- `ci-cd-ml`

## 6. Reglas de clasificacion

- Asignar entre 1 y 2 valores en `main_categories`.
- La segunda categoria solo se añade si el item cubre genuinamente dos funcionalidades core distintas (no secundarias).
- Si solo encaja en una, asignar solo una.
- Asignar 0-3 `subcategories`.
- Evitar subcategorias fuera del set cerrado.
- Si hay duda sobre si aplica una segunda categoria principal, desempatar por:
  - 1) feature destacada en homepage,
  - 2) pricing page,
  - 3) docs quickstart.

## 7. Tags libres

Reglas:

- Maximo 10 tags por item.
- Formato kebab-case.
- Evitar sinonimos redundantes (ejemplo: `open-source` y `oss` a la vez).
- Tags no reemplazan la categoria principal.

## 8. Casos frontera (edge classification examples)

- "Copilot de coding con agentes internos":
  - `main_category`: `developer-tools`
  - `subcategories`: `coding-assistant`, `multi-step-reasoning`

- "Plataforma no-code de automatizacion con nodos LLM":
  - `main_category`: `automation`
  - `subcategories`: `workflow-builder`

- "API de inferencia multimodelo con routing":
  - `main_category`: `model-hosting-serving`
  - `subcategories`: `api-gateway`, `model-router`

- "Framework para construir agentes":
  - Si el valor principal es libreria para devs: `developer-tools`
  - Si el valor principal es agente listo para usar: `agents`

## 9. Gobernanza de cambios (taxonomy governance)

- Versionado: `taxonomy_version` obligatorio en cada item (MVP: `v1`).
- Cambios permitidos en MVP:
  - agregar subcategorias nuevas (bajo revision),
  - ajustar definiciones sin romper claves.
- Cambios no permitidos en MVP:
  - renombrar claves existentes,
  - eliminar categorias con datos ya cargados.

## 10. Criterios de calidad para aceptar la taxonomia v1

- Cobertura: >= 90% de 50 enlaces reales clasificados sin crear categorias nuevas.
- Consistencia: <= 15% de desacuerdo humano en `main_category`.
- Operatividad: filtros de UI comprensibles por usuarios no tecnicos del equipo.
