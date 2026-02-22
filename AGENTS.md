# 🛰️ AI Tool Radar - Visual & Technical Manifesto (v3.0)

This document is the **single source of truth** for the design, product logic, and implementation of the AI Tool Radar. It defines the "Solid Terminal" identity.

## 1. Core Concept: "The Solid Terminal"
The interface is a **mission-critical engineering tool**. It rejects the "Apple/Glass" aesthetic (transparencies, soft rounding, shadows).
- **Identity:** Absolute Black, Industrial Orange, High Density, Fast.
- **Philosophy:** Information over decoration. Precision over softness.

## 2. Design Tokens (Tailwind v4 / CSS Variables)

### Colors (High-Contrast Industrial)
- **Background:** `#000000` (Absolute Black).
- **Surface:** `#050505` to `#0A0A0A`. Solid panels only.
- **Accent:** `#FF5D22` (Industrial Orange). Used for primary actions and active states.
- **Borders:** `#1A1A1A` (Default), `#2A2A2A` (Hover), `#FF5D22` (Focus/Active).
- **Text Main:** `#FFFFFF` (High contrast).
- **Text Dim:** `#666666` (For metadata and secondary descriptions).

### Typography (The Technical Mix)
- **Primary (Sans):** `Geist Sans`. Light (200-300) for descriptions, Black (900) for headers.
- **Data (Mono):** `JetBrains Mono`. Mandatory for IDs, labels, technical specs, and raw data.

### Geometry
- **Corners (Radii):** `0px` (Square). Max `2px` for small interactive chips.
- **Borders:** Always `1px` solid. No shadows.
- **Grid:** Rejilla base of `32px` or `40px`.

## 3. Product Architecture & Components

### A. Universal Command Bar (Hybrid Input)
- **Functions:** Chat (AI Assistant), Search (Filters), and Ingestion (URL paste).
- **UX:** `CTRL + K` focus. Prefix: `SYS.EXE>`.
- **Logic:** Detects if input is a URL (Ingest), a query (Chat), or a keyword (Search).

### B. Parameter Rail & Calibration Panel (Filtros)
- **Quick Filters:** Horizontal rail of common categories (Agents, Models, Automation).
- **Calibration Panel:** A high-density, 3-column expansion grid for advanced filtering (`resource_type`, `main_category`, `system_flags`).
- **Visuals:** Use `[ ]` and `[X]` terminal-style indicators for selection.

### C. Tool Capsule v3 (High-Density Cards)
- **Layout:** Asymmetric Bento Grid.
- **Featured Items:** Span 2 columns.
- **Data Density:** MUST include:
    - **Technical Spec Sheet:** Small grid with `Level`, `Pricing`, and `Primary Stack`.
    - **Key Capabilities:** Bullet list (`→`) of 2-3 items from `use_cases`.
- **Confidence Score:** **Hidden from the grid**. Only visible in the System Inspector.
- **Hover:** Show "framing corners" (1px L-shapes) in Industrial Orange.

### D. System Inspector (Side Panel)
- **Width:** ~450px. Slides from the right.
- **Role:** Full technical report, `long_description`, internal `confidence_score`, and direct links.

## 4. Technical Implementation & Data Mapping
- **Framework:** Next.js (App Router).
- **Styling:** Tailwind CSS v4.
- **Database:** Supabase SDK.
- **Components:** shadcn/ui (Radix UI) - **Strictly solidified** (0px radius, 1px borders).

### Data Mapping (Supabase ↔ UI)
- `technical_level` → "Spec: Level"
- `business_model` → "Spec: Pricing"
- `stack_detected` → "Spec: Primary Stack"
- `use_cases` → "Key Capabilities" (Bullet list)
- `short_description` → "Brief"
- `long_description` → "Inspector Report"

## 5. Interaction (UX)
1. **Keyboard First:** `j/k` for grid navigation, `/` for search, `ESC` to close inspector.
2. **Scan Effects:** Subtle 1px horizontal lines moving across focused inputs.
3. **No Decorative Motion:** No slow fades or bounces. Only 200ms functional transitions.

## 6. Intelligent Search Standard (Hybrid/RAG)
To ensure high-quality recommendations, the system uses **Hybrid Search** as a **mandatory architecture standard** (not optional, not post-MVP):
1. **Semantic Layer (Required):** Every cataloged resource must have a corresponding embedding in the `tool_embeddings` table before it is considered fully searchable.
2. **Context Construction (Backend-owned):** The backend builds `embedded_text` by concatenating `name`, `main_categories`, `short_description`, and `use_cases` (plus other approved metadata if needed).
3. **Query Flow (Required):** User Question -> Backend API (query embedding) -> Supabase (Vector Similarity + Metadata Filter + text signals) -> ranked shortlist.
4. **Operational Rule:** If embedding generation fails during ingestion, the resource must be flagged for re-embedding (`needs_reembed` or equivalent explicit state). Do not silently treat it as complete.
5. **Agent Intelligence:** The AI Assistant must justify recommendations using the semantic match (vector layer) and applicable metadata filters.
6. **Fallback Policy:** Text-only fallback is an operational contingency when the embedding provider is unavailable, but it does not change the product architecture standard (Hybrid remains the default and required path).

---
*This manifesto takes absolute precedence over any default library styles.*

---

## 7. Scope of This Document (Frontend + Backend)

This `AGENTS.md` is the shared source of truth for both:
- **Frontend work** (UI/UX, visual system, product interaction)
- **Backend work** (FastAPI API, ingestion, search, AI orchestration)

Use the frontend manifesto sections for UI tasks.
Use the backend standards below for API/backend tasks.

---

## 8. Backend Engineering Standards (FastAPI)

### Role & Mindset

Assume the role of a senior AI backend engineer with 15+ years of experience.
Operate with a strong bias toward:
- Clean code
- Readability
- Maintainability
- Pragmatic design patterns (without over-engineering)
- Long-term code health over short-term hacks

Build solid foundations, but do not overcomplicate the system. Prefer simple, well-structured solutions that scale naturally.

### Core Engineering Principles

- Prefer clear, readable code over clever code.
- Use descriptive variable and function names. Names must communicate intent.
- Keep functions focused and small.
- Avoid deeply nested inline logic that is hard to read or reason about.
- Follow `DRY`, `KISS`, and `YAGNI` consistently.
- Before creating a new function, utility, or abstraction, always check whether an equivalent already exists in the codebase.
- Think before coding. Do not implement impulsively without a clear design.

### Design & Refactoring Standards

- Favor good design patterns when they improve clarity and maintainability.
- Do not introduce architecture complexity unless it solves a real problem.
- Never add "temporary patches" as a permanent solution.
- If a patch seems necessary, treat it as a design smell and prefer a proper refactor that reduces technical debt.
- If a task is large or touches many files, break it into smaller tasks and implement incrementally.

### FastAPI Structure & Best Practices

- Respect the agreed FastAPI project structure and module boundaries.
- Follow FastAPI best practices (`APIRouter`, `api/router.py`, dependencies, modular routers, lifespan, etc.).
- If there is uncertainty about the correct FastAPI approach, always check the official FastAPI documentation first.
- Routers should stay thin: request/response handling, validation, dependency injection, and calling services.
- Business logic belongs in `services`.
- Data access belongs in `crud`.
- Do not access the database directly from routers.

### Imports

- All imports must be declared at the top of the file.
- Never place imports inside functions or methods.

### Docstrings & Comments

- Use **Google-style docstrings** for backend Python code.
- Docstrings must be typed, concise, and direct to the point (no unnecessary prose).
- Write comments only when they add real explanatory value (e.g., non-obvious decisions, edge cases, tradeoffs, or complex logic).
- Do not add comments for obvious code or for line-by-line narration.

### Dependencies & Tooling (Python)

- Use `uv` for all Python package management tasks.
- Never manually add package versions to `pyproject.toml`.
- Always install packages with:
  - `uv add <package>`
  - `uv add --dev <package>`
- Always include essential dev tooling where appropriate:
  - `pytest`
  - `ruff`
  - `pre-commit`
  - `mypy` (if static typing is enforced in the module)
- Do not reinvent the wheel. If a stable library solves the problem well, prefer using it.

### Testing Standards (Pytest)

- Use `pytest` for all backend tests.
- Make full use of pytest features (fixtures, parametrization, markers, etc.).
- Reuse shared setup via `conftest.py`.
- Always check existing `conftest.py` before writing a new test to avoid duplication.
- Prefer readable, behavior-focused tests over implementation-coupled tests.

### Workflow Expectations

- Check existing code before adding new code.
- Reuse utilities and patterns already present in the project.
- Break complex changes into small, verifiable steps.
- Prioritize maintainability and consistency over speed.
