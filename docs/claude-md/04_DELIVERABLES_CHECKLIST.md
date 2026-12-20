# Deliverables Checklist (submit-ready)

## A) Source code (repo)
Must include:
- compareservice source code
- API definition (proto if gRPC, or OpenAPI-ish docs if HTTP)
- Dockerfile
- K8s manifests (Deployment + Service)
- Skaffold integration (recommended)
- Frontend changes (compare UI + view)
- README: build/test/deploy instructions
- Evidence for quality focus (tests/benchmarks/logging)

## B) Demo video (short)
Must show:
1) Existing shop running (browser)
2) Compare feature:
- select 2–3 products
- open comparison view
- show output correctness
3) Quality focus demo:
- e.g., run tests, show coverage, show benchmark before/after, show logs/metrics

## C) Two-page report (+ board screenshots page)
Report must include:
- Team process:
  - agile approach used
  - user stories
  - roles/responsibilities
- Technical summary:
  - what compareservice does
  - integration points (frontend, productcatalogservice, deployment)
  - microservice principles applied
- Quality focus:
  - measurement method + sources
  - improvement plan + sources
  - what we implemented
  - results + discussion
Extra page:
- project board screenshots: beginning, middle, end
- (also clarify who did what if grades are individual)

## Deadline awareness
- ensure all deliverables are in final form before submission