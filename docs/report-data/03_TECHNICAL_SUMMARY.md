# Technical Summary

## What CompareService Does

CompareService is a new microservice that enables product comparison functionality in the Online Boutique e-commerce application.

### Core Functionality
1. **Input**: Accepts 2-3 product IDs via HTTP POST to `/compare`
2. **Processing**:
   - Validates input (must be 2-3 products)
   - Fetches product details from ProductCatalogService via gRPC
   - Builds comparison data structure
   - Generates summary identifying cheapest product
   - Creates feature matrix from product categories
3. **Output**: Returns JSON with products, summary, and feature matrix

### API Endpoint
```
POST /compare
Request:  { "product_ids": ["id1", "id2", "id3"] }
Response: {
  "products": [...],
  "summary": "Product X is the cheapest at $Y.ZZ",
  "feature_matrix": {
    "features": ["category1", "category2"],
    "matrix": {
      "id1": {"category1": true, "category2": false},
      "id2": {"category1": false, "category2": true}
    }
  }
}
```

## Technology Stack
- **Language**: Python 3.11
- **Framework**: Flask (HTTP server)
- **Communication**: gRPC client to ProductCatalogService
- **Containerization**: Docker
- **Orchestration**: Kubernetes

## Integration Points

### 1. Frontend Integration
- Frontend (Go) calls CompareService via HTTP
- User selects products with checkboxes
- Compare bar appears when 2+ selected
- Comparison view displays results in table format

### 2. ProductCatalogService Integration
- CompareService calls ProductCatalogService via gRPC
- Uses existing `GetProduct` RPC to fetch product details
- Reuses existing protobuf definitions (`demo.proto`)

### 3. Kubernetes Deployment
- Deployment manifest: `kubernetes-manifests/compareservice.yaml`
- Service exposed internally on port 8080
- Integrated with Skaffold for local development

## Architecture Diagram
```
[Browser]
    |
    v (HTTP)
[Frontend Service]
    |
    v (HTTP POST /compare)
[CompareService]
    |
    v (gRPC GetProduct)
[ProductCatalogService]
```

## Microservice Principles Applied

### 1. Single Responsibility
- CompareService only handles comparison logic
- Does not duplicate product storage (fetches from catalog)

### 2. Loose Coupling
- Communicates via well-defined APIs (HTTP, gRPC)
- No shared database with other services
- Can be deployed/scaled independently

### 3. Independent Deployment
- Own Dockerfile and container image
- Own Kubernetes deployment
- Can be updated without affecting other services

### 4. Technology Agnostic
- Python service integrates with Go frontend and Go catalog service
- Uses standard protocols (HTTP, gRPC)

## Key Files
| File | Purpose |
|------|---------|
| `src/compareservice/compareservice.py` | Main Flask application |
| `src/compareservice/compare_logic.py` | Business logic functions |
| `src/compareservice/Dockerfile` | Container build |
| `kubernetes-manifests/compareservice.yaml` | K8s deployment |
| `src/frontend/templates/compare.html` | Comparison view UI |
