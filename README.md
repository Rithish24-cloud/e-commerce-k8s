# E-commerce Kubernetes Hands-on Project

This is a beginner-friendly FastAPI e-commerce API for Docker, Kubernetes, Jenkins, Prometheus and Grafana practice.

## Project flow

```text
GitHub code push
   -> Jenkins build Docker image
   -> Docker image push / local image
   -> Kubernetes Deployment
   -> Service expose inside cluster
   -> Ingress expose outside cluster
   -> HPA autoscale pods
   -> Prometheus scrape /metrics
```

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000/docs
http://localhost:8000/health
http://localhost:8000/products
```

## Run with Docker

```bash
docker build -t ecommerce-api:latest .
docker run -p 8000:8000 ecommerce-api:latest
```

## Deploy to Kubernetes

For Minikube:

```bash
minikube start
eval $(minikube docker-env)
docker build -t ecommerce-api:latest .

kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
```

Check:

```bash
kubectl get all -n ecommerce
kubectl get pods -n ecommerce
kubectl logs -n ecommerce deploy/ecommerce-api
```

Access app:

```bash
kubectl port-forward -n ecommerce svc/ecommerce-api-service 8081:80
```

Open:

```text
http://localhost:8081/docs
```

## Ingress

Enable ingress in Minikube:

```bash
minikube addons enable ingress
kubectl apply -f k8s/ingress.yaml
```

Add this to hosts file:

```text
<minikube-ip> ecommerce.local
```

Get IP:

```bash
minikube ip
```

Open:

```text
http://ecommerce.local/docs
```

## HPA note

HPA needs metrics-server.

```bash
minikube addons enable metrics-server
kubectl get hpa -n ecommerce
```

## Prometheus

The pod has scrape annotations and exposes metrics here:

```text
/metrics
```

Prometheus can scrape:

```yaml
- job_name: ecommerce-api
  kubernetes_sd_configs:
    - role: pod
```

## Interview explanation

I created an e-commerce API and deployed it on Kubernetes. I used Deployment to run application pods, Service for internal access, ConfigMap for environment configuration, Secret for sensitive values, Ingress for external access, HPA for autoscaling, and Prometheus metrics for monitoring.
