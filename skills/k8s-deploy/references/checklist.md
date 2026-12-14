# k3s model-serving checklist

## Image
- Pinned tag or digest (git SHA or semver), never `:latest`. Rollback depends on this.
- Slim base, non-root `USER`, dependencies locked (`uv sync --frozen`), no secrets or data baked in.
- k3s uses containerd, not Docker. A locally built image must be pushed to a registry, or imported with `k3s ctr images import` on every node. `imagePullPolicy: IfNotPresent` with a fixed tag.

## Resources
- `requests` and `limits` set for CPU and memory. Models are memory-hungry at load time, so size the memory limit from observed peak, or the pod is OOMKilled on startup.
- Small single-node k3s: leave headroom for the system and Traefik. Don't request the whole node.

## Probes
- `readinessProbe` hits an endpoint that returns 200 only after the model is loaded. A plain TCP check lets traffic in before the model is ready.
- `startupProbe` with a generous `failureThreshold` for slow model loads, so the liveness probe doesn't kill the pod mid-load.
- `livenessProbe` is cheap and does not depend on downstream services.

## Config and secrets
- Non-secret settings in a `ConfigMap`, credentials in a `Secret` (env or mounted file). Never in the image or the manifest in git.
- Committed secrets: use SOPS/sealed-secrets, or create them out of band. k3s Secrets are only base64 at rest unless encryption is enabled.
- Model version/URI is a config value, so a model rollout does not need an image rebuild.

## Model artifact loading
- Pick one and say why: baked into the image (simple, immutable, large images) or pulled at startup from MLflow/S3 (small images, needs credentials and network, slower start).
- Pulling at startup: pin an exact model version (MLflow alias resolved to a version at deploy time), not "latest".

## Networking
- k3s ships Traefik as the default ingress controller (`ingressClassName: traefik`). Check no second ingress controller is assumed.
- TLS via cert-manager or Traefik's ACME resolver. No plaintext public endpoints for anything with data.
- Service type `ClusterIP` behind the Ingress. Don't expose `NodePort` publicly unless intended.

## Scaling and availability
- `replicas >= 2` and a rolling update with `maxUnavailable: 0` if downtime matters. A single-node k3s still has no node-level HA, so be honest about that.
- HPA needs `metrics-server` (bundled in k3s) and CPU requests set. Scale on CPU only if inference is CPU-bound.
- `terminationGracePeriodSeconds` long enough to finish in-flight requests.

## Storage
- k3s default StorageClass is `local-path` (node-local, no replication). Fine for caches; not durable across node loss. Don't keep the only copy of anything important on it.
- Prefer stateless pods with artifacts in object storage / the registry.

## Rollout and rollback
- `kubectl rollout status deploy/<name>` after every apply. Rollback is `kubectl rollout undo deploy/<name>`, which only works if the previous image tag still exists.
- Label every resource (`app.kubernetes.io/name`, `version`) and annotate the model version, so you can tell what is running.
- Keep manifests in git and apply from git (kustomize overlays for dev/prod, or Helm if it earns its keep). No hand-edited live resources.

## Observability
- Structured logs to stdout. Request count, latency, and error rate exposed (`/metrics`), plus the prediction distribution for drift (feeds `/drift-check`).
