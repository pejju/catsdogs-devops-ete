# Cats vs Dogs – DevOps (MCA523-5 ETE)

Node.js voting app deployed with Kubernetes, Helm, GitHub Actions, Prometheus/Alertmanager/Grafana and Docker Compose.

| Folder / file | Question |
|---|---|
| `app/` (Node.js app, tests, Dockerfile) | Q1, Q2, Q3 |
| `k8s/deployment.yaml`, `k8s/service.yaml` | Q1(a) |
| `k8s/q1b/` (Job, CronJob, ConfigMap, Secret) | Q1(b) |
| `helm/catsdogs/` | Q1(b)-5 |
| `.github/workflows/cicd-k8s.yml` | Q2(a) CI/CD to Kubernetes |
| `monitoring/` | Q2(b) |
| `.github/workflows/node-ci.yml`, `docker-compose.yml` | Q3 |

Docker Hub image: https://hub.docker.com/r/prajwalkt123/catsdogs

## Run locally
```bash
cd app && npm ci && npm test && npm start          # http://localhost:3000
docker compose up -d                               # app + MongoDB on http://localhost:3001
kubectl apply -f k8s/namespace.yaml -f k8s/deployment.yaml -f k8s/service.yaml
helm install catsdogs-release ./helm/catsdogs -n catsdogs-helm --create-namespace
```
