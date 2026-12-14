---
name: app-deploy
description: >-
  Plan or review deployment of a web app or service per the default hosting split — Next.js/Astro
  on a managed host, FastAPI as Docker on k3s, Supabase for data — with CI in GitHub Actions,
  secrets, migration ordering, smoke tests, and rollback. Usage: /app-deploy <path-or-description>
---

Plan or review the deployment of: $ARGUMENTS

No argument: review the deployment of the current project.

Examples:
- `/app-deploy`
- `/app-deploy apps/web`
- `/app-deploy Next.js front end plus a FastAPI scorer`

The argument is a project path (review) or a description (design). Make a concrete recommendation on each item, not a menu of options.

## Step 1: Classify what is being deployed

- **Next.js or Astro site/app** → managed host (Vercel, Cloudflare Pages, or GitHub Pages for pure static).
- **FastAPI or other container service** → Docker image on k3s.
- **Database changes** → Supabase migrations, applied in a defined order relative to the app (see Step 3).
- **Model batch jobs or serving** → not this skill; use `/deploy` (Databricks).

If it is a mix, handle each part and state the order they ship in.

## Step 2: Work through the checklist

`references/checklist.md` covers environments and secrets, CI/CD, preview deploys, the managed-host and k3s paths, health and smoke tests, and rollback. For a container service, write the Dockerfile with `/docker-patterns` first. If `/k8s-deploy` is available in this session, use it for the k3s manifests rather than duplicating them.

## Step 3: Order schema and app changes safely

State the ship order explicitly: backward-compatible migration first, then the app that uses it, then (later) the cleanup migration. See `/database-migrations`. A deploy that needs the new schema and the old app to both work at once is the main source of outages.

## Step 4: Validate without deploying

Run the project's tests and build. For Docker, `docker build`. For k3s manifests, `kubectl apply --dry-run=client` (and `--dry-run=server` if a cluster is reachable). For GitHub Actions, check the workflow syntax if `actionlint` is installed. Do not deploy, push images, or apply to a cluster unless the user asks.

## Step 5: Report

The target per component, the ship order, required secrets and where they live, the CI workflow, the smoke test, and the exact rollback command for each component. Mark what is blocking vs. nice-to-have.
