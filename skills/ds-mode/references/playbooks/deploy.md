# Deploy

1. `/ml-architect` writes the deploy and operate sections of the spec: batch before online, retraining trigger, cost and latency budget.
2. `/deploy` (Databricks or general) or `/k8s-deploy` (k3s).
3. State the inference contract. Serving reuses the training transform code (`rules/ml.md`).
4. Name the rollback path and the retraining trigger before deploying.
5. Review with the `mlops-engineer` agent, then the `deploy-check` agent.
6. Roll out shadow, then canary, then A/B. The deploy and alias change need the user's approval.
7. Verify the real artifact per `skills/deploy/references/verify-artifact.md`.

Check: rollback is one step and was exercised, and the deployed artifact (not the code) was verified.
