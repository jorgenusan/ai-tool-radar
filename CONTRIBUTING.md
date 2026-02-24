# Contributing Guide

Engineering standards and development workflows for AI Tool Radar.

## Workflow

1. **Tooling**: Requires `bun` and `uv`.
2. **Setup**:
   ```bash
   bun install
   lefthook install
   ```
3. **Hooks**: Lefthook runs `ruff` (backend) and `eslint` (frontend) on pre-commit.

## Backend Standards (Python)

- **Manager**: uv only.
- **Linting**: ruff.
- **Typing**: Mandatory strict type hints (mypy).
- **Async**: Mandatory for all I/O bound operations.
- **Pattern**: Services -> CRUD -> Models.

## Frontend Standards (TypeScript)

- **Runtime**: Bun.
- **Styling**: Tailwind CSS v4.
- **Aesthetic**: 1px borders, `rounded-none`, high density.
- **Components**: shadcn/ui primitives.

## Testing

- **Backend**: pytest in `backend/tests/`.
- **Frontend**: Vitest/Playwright (in progress).

```bash
bun run lint
bun run test
```

## Commits

Conventional Commits required:
- `feat`: New features.
- `fix`: Bug fixes.
- `docs`: Documentation.
- `refactor`: Code restructuring.
- `chore`: Maintenance tasks (dependency updates, version bumps, config changes).

## Releases

Backend and frontend are released independently using Git tags.

Each tag triggers its corresponding GitHub Actions workflow:
- `backend/v*` → bumps `backend/pyproject.toml` and commits to `main`.
- `frontend/v*` → bumps `frontend/package.json` and commits to `main`.

### Option A — GitHub UI

1. Go to **Releases → Draft a new release**.
2. In **Choose a tag**, type the new tag (e.g. `backend/v1.2.3`) and select **Create tag on publish**.
3. Click **Publish release**.

### Option B — CLI

```bash
# Release backend only
git tag backend/v1.2.3
git push origin backend/v1.2.3

# Release frontend only
git tag frontend/v2.1.0
git push origin frontend/v2.1.0
```
