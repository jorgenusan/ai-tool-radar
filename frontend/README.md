# Frontend: AI Tool Radar

High-density dashboard for AI tool exploration.

## Tech Stack

- **Framework**: Next.js 16 (App Router)
- **Runtime**: Bun
- **Styling**: Tailwind CSS v4
- **Components**: shadcn/ui (Radix UI)
- **Client**: Supabase SDK

## Setup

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
