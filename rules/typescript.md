# TypeScript Standards

> Opt-in. Not imported by `claude/CLAUDE.md`; add `@~/.claude/rules/typescript.md` to a TypeScript repo's `CLAUDE.md`.

- `strict` TypeScript. No `any`: use `unknown` and narrow. No `!` non-null assertion without a comment saying why it is safe.
- Validate external input (HTTP bodies, env vars, third-party responses) at the boundary with a schema (zod) and infer types from it.
- Every promise is awaited or explicitly handled. No empty `catch`; rethrow with context.
- Types for an API you own are generated (FastAPI OpenAPI to a TypeScript client), never hand-written.
- Read env vars in one typed config module, not scattered `process.env` calls.
- ESLint + Prettier. Vitest for unit tests, Playwright for end to end.
- `npm` with the lockfile committed; pin the Node LTS version (`.nvmrc` or `engines`).
