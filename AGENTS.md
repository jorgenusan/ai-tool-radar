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
