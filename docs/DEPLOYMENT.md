# GODASE AI — Deployment, Backup & Restore Guide

## 1. Prerequisites
- Linux host (Ubuntu 22.04/24.04 or equivalent) with **Docker 24+** and **Docker Compose v2+**
- Or local runtimes: **Python 3.12+ (`uv`)**, **Node.js 22+**, **PostgreSQL 16 + `pgvector`**, **Redis 7**

---

## 2. Production Docker Compose Deployment

1. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and replace:
   - `APP_ENV=production` (enforces startup rejection of placeholder secrets/bootstrap credentials and defaults `SEED_DEMO_RECORDS` to `false`)
   - `SECRET_KEY` (64+ random hex chars)
   - `SESSION_TOKEN_SECRET`
   - `POSTGRES_PASSWORD`
   - `BOOTSTRAP_ADMIN_EMAIL` & `BOOTSTRAP_ADMIN_PASSWORD` (rotate immediately after first login)
   - `GEMINI_API_KEY` or `OPENAI_API_KEY` (and set `AI_PROVIDER=gemini` or `openai`, or keep `auto`)
   - `CORS_ALLOWED_ORIGINS` (exact production domains)

2. Build & start all services (`postgres`, `redis`, `api`, `admin`, `widget-demo`, `nginx`, with non-root container users `appuser`/`nextjs` and `--proxy-headers` enabled):
   ```bash
   docker compose up --build -d
   ```

3. Run Alembic database migrations inside `api` container (applies `0001_initial_schema` & `0002_index_parity`):
   ```bash
   docker compose exec api alembic upgrade head
   ```

4. Verify service health (`http://localhost:8080/api/v1/ready` returns `503` if PostgreSQL is unreachable, `200` when ready):
   ```bash
   curl -fsS http://localhost:8080/api/v1/health
   curl -fsS http://localhost:8080/api/v1/ready
   ```

5. Terminate with TLS (HTTPS):
   Place a TLS terminator (Certbot / Cloudflare / Azure Front Door / Load Balancer) in front of Nginx port 80, enforcing TLS 1.2+ and HSTS.

---

## 3. Running Locally Without Docker (Development)

1. **Backend API (`apps/api`):**
   ```bash
   uv venv apps/api/.venv --python 3.12
   uv pip install --python apps/api/.venv/Scripts/python.exe -e "apps/api[dev]"
   # With Postgres reachable:
   # cd apps/api && .venv/Scripts/alembic upgrade head
   apps/api/.venv/Scripts/uvicorn.exe app.main:app --app-dir apps/api --host 0.0.0.0 --port 8000
   ```
2. **Customer Chat Widget (`apps/widget`):**
   ```bash
   npm install --workspace=@godase-ai/widget --include-workspace-root
   npm --workspace=@godase-ai/widget run build
   ```
3. **Admin Dashboard (`apps/admin`):**
   ```bash
   npm install --workspace=@godase-ai/admin --include-workspace-root
   npm --workspace=@godase-ai/admin run build
   npm --workspace=@godase-ai/admin run start
   ```

---

## 4. Database Backup & Restore

### Backup PostgreSQL (`pgvector` database)
```bash
docker exec -t godase-ai-postgres pg_dump -U godase -d godase_ai -F c -f /tmp/godase_ai_backup.dump
docker cp godase-ai-postgres:/tmp/godase_ai_backup.dump ./backups/godase_ai_$(date +%Y%m%d_%H%M).dump
```

### Restore PostgreSQL
```bash
docker cp ./backups/godase_ai_backup.dump godase-ai-postgres:/tmp/restore.dump
docker exec -t godase-ai-postgres pg_restore -U godase -d godase_ai --clean --if-exists /tmp/restore.dump
```
*(After restoring, run `alembic upgrade head` inside the `api` container to ensure schema migrations are up to date.)*
