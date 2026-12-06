# Project Board Starter (user stories + tasks)

## User stories
US1 — Product selection
"As a customer, I want to select products for comparison so I can evaluate options."

US2 — Comparison view
"As a customer, I want to see selected products side-by-side so I can compare price and description."

US3 — Robustness
"As a developer, I want the compare service to validate input so it fails clearly and safely."

US4 — Quality focus (choose one)
"As a team, we want to improve <QUALITY> with measurable evidence."

## Tasks (suggested)
### Setup
- [ ] Run Online Boutique locally (each teammate)
- [ ] Create repo branch + board columns (Todo / Doing / Done)

### Backend (compareservice)
- [ ] Define API (proto or HTTP)
- [ ] Implement Compare endpoint
- [ ] Call productcatalogservice to fetch product data
- [ ] Add error handling + logging
- [ ] (Optional) summary generation

### Frontend
- [ ] Add compare checkbox on product cards
- [ ] Add selection state (max 3)
- [ ] Add compare bar
- [ ] Implement compare modal/page UI
- [ ] Call compareservice and render table

### Deployment
- [ ] Dockerfile for compareservice
- [ ] K8s manifests
- [ ] Integrate into skaffold

### Quality focus (example: Testing)
- [ ] Unit tests for compareservice
- [ ] Integration test for compare API
- [ ] CI pipeline step (if applicable in repo)
- [ ] Document results (screenshots/logs)

### Documentation + submission
- [ ] README instructions
- [ ] Demo video recording
- [ ] Two-page report
- [ ] Board screenshots (start/mid/end)