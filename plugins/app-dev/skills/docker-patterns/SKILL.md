---
name: docker-patterns
description: >-
  Write or review a Dockerfile and docker-compose setup for Python (uv) and Node (Next.js/Astro)
  projects — multi-stage builds, non-root user, pinned bases, layer caching, healthchecks, no
  secrets in images. Usage: /docker-patterns <path-or-description>
---

Write or review the container setup for: $ARGUMENTS

No argument: review the current project's `Dockerfile`, or write one if it has none.

Examples:
- `/docker-patterns`
- `/docker-patterns services/scoring/`
- `/docker-patterns FastAPI service on uv`

The argument is a project path (review or add a Dockerfile) or a description of the service. Detect the runtime from `pyproject.toml` / `uv.lock` (Python) or `package.json` / `package-lock.json` (Node).

## Step 1: Work through the checklist

`references/checklist.md` covers base images, multi-stage builds, dependency caching, the non-root user, signals, healthchecks, secrets, `.dockerignore`, and a compose setup for local development. `references/templates.md` has annotated Dockerfiles for a uv-based FastAPI service and a Next.js app to start from when writing one.

## Step 2: Validate without side effects

If Docker is available, run `docker build` to confirm it builds and report the image size. If `hadolint` is installed, run it. Do not push images, run containers against real data, or `docker system prune`. If Docker is not running, say the Dockerfile was not built.

## Step 3: Report

For a review: findings (broken or insecure first, then size and cache efficiency). For new files: the Dockerfile, `.dockerignore`, and compose file, plus the build and run commands.

Deployment of the image is a separate concern: see `/app-deploy`.
