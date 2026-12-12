# Campus Helpdesk – Issue Tracking System

A modular Flask application for campus issue reporting and resolution tracking. It includes student registration/login, private admin login, complaint submission and ownership checks, admin search/filter/status management, audit history, MySQL configuration, SQLite-backed automated tests, Docker Compose, Jenkins pipeline and Kubernetes manifests.

> **Project status:** Application source, tests and deployment configuration are provided. Run the verification commands below in your environment. This workspace does not have Docker, MySQL or a Kubernetes cluster installed, so those infrastructure deployments have not been executed here.

## Features

- Student registration, login and logout with Werkzeug password hashing.
- Admin accounts are never publicly registered. Create the first admin through a controlled one-off command or database provisioning process (see below).
- CSRF protection on forms, role checks on every protected route and per-student complaint ownership enforcement.
- Complaint IDs, category, description, campus location, priority and optional image upload (PNG/JPG/JPEG/WEBP; 5 MB maximum).
- Student dashboard, complaint history, tracking and administrative update timeline.
- Admin dashboard, search by complaint/student ID/title, category/priority/status filters and audited status updates.
- SQLAlchemy relationships and indexes; Flask-Migrate/Alembic migrations.

## 1. Local environment (Windows PowerShell)

Python 3.11 or newer is supported. From the project directory (PowerShell):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a long random `SECRET_KEY`. For local SQLite development, change `DATABASE_URL` to `sqlite:///campus_helpdesk.db` (or remove the line to use the SQLite default). For MySQL, use the connection string described below. Never commit `.env`.

## 2. Database and migrations

### SQLite development

The default configuration uses `campus_helpdesk.db` in the project directory. The repository includes an initial Alembic migration. Apply it:

```powershell
$env:FLASK_APP="run.py"
flask db upgrade
```

For later schema changes use `flask db migrate -m "describe change"` and `flask db upgrade`.

### MySQL 8

Create a database and least-privilege application user in MySQL, then set (example):

```dotenv
DATABASE_URL=mysql+pymysql://campus_user:URL_ENCODED_PASSWORD@127.0.0.1:3306/campus_helpdesk
```

Use a password URL-encoded for special characters. Apply migrations with `flask db upgrade`. Do not use `db.create_all()` in production.

## 3. Create an administrator

There is deliberately no public admin-registration route. Create an admin from a trusted terminal after migrations:

```powershell
flask shell
```

Then in the shell:

```python
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import User
admin = User(name="Campus Administrator", email="admin@your-campus.edu", password_hash=generate_password_hash("replace-with-a-long-unique-password"), role="admin")
db.session.add(admin)
db.session.commit()
```

Use a unique email and strong password, then sign in at `/auth/admin-login`. Do not use demo credentials in production.

## 4. Run and test

```powershell
python run.py
```

Open `http://127.0.0.1:5000`. Run automated tests:

```powershell
pytest -q
pytest --cov=app --cov-report=term-missing
```

Tests use isolated in-memory SQLite and do not need MySQL.

## 5. Optional development seed data

Seed data is disabled by default. Only enable it in a disposable local environment:

```dotenv
SEED_ENABLED=true
```

Then run `flask seed`. It creates `admin@campus.local` / `Admin@12345` and `student@campus.local` / `Student@12345`, plus one sample complaint. Change or remove these accounts immediately. Never enable seeding in production.

## 6. Docker Compose

Install Docker Desktop, copy `.env.example` to `.env`, set strong values for `SECRET_KEY`, `MYSQL_PASSWORD` and `MYSQL_ROOT_PASSWORD`, then run:

```bash
docker compose up --build
```

The Flask service connects to MySQL through the Compose hostname `db`, waits for the database health check, applies migrations and starts Gunicorn. MySQL data and uploaded images use named volumes. Stop with `docker compose down`; preserve data by not adding `-v`.

## 7. Jenkins CI/CD

1. Install Jenkins with Git, Pipeline and (if using GitHub webhooks) GitHub integration plugins.
2. Install Python 3.12+ and Docker Engine on the Jenkins agent; grant the agent controlled Docker access.
3. Add the repository and configure a Pipeline job to use the repository `Jenkinsfile`.
4. Configure GitHub webhook to the Jenkins endpoint and enable the GitHub push trigger (network reachability and CSRF/security configuration required).
5. Pipeline stages checkout, create Python environment, compile, run pytest and build a Docker image. The publish/deploy stages are gated by the `DEPLOY_TO_K8S` parameter and require registry host, registry username/password credential ID and a kubeconfig secret-file credential ID. Create the `campus-helpdesk-secret` Secret in the cluster out-of-band before enabling deployment. Never place credentials in source control or plain Jenkinsfile text.

## 8. Kubernetes / Minikube

Build the image and make it available to the cluster (for Minikube, `minikube image build -t campus-helpdesk:latest .`). Review and replace placeholders in `k8s/secret.yaml` securely. Apply manifests:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/persistent-volume-claim.yaml
kubectl apply -f k8s/mysql-deployment.yaml
kubectl apply -f k8s/mysql-service.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl -n campus-helpdesk rollout status deployment/mysql
kubectl -n campus-helpdesk rollout status deployment/campus-helpdesk
minikube service campus-helpdesk -n campus-helpdesk
```

For a real cloud deployment, configure a managed MySQL service or production storage, TLS ingress/load balancer, managed secrets, backups, monitoring, image registry and persistent/shared attachment storage. The included app upload volume is `emptyDir` for local demonstration; replace it with a shared PVC or object storage before using multiple replicas in production. Ensure the container image is pushed to and accessible from your cluster registry.

## 9. Git collaboration

Use feature branches such as `feature/student-dashboard` and `fix/complaint-validation`. Commit with imperative messages (`feat: add complaint tracking`, `fix: enforce complaint ownership`, `test: cover admin status updates`). Open pull requests, require tests/review, resolve conflicts and merge to `main`. Keep `.env`, credentials, local DB files and uploads out of Git.

## Folder map

```text
campus-helpdesk/
├── app/                 # Flask factory, models, routes, services, templates, static assets
├── migrations/          # Alembic migration environment/revisions
├── tests/               # Pytest workflow and authorization tests
├── docs/                # Architecture, diagrams and test plan
├── k8s/                 # Kubernetes manifests
├── config.py
├── run.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
├── .env.example
└── README.md
```

## Security and operational notes

- Set a strong secret key and database password; use a secret manager in production. Set `COOKIE_SECURE=true` when serving over HTTPS.
- Enforce HTTPS at the reverse proxy/ingress and configure secure session cookies for the production domain.
- Configure backups, log retention, upload malware scanning and a privacy/retention policy before real campus use.
- Add rate limiting, email verification, password reset and campus SSO before broad public deployment.
- Current uploads are local filesystem files. Multi-replica production should use shared/object storage.
- Admin creation is a trusted operator action; implement institutional provisioning/audit policy for production.
