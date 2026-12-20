# Quick Reference - Key Facts for Report

## Project Overview
- **Project**: Online Boutique (Google microservices demo)
- **New Service**: CompareService
- **Feature**: Compare 2-3 products side-by-side
- **Quality Focus**: Testing

## Numbers to Remember
- Tests before: **10**
- Tests after: **24**
- Increase: **+140%**
- Unit tests: **19**
- Integration tests: **5**

## Technology Used
- Python 3.11, Flask, gRPC, Docker, Kubernetes, pytest

## Key Sources to Cite
1. Martin Fowler - TestPyramid
2. ISTQB Foundation Syllabus
3. pytest documentation
4. Python unittest.mock docs

## One-Line Descriptions

**CompareService**: A microservice that compares 2-3 products and returns their details, a cheapest-product summary, and a feature matrix.

**Feature Matrix**: Shows which categories/features each product has in a boolean matrix format.

**Why Testing**: Prevents regressions, provides documentation, enables confident refactoring, integrates with CI.

## Commands to Run Tests
```bash
cd src/compareservice
python -m pytest tests/ -v
```

## File Locations
- Service code: `src/compareservice/`
- Tests: `src/compareservice/tests/`
- K8s manifests: `kubernetes-manifests/`
- Frontend: `src/frontend/`

## API Summary
```
POST /compare
Input:  {"product_ids": ["id1", "id2"]}
Output: {"products": [...], "summary": "...", "feature_matrix": {...}}
```
