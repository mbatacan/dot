# Container checklist

## Base and build
- [ ] Pinned base image tag (or digest), never `:latest`. Slim variants (`python:3.12-slim`, `node:22-slim`) unless a library needs more.
- [ ] Multi-stage: a build stage with compilers and dev dependencies, a final stage with only what runs.
- [ ] One process per container. Use `exec` form for `CMD` (`["uvicorn", ...]`) so signals reach the process.

## Dependency caching
- [ ] Copy dependency manifests first, install, then copy source, so code changes don't invalidate the dependency layer.
- [ ] Python: `uv sync --frozen --no-dev` from `pyproject.toml` + `uv.lock`; a `--mount=type=cache` for the uv cache.
- [ ] Node: `npm ci` (not `npm install`) from the lockfile; Next.js `output: "standalone"` to ship a minimal server.

## Security
- [ ] Runs as a non-root user (`USER app`), with files owned correctly.
- [ ] No secrets in the image: no `ENV`/`ARG` for credentials, no `.env` copied in. Inject at runtime.
- [ ] `.dockerignore` excludes `.git`, `.venv`, `node_modules`, `.env*`, data directories, caches, and test artifacts.
- [ ] No unnecessary tools (curl, compilers) left in the final stage.

## Runtime behavior
- [ ] `EXPOSE` matches the actual port; the app binds `0.0.0.0`, not `127.0.0.1`.
- [ ] A `HEALTHCHECK` (or an orchestrator probe) hits a cheap endpoint.
- [ ] Graceful shutdown: the app handles SIGTERM and finishes in-flight requests.
- [ ] Config via environment variables with sane defaults; no host paths baked in.
- [ ] Logs to stdout/stderr.

## Size and speed
- [ ] Final image is as small as reasonable. Report the size. Large model or data files are pulled at startup or baked in deliberately, not by accident.
- [ ] Build context is small (check `.dockerignore`).

## Compose (local development)
- [ ] Services declare `depends_on` with `condition: service_healthy` for Postgres.
- [ ] Named volumes for database data; bind mounts only for source in dev.
- [ ] Secrets from an untracked `.env` file; a committed `.env.example` documents the variables.
- [ ] Ports bound to `127.0.0.1` for local-only services.
