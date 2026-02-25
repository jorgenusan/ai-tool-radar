# Frontend: AI Tool Radar

High-density dashboard for AI tool exploration.

## Tech Stack

- **Framework**: Next.js 16 (App Router)
- **Runtime**: Bun
- **Styling**: Tailwind CSS v4
- **Components**: shadcn/ui (Radix UI)
- **Client**: Supabase SDK

## Setup

> **Prefer Docker?** Use `docker compose up` from the project root — see [`docker-compose.yml`](../docker-compose.yml).

### 1. Dependencies
```bash
bun install
```

### 2. Configuration
```bash
cp sample.env .env.local
```

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase Project URL |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Scoped client key |
| `NEXT_PUBLIC_API_URL` | Backend API URL |

### 3. Development
```bash
bun run dev
```

## Docker

The `NEXT_PUBLIC_*` vars are baked into the bundle at build time, so pass them as build args:

```bash
docker build \
  --build-arg NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co \
  --build-arg NEXT_PUBLIC_SUPABASE_PUBLIC_KEY=your-key \
  --build-arg NEXT_PUBLIC_API_URL=http://localhost:8000 \
  -t ai-tool-radar-frontend .

docker run --env-file .env -p 3000:3000 ai-tool-radar-frontend
```

Or use the compose at the project root to run both services together:
```bash
# from project root
docker compose up --build
```

## Project Structure

- `src/app/`: Routing and layouts.
- `src/components/ui/`: Atomic components (shadcn/ui).
- `src/components/layout/`: Global UI sections.
- `src/lib/`: Utilities and clients.
- `src/types/`: TypeScript definitions.

## UI Standards

- **Density**: Compact spacing, high information-to-pixel ratio.
- **Aesthetic**: Dark mode, high contrast, 1px borders, minimal rounding.
- **Icons**: Lucide React.
