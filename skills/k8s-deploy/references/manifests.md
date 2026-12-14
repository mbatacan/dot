# Minimal k3s manifests for a model service

Replace the names, image, port, and resource numbers. All four objects share the label `app.kubernetes.io/name: model-api`.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: model-api
  labels: {app.kubernetes.io/name: model-api}
spec:
  replicas: 2
  strategy:
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  selector:
    matchLabels: {app.kubernetes.io/name: model-api}
  template:
    metadata:
      labels: {app.kubernetes.io/name: model-api}
      annotations:
        model-version: "churn-v7"            # what is actually loaded
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: api
          image: registry.example.com/model-api:1.4.2   # pinned, never :latest
          imagePullPolicy: IfNotPresent
          ports: [{containerPort: 8000}]
          envFrom:
            - configMapRef: {name: model-api-config}   # MODEL_URI, LOG_LEVEL
            - secretRef: {name: model-api-secrets}     # created out of band
          resources:
            requests: {cpu: 250m, memory: 1Gi}
            limits: {memory: 2Gi}
          startupProbe:                        # allows slow model load
            httpGet: {path: /healthz, port: 8000}
            failureThreshold: 30
            periodSeconds: 5
          readinessProbe:                      # 200 only once the model is loaded
            httpGet: {path: /ready, port: 8000}
            periodSeconds: 10
          livenessProbe:
            httpGet: {path: /healthz, port: 8000}
            periodSeconds: 20
---
apiVersion: v1
kind: Service
metadata:
  name: model-api
spec:
  selector: {app.kubernetes.io/name: model-api}
  ports: [{port: 80, targetPort: 8000}]
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: model-api
spec:
  ingressClassName: traefik                    # k3s default
  rules:
    - host: model.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service: {name: model-api, port: {number: 80}}
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: model-api
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: model-api}
  minReplicas: 2
  maxReplicas: 4
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: {type: Utilization, averageUtilization: 70}
```

Deploy and roll back:

```bash
kubectl apply --dry-run=server -f k8s/        # validate first
kubectl apply -f k8s/
kubectl rollout status deploy/model-api
kubectl rollout undo deploy/model-api         # if the new version misbehaves
```

Add TLS (cert-manager `ClusterIssuer` + a `tls:` block on the Ingress) before exposing this publicly.
