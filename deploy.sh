#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="traffic-app"

echo "Starting Minikube..."
minikube start

echo "Building images inside Minikube..."
minikube image build -t traffic-backend:latest -f Dockerfile.backend .
minikube image build -t traffic-frontend:latest -f Dockerfile.frontend .

echo "Applying Kubernetes manifests..."
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/prometheus/configmap.yaml
kubectl apply -f k8s/prometheus/deployment.yaml
kubectl apply -f k8s/grafana/deployment.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/services.yaml

echo "Waiting for deployments..."
kubectl rollout status deployment/backend -n "$NAMESPACE" --timeout=180s
kubectl rollout status deployment/frontend -n "$NAMESPACE" --timeout=120s
kubectl rollout status deployment/prometheus -n "$NAMESPACE" --timeout=120s
kubectl rollout status deployment/grafana -n "$NAMESPACE" --timeout=120s

echo
echo "Frontend   : $(minikube service frontend-service -n "$NAMESPACE" --url)"
echo "Prometheus : $(minikube service prometheus-service -n "$NAMESPACE" --url)"
echo "Grafana    : $(minikube service grafana-service -n "$NAMESPACE" --url)"
echo "Grafana login: admin / admin"
