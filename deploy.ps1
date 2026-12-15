$ErrorActionPreference = "Stop"

$namespace = "traffic-app"

Write-Host "Starting Minikube..."
minikube start | Out-Host

Write-Host "Building images inside Minikube..."
minikube image build -t traffic-backend:latest -f Dockerfile.backend . | Out-Host
minikube image build -t traffic-frontend:latest -f Dockerfile.frontend . | Out-Host

Write-Host "Applying Kubernetes manifests..."
kubectl apply -f k8s/namespace.yaml | Out-Host
kubectl apply -f k8s/prometheus/configmap.yaml | Out-Host
kubectl apply -f k8s/prometheus/deployment.yaml | Out-Host
kubectl apply -f k8s/grafana/deployment.yaml | Out-Host
kubectl apply -f k8s/backend-deployment.yaml | Out-Host
kubectl apply -f k8s/frontend-deployment.yaml | Out-Host
kubectl apply -f k8s/services.yaml | Out-Host

Write-Host "Waiting for deployments..."
kubectl rollout status deployment/backend -n $namespace --timeout=180s | Out-Host
kubectl rollout status deployment/frontend -n $namespace --timeout=120s | Out-Host
kubectl rollout status deployment/prometheus -n $namespace --timeout=120s | Out-Host
kubectl rollout status deployment/grafana -n $namespace --timeout=120s | Out-Host

$frontendUrl = minikube service frontend-service -n $namespace --url
$prometheusUrl = minikube service prometheus-service -n $namespace --url
$grafanaUrl = minikube service grafana-service -n $namespace --url

Write-Host ""
Write-Host "Frontend   : $frontendUrl"
Write-Host "Prometheus : $prometheusUrl"
Write-Host "Grafana    : $grafanaUrl"
Write-Host "Grafana login: admin / admin"
