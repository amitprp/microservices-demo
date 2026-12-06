# Quality Focus — pick ONE and implement it properly

We must choose one "focus quality" and do:
1) measurement method
2) improvement strategy (with sources)
3) implement improvement
4) evaluate results

## Recommended quality options (choose one)

### Option 1 — Testing quality (easiest to prove)
Measurement:
- number of automated tests
- pass/fail in CI
Improvement:
- add unit tests for compareservice
- add integration test for API contract
- add minimal frontend test if feasible
Evaluation:
- test suite runs in CI, prevents regressions

### Option 2 — Performance/latency (also strong)
Measurement:
- compare endpoint latency (p50/p95)
- requests per second under simple load
Improvement:
- cache product info in compareservice
- reduce number of calls to productcatalogservice
Evaluation:
- before/after latency chart/table

### Option 3 — Observability (logs/metrics)
Measurement:
- do we have structured logs / metrics / traces?
Improvement:
- add structured logs (request id, latency)
- expose Prometheus metrics if easy
Evaluation:
- demo dashboards or log queries

## Suggested pick
Pick Option 1 (Testing) unless the team is confident with benchmarking tools.

## Required report structure for quality
- How can quality be measured? (with sources)
- How could it be improved? (with sources)
- What we changed
- Did it work? Evidence + discussion