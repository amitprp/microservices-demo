# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Online Boutique is a cloud-first microservices demo e-commerce application consisting of 11 microservices written in different languages, communicating over gRPC. It's designed to demonstrate Kubernetes, Istio, and Google Cloud technologies.

## Build and Deploy Commands

**Local development with Skaffold (requires Docker and Kubernetes):**
```bash
# Build and deploy all services to local cluster (Kind/Minikube/Docker Desktop)
skaffold run

# Build and deploy with hot reload for development
skaffold dev

# Deploy to GKE with custom image registry
skaffold run --default-repo=us-docker.pkg.dev/PROJECT_ID/microservices-demo

# Build using Google Cloud Build (no local Docker needed)
skaffold run -p gcb --default-repo=us-docker.pkg.dev/PROJECT_ID/microservices-demo

# Deploy with network policies
skaffold run -p network-policies

# Clean up deployed resources
skaffold delete
```

**Access the frontend:**
```bash
# Local cluster
kubectl port-forward deployment/frontend 8080:8080
# Then visit http://localhost:8080

# GKE - get external IP
kubectl get service frontend-external
```

**Apply pre-built release manifests (no build required):**
```bash
kubectl apply -f ./release/kubernetes-manifests.yaml
```

## Running Tests

**Go services (frontend, shippingservice, productcatalogservice):**
```bash
cd src/shippingservice && go test
cd src/productcatalogservice && go test
cd src/frontend/validator && go test
```

**C# cartservice:**
```bash
dotnet test src/cartservice/
```

## Architecture

All services communicate via gRPC. Protocol buffer definitions are in `protos/demo.proto`.

| Service | Language | Port | Purpose |
|---------|----------|------|---------|
| frontend | Go | 8080 | HTTP server, orchestrates calls to other services |
| cartservice | C# | 7070 | Shopping cart storage (uses Redis) |
| productcatalogservice | Go | 3550 | Product data from JSON file |
| currencyservice | Node.js | 7000 | Currency conversion |
| paymentservice | Node.js | 50051 | Payment processing (mock) |
| shippingservice | Go | 50051 | Shipping cost estimates |
| emailservice | Python | 8080 | Order confirmation emails (mock) |
| checkoutservice | Go | 5050 | Checkout orchestration |
| recommendationservice | Python | 8080 | Product recommendations |
| adservice | Java | 9555 | Context-based ads |
| loadgenerator | Python/Locust | - | Traffic simulation |

**Service dependencies:** The frontend calls productcatalog, cart, recommendation, currency, shipping, checkout, and ad services. Checkoutservice orchestrates calls to cart, productcatalog, currency, shipping, payment, and email services.

## Key Directories

- `src/` - All microservice source code, each in its own subdirectory
- `protos/` - gRPC protocol buffer definitions
- `kubernetes-manifests/` - Base Kubernetes deployment manifests
- `kustomize/` - Kustomize overlays for different deployment configurations
- `kustomize/components/` - Optional features (Istio, Spanner, Memorystore, network policies, etc.)
- `helm-chart/` - Helm chart for deployment
- `terraform/` - Terraform configuration for GKE deployment
- `release/` - Pre-built release manifests

## Generating gRPC Code

Each service has a `genproto.sh` script to regenerate gRPC stubs from `protos/demo.proto`:
```bash
cd src/<service> && ./genproto.sh
```

## Kustomize Components

Apply deployment variations by combining components:
```bash
# Build with specific components
kubectl kustomize kustomize/components/memorystore
kubectl kustomize kustomize/components/service-mesh-istio
kubectl kustomize kustomize/components/google-cloud-operations
```
