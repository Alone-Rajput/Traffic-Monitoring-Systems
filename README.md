# TrafficVision

TrafficVision is a lightweight traffic monitoring app with:

- A cleaned-up single-page frontend for image upload and vehicle detection
- A Flask + YOLOv8 backend with Prometheus metrics
- Kubernetes manifests for Minikube
- Prometheus and Grafana ready to run locally

## Run with Minikube on Windows

From `C:\Users\sunny\Desktop\traffic montering system 1`:

```powershell
.\deploy.ps1
```

This script will:

1. Start Minikube
2. Build the frontend and backend images inside Minikube
3. Apply the Kubernetes manifests
4. Wait for the deployments to become ready
5. Print the service URLs for the app, Prometheus, and Grafana

Grafana login:

- Username: `admin`
- Password: `admin`

## Run locally without Kubernetes

Backend:

```powershell
pip install -r requirements.txt
python backend.py
```

Frontend:

- Open `Frontend.html` in a static server such as VS Code Live Server
- The page uses `http://localhost:5000` automatically when served from `localhost:5500`

## Monitoring

Prometheus scrapes the backend on:

- `/metrics`

Grafana provisions:

- A Prometheus datasource
- A TrafficVision overview dashboard

## Kubernetes files

- `k8s/backend-deployment.yaml`
- `k8s/frontend-deployment.yaml`
- `k8s/services.yaml`
- `k8s/prometheus/configmap.yaml`
- `k8s/prometheus/deployment.yaml`
- `k8s/grafana/deployment.yaml`
