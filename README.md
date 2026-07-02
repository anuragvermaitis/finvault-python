# FinVault API

FinVault API is a production-oriented FastAPI backend for a personal finance and investment platform. It is structured for a fintech startup baseline: clear module boundaries, explicit service and repository layers, PostgreSQL persistence, Redis-backed infrastructure, JWT authentication, refresh-token rotation, Celery background jobs, Dockerized runtime, Nginx reverse proxy, and CI.

## Stack

- Python 3.12, FastAPI, Pydantic v2
- SQLAlchemy 2.0 async ORM, Alembic, PostgreSQL
- Redis, Celery
- JWT access tokens, persisted refresh tokens, bcrypt password hashing
- Docker, Docker Compose, Nginx
- Pytest, Ruff, GitHub Actions
- S3 presigned upload helper

## Architecture

```mermaid
flowchart LR
    Client[Web or Mobile Client] --> Nginx[Nginx Reverse Proxy]
    Nginx --> API[FastAPI App]
    API --> Routers[Module Routers]
    Routers --> Services[Service Layer]
    Services --> Repositories[Repository Layer]
    Repositories --> Postgres[(PostgreSQL)]
    API --> Redis[(Redis Rate Limits)]
    Services --> Celery[Celery Worker]
    Celery --> Redis
    Celery --> SMTP[SMTP Provider]
    Services --> S3[AWS S3]
```

## ER Diagram

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : owns
    USERS ||--o{ REFRESH_TOKENS : has
    USERS ||--o{ TRANSACTIONS : creates
    USERS ||--o{ BUDGETS : defines
    USERS ||--o{ INVESTMENTS : owns
    USERS ||--o{ HOLDINGS : holds
    USERS ||--o{ NOTIFICATIONS : receives
    ACCOUNTS ||--o{ TRANSACTIONS : contains
    ACCOUNTS ||--o{ INVESTMENTS : contains
    INVESTMENTS ||--o{ HOLDINGS : has
```

## Project Structure

```text
app/
  api/v1/router.py
  core/          # settings, security, logging, celery, storage, base repository
  db/            # SQLAlchemy base, session, model registry
  modules/
    auth/
    users/
    accounts/
    transactions/
    budgets/
    investments/
    analytics/
    notifications/
```

Each domain module owns its model, schemas, repository, service, router, and tests. Routers handle HTTP concerns, services own business workflows, repositories isolate persistence, and models describe database state.

## Local Development

1. Copy environment variables:

```bash
cp .env.example .env
```

2. Start infrastructure and API:

```bash
docker compose up --build
```

3. Run migrations:

```bash
docker compose exec api alembic upgrade head
```

4. Open API docs:

```text
http://localhost:8000/api/v1/docs
```

## Core API Areas

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/verify-email`
- `POST /api/v1/auth/password-reset/request`
- `GET /api/v1/users/me`
- `POST /api/v1/accounts`
- `POST /api/v1/transactions`
- `POST /api/v1/budgets`
- `POST /api/v1/investments`
- `GET /api/v1/analytics/net-worth`
- `POST /api/v1/notifications`

## Architectural Decisions

**Async SQLAlchemy:** FastAPI is async-native. Async DB sessions prevent worker starvation under concurrent IO.

**Repository pattern:** Queries are centralized per aggregate. This keeps route handlers clean and makes ownership filters reusable.

**Service layer:** Business workflows such as registration, token rotation, transaction balance updates, and notification dispatch live outside HTTP code.

**Refresh token rotation:** Refresh tokens are stored hashed with a unique `jti`. On refresh, the old token is revoked and a new pair is issued.

**Decimal money fields:** Financial amounts use `Decimal` and `NUMERIC`, avoiding binary floating-point rounding errors.

**Normalized schema:** Users, accounts, transactions, budgets, investments, holdings, notifications, and refresh tokens are separated to avoid duplicated mutable state.

**Read-model analytics:** Analytics endpoints aggregate transaction and holding data on demand. This is correct for a first production baseline; materialized rollups can be added when usage patterns justify it.

**Celery for side effects:** Email delivery is asynchronous so auth and notification endpoints do not block on SMTP latency.

**Environment-driven config:** All secrets and infrastructure endpoints are injected through environment variables. No production secret belongs in the repository.

**Nginx boundary:** Nginx terminates public traffic, forwards proxy headers, and is ready for HTTPS certificates.

## AWS EC2 Deployment

1. Provision an Ubuntu EC2 instance and attach a security group allowing `22`, `80`, and `443`.
2. Install Docker and Compose:

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin
sudo usermod -aG docker ubuntu
```

3. Clone the repository, create `.env`, and set production values:

```bash
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<long-random-secret>
DATABASE_URL=postgresql+asyncpg://...
SYNC_DATABASE_URL=postgresql+psycopg://...
REDIS_URL=redis://redis:6379/0
BACKEND_CORS_ORIGINS=["https://app.example.com"]
```

4. Start services and migrate:

```bash
docker compose up -d --build
docker compose exec api alembic upgrade head
```

5. Point your domain to the EC2 public IP.
6. Issue HTTPS certificates with Certbot or mount certificates into `nginx/certs` and enable the HTTPS server block in `nginx/finvault.conf`.
7. For a serious production environment, move PostgreSQL to RDS, Redis to ElastiCache, and ship logs to CloudWatch.

## CI/CD

GitHub Actions runs Ruff, Pytest, and a Docker build on pull requests and pushes to `main`. Add registry credentials later to push the image to ECR or GHCR, then deploy on EC2 via SSH or a managed runner.

## Testing

```bash
pip install ".[dev]"
pytest
ruff check .
```

The current tests cover app bootstrap, password hashing, JWT token type enforcement, and schema validation. Integration tests should be expanded with a disposable PostgreSQL container before accepting production traffic.
