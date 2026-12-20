# Implementation Plan — Compare Products

## Architecture decision: API style
We must choose one:

### Option A — gRPC (matches existing repo style)
Pros:
- consistent with Online Boutique
- type-safe via protobuf
Cons:
- slightly more setup (proto + generated stubs)

### Option B — HTTP/JSON (simpler to implement)
Pros:
- fast to build, easy debugging with curl
Cons:
- less consistent with repo style

Recommendation:
- Use gRPC if we want maximal alignment with the demo.
- Use HTTP if time is tight.

## compareservice (backend)
### Endpoints
If HTTP:
- POST /compare
  - request: { product_ids: string[] }
  - response: { products: [...], summary?: string }

If gRPC:
- service CompareService { rpc Compare(CompareRequest) returns (CompareResponse); }

### Backend steps
1) Validate request:
- must have 2–3 IDs
2) Fetch product details:
- call ProductCatalogService for each ID (or a batch if available)
3) Build response:
- include name, price, description
4) (Optional) summary:
- cheapest product name
- basic keyword extraction from descriptions
5) Return response

### Observability
- log request count + latency + selected IDs count
- return clear errors for invalid input

## Frontend integration
### Minimal UI changes
1) Add "Compare" checkbox to each product card
2) Maintain compare selection state (max 3 IDs)
3) Show Compare bar when selected >= 2
4) On Compare click:
- call compareservice with selected IDs
- render table in modal/page

### Comparison view format
- column per product
- rows: Name, Price, Description, (optional) Summary

## Deployment integration
1) Add Dockerfile for compareservice
2) Add Kubernetes manifests:
- Deployment + Service
3) Integrate with skaffold config:
- ensure compareservice is built and deployed with `skaffold dev`
4) Ensure frontend can reach compareservice:
- via internal service DNS name in cluster

## Repo hygiene
- Put all changes on a feature branch
- Update README with run/test instructions
- Add screenshots for report/video