---
name: k8s-deploy
description: >-
  Produce or review Kubernetes manifests for serving a model (or a small data service) on k3s —
  Deployment, Service, Traefik Ingress, probes, resources, secrets, HPA, rollout/rollback. Usage:
  /k8s-deploy <path-or-description>
---

Produce or review the k3s deployment for: $ARGUMENTS

No argument: review the manifests in the repo (`k8s/`, `deploy/`, a `Dockerfile`). If there are none, ask what service to design for.

Examples:
- `/k8s-deploy`
- `/k8s-deploy deploy/k8s/`
- `/k8s-deploy FastAPI churn scorer, one replica, internal only`

The argument is a directory of manifests/Dockerfile to review, or a description of the service to design for. For a design, make a concrete choice on each checklist item rather than listing options.

## Step 1: Understand the service

Find or ask for: the container image and how it starts, the port, how the model artifact gets into the container, what config and secrets it needs, and whether it is real-time or batch. Real-time means a Deployment + Service (+ Ingress). Batch means a `CronJob` or `Job`, not a Deployment.

## Step 2: Work through the checklist

`references/checklist.md` covers image tags, resources, probes, config and secrets, ingress, scaling, model artifact loading, storage, and rollout/rollback, with k3s-specific notes. `references/manifests.md` has an annotated minimal Deployment/Service/Ingress/HPA to start from when designing. Check each item against the actual manifests.

## Step 3: Cross-check with the model deployment concerns

This skill covers the cluster side. Train/serve skew, the inference contract, drift monitoring, and rollback criteria stay with `/deploy`. Run it too if this is a model service.

## Step 4: Validate without applying

Run `kubectl apply --dry-run=client -f <dir>` (and `--dry-run=server` if a cluster is reachable). Never `kubectl apply` to a real cluster unless the user asks. If `kubectl` or the cluster is unavailable, say the manifests were not validated.

## Step 5: Report

A findings table (blocking vs. nice-to-have) for a review, or the manifests plus a short deploy and rollback command list for a design.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 6 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
