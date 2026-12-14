# App deployment checklist

## Environments and secrets
- [ ] At least dev and prod, each with its own Supabase project (or branch) and its own secrets. A dev deploy must not be able to touch prod data.
- [ ] Secrets live in the platform's store (host env settings, k8s `Secret`, GitHub Actions secrets), never in the repo or image. A committed `.env.example` lists names only.
- [ ] Public vs. server-only variables are separated (`NEXT_PUBLIC_*` is public and baked at build time).
- [ ] Least-privilege keys: the Supabase service-role key is server-side only and absent from preview environments unless needed.

## CI/CD (GitHub Actions)
- [ ] On every PR: install from the lockfile, lint, type-check, unit tests, build. Playwright for critical flows.
- [ ] Python: `uv sync --frozen`, `ruff`, `ty`, `pytest`. Node: `npm ci`, `eslint`, `tsc --noEmit`, `vitest`.
- [ ] Deploy to prod only from the main branch, after checks pass. Use environment protection or a manual approval for prod.
- [ ] Actions pinned by version or SHA; workflow permissions set to least privilege; no secrets echoed.
- [ ] Container images tagged with the git SHA, pushed to a registry, never deployed as `:latest`.

## Managed host path (Next.js / Astro)
- [ ] Preview deploy per pull request, with preview-specific env vars pointing at a non-prod backend.
- [ ] Build env vars set per environment; a missing required variable fails the build loudly.
- [ ] Custom domain and HTTPS handled by the host. Redirects and headers (security headers, CSP) configured.
- [ ] Rollback is promoting the previous deployment in the host's UI or CLI.

## k3s path (FastAPI and other containers)
- [ ] Image built in CI, tagged with the SHA, pulled by the cluster. k3s uses containerd, so a locally built image must be pushed to a registry or imported on the node.
- [ ] Manifests follow `/k8s-deploy`: probes, requests/limits, Traefik ingress, secrets, rollout strategy.
- [ ] TLS configured (cert-manager or Traefik ACME). No plaintext public endpoints.
- [ ] Rollback is `kubectl rollout undo deploy/<name>`, which requires the previous image tag to still exist.

## Migration ordering
- [ ] Migration is backward compatible with the currently deployed app (expand step), so the old app keeps working while the new one rolls out.
- [ ] Destructive cleanup (drop column, drop table) ships in a later release, after nothing reads it.
- [ ] Migrations run once, as a deploy step (not at app startup on every replica).

## Verification and rollback
- [ ] A smoke test hits a real endpoint or page after deploy and fails the pipeline if it does not return the expected result.
- [ ] Health and readiness endpoints exist and are checked.
- [ ] Each component has a documented one-command rollback, and the previous version is still available.
- [ ] Logs and error tracking are reachable, so a bad deploy is noticed in minutes.
