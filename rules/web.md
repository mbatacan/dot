---
paths:
  - "**/*.{tsx,jsx,astro}"
  - "**/next.config.*"
  - "**/supabase/**"
---

# Web App Standards

> Loads when Claude works on a web app file. To load it from the start, add `@~/.claude/rules/web.md` to a repo's `CLAUDE.md`. Not in the Codex/OpenCode exports.

## Web stack defaults

| Layer | Default |
|---|---|
| Internal tools | Promote a Streamlit tool to a Next.js app once it needs auth or real users |
| Product apps | Next.js (App Router) + React + TypeScript strict + Tailwind; Supabase (Postgres, auth, storage) with generated types and SQL migrations; Vitest + Playwright |
| Content sites | Astro |
| Typed boundary | FastAPI's OpenAPI spec generates the TypeScript client; one contract between web and ML services |
| JS tooling | `npm`, ESLint + Prettier |
| Hosting | Frontends and static sites on a managed host; FastAPI/ML services as Docker on k3s; Supabase cloud for the database |

Not for new web projects: Prisma, yarn.

## Rules

- Next.js App Router: Server Components by default; `"use client"` only where interactivity needs it.
- Supabase: generated types (`supabase gen types`), row-level security on every table, schema changes as SQL migrations through the Supabase CLI, not dashboard-only edits.
- Nothing secret in the client bundle. Only `NEXT_PUBLIC_*` is public; the service-role key is server-only.
- Authorize on the server for every mutation. Hiding a button is not access control.
- Tailwind for styling. Semantic HTML, labelled inputs, keyboard-reachable controls, alt text.
- Playwright covers each critical flow (sign-in, the main happy path) and runs in CI.
- Astro sites ship zero JS by default; add an island only when needed.
- Separate env per environment; preview deploys for pull requests.
