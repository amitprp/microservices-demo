# CSE Practical Part 01 — What we must do (top to bottom)

## Objective (what we are graded on)
We extend the Google Online Boutique (microservices-demo) with a NEW microservice and integrate it into the system.
The assignment is mainly about:
- working as a small team using an agile approach
- integrating a microservice properly (frontend + service API + deployment)
- focusing on ONE quality aspect (measure → improve → discuss)
The functional feature can be simple; quality + process + integration matter most.

## High-level tasks (must be done in this order)
1) Get the existing Online Boutique running
- Each team member should have a working deployment (local or cloud).
- We need confidence that we can build + deploy + access the frontend.

2) Plan a new feature as a microservice (agile)
- Write user stories.
- Define roles/responsibilities in the team.
- Use a project board to track work (Kanban or Scrum-like).
- Track progress and capture board screenshots at start/middle/end.

3) Implement the new microservice
- Must be integrated into the existing architecture:
  - frontend changes
  - service interface (RPC or HTTP)
  - data model (if needed)
  - deployment (k8s + skaffold integration ideally)
- Complexity doesn't matter for grading, so keep it clean and reliable.

4) Pick ONE focus quality and improve it
We must:
- Explain how the quality can be measured (with sources).
- Explain how it can be improved (with sources).
- Implement at least one improvement attempt.
- Discuss results (before/after, did it help?).

## Deliverables (what we submit)
A) Source code (Git repository)
- Integrated into microservices-demo (our branch or fork).
- Clear instructions to build + test + deploy.
- Preferably works via `skaffold dev`.

B) Short demo video
- Show the shop running.
- Demonstrate the new feature.
- Demonstrate what we did for the chosen quality.

C) Two-page report (+ extra page for board screenshots)
- Development approach (agile, user stories, roles).
- Technology decisions + integration points.
- Quality focus: measurement method, improvement approach, results.
- Extra page: screenshot of project board at beginning/middle/end.

## Non-goals (avoid wasting time)
- Don't build complex business logic.
- Don't redesign the whole UI.
- Don't build "real AI" infra unless it’s trivial and safe.
- Keep feature small, integrate well, and document well.