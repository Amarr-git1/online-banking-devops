# Online Banking Application – DevOps Prototype

A prototype online banking app (Python Flask) with an automated DevOps pipeline:
**Git** (source control) → **Jenkins** (build + test) → **Docker** (package + deploy).

> ⚠️ All banking data is **simulated** (in-memory, fake users/accounts). No real data is used.

## Features
| Feature | Where |
|---|---|
| User login / logout (hashed passwords, session) | `/login`, `/logout` |
| Account balance enquiry | Dashboard, `GET /api/balance` |
| Fund transfer simulation (validated) | `/transfer`, `POST /api/transfer` |
| Transaction history | Dashboard, `GET /api/transactions` |
| Health check (for Docker/Jenkins) | `GET /health` |

**Demo users:** `alice/alice123` (ACC1001), `bob/bob123` (ACC1002), `charu/charu123` (ACC1003)

## Project Structure
```
bank/              Flask app (routes, services, templates)
tests/             pytest unit + integration tests (JUnit-style XML report)
Dockerfile         Container image (gunicorn, non-root, healthcheck)
docker-compose.yml One-command deployment
Jenkinsfile        CI/CD pipeline
```

## Run Locally
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python wsgi.py                # http://localhost:5000
pytest                        # run tests
```

## Run with Docker
```bash
docker compose up -d --build  # http://localhost:5000
docker compose down
```

## Git Workflow
```bash
git init
git add .
git commit -m "Initial commit: online banking prototype with DevOps pipeline"
git branch -M main
git remote add origin https://github.com/<your-username>/online-banking-devops.git
git push -u origin main
```
Suggested practice: work on `feature/*` branches → open Pull Request → Jenkins runs tests → merge to `main`.

## Jenkins Setup
1. Install Jenkins with the **Docker Pipeline** and **JUnit** plugins; the agent needs Python 3, Docker and `curl`.
2. New Item → **Multibranch Pipeline** → add your GitHub repo URL.
3. Jenkins detects the `Jenkinsfile` and runs on every push (add a GitHub webhook to `<jenkins-url>/github-webhook/`).

### Pipeline Stages
`Checkout → Install Dependencies → Lint → Unit & Integration Tests → Build Docker Image → Smoke Test Container → Deploy (main only)`

## How DevOps Improves Collaboration and Reliable Delivery
| Practice | Benefit to Dev ↔ Ops collaboration | Reliability gain |
|---|---|---|
| **Git** + branches/PRs | One source of truth; code review and full history shared by both teams | Easy rollback, traceable changes |
| **Jenkins CI** | Every commit is built and tested automatically; both teams see the same results | Bugs caught early, before deployment |
| **Automated tests** (pytest/JUnit-style) | Developers define quality gates Ops can trust | Regressions blocked by the pipeline |
| **Docker** | "Works on my machine" eliminated – identical image in dev, test and production | Consistent, repeatable deployments |
| **docker-compose + healthcheck** | Ops can deploy with one command, no manual setup | Automatic restart and health monitoring |
| **Infrastructure as code** (`Jenkinsfile`, `Dockerfile`) | Ops config lives in the repo, reviewed like code | Auditable, reproducible delivery |

**Before DevOps:** developers hand over code → manual build → manual deploy → blame on failure.
**With DevOps:** commit → automatic build/test → automatic container → automatic deploy, with shared ownership.

## Tools Used
Git · Jenkins · Docker · pytest (Python equivalent of JUnit) · Python Flask · gunicorn
