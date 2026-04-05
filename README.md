# Finance RBAC Backend

A backend system for managing personal and team financial records, built with FastAPI and PostgreSQL. The focus was on clean structure, proper access control, and making sure every meaningful action leaves a trace.

**Live API:** https://task.fynxz.com  
**Swagger Docs:** https://task.fynxz.com/docs

---

## What it does

Users can log income and expense records against their account. Access is role-based — what you can see and do depends entirely on the role assigned to your account. Admins manage users and have visibility across all data. Analysts can create and update records and access the dashboard. Viewers are read-only.

---

## Features

- JWT authentication (register + login)
- Role-Based Access Control with DB-driven permission checks
- Financial records with filtering, pagination, and soft delete
- Dashboard analytics (summary, category breakdown, trends, recent activity)
- Audit logs for every significant action
- Rate limiting on all endpoints
- Consistent error responses across the board

---

## Project Structure

```
app/
├── api/v1/routes/       # Route handlers (auth, users, records, dashboard, audit-logs)
├── core/                # Config, database setup, JWT, rate limiter
├── dependencies/        # Auth guards (get_current_user, require_permission)
├── models/              # SQLAlchemy models
├── repositories/        # DB query layer
├── schemas/             # Pydantic request/response models
├── services/            # Business logic
├── exceptions/          # Custom exceptions + unified error handlers
├── utils/               # ID generation, timezone helpers
└── values/              # Constants, enums, seed data
scripts/
└── seed.py              # Seeds roles, permissions, and sample users
```

The code follows a layered architecture: routes call services, services call repositories. Business logic stays in services and doesn't leak into routes or repository methods.

---

## Authentication

**POST** `/api/v1/auth/register` — creates an account and returns a token immediately  
**POST** `/api/v1/auth/login` — verifies credentials and returns a token

The JWT contains only `user_id`. Role and permissions are **not embedded in the token** — they're fetched fresh from the database on every request. This means if you update a user's role, the change takes effect on their very next API call without needing to re-issue a token.

Passwords are hashed with bcrypt (configurable rounds via env).

To use a protected endpoint, pass the token in the `Authorization` header:
```
Authorization: Bearer <your_token>
```

---

## Role-Based Access Control

Roles and permissions are stored in the database and checked at the dependency layer on every request.

| Role | Permissions |
|---|---|
| **Viewer** | Read their own financial records |
| **Analyst** | Create, read, update records + access dashboard analytics |
| **Admin** | Everything — includes user management, all records, audit logs, and all analytics |

The permission check happens in `require_permission()` — a FastAPI dependency that queries the `role_permissions` table and rejects with `403` if the required permission is missing. All access scoping (who sees whose data) is handled in the service layer, not the database layer.

Financial records are automatically scoped: Viewers and Analysts only ever see their own data. Admins see everything.

---

## API Overview

All routes are under `/api/v1/`. Full details with request/response examples are in [Swagger](https://task.fynxz.com/docs).

| Module | Prefix | Description |
|---|---|---|
| Auth | `/api/v1/auth` | Register and login |
| Users | `/api/v1/user` | Create, list, update, deactivate users (Admin only) |
| Records | `/api/v1/record` | Create, list, get, update, soft-delete financial records |
| Dashboard | `/api/v1/dashboard` | Summary, category breakdown, monthly trends, recent activity |
| Audit Logs | `/api/v1/audit-logs` | Paginated activity logs with filters |

---

## Audit Logs

Every meaningful action is logged: logins, registrations, record creation/updates/deletes, user management operations. Each log entry captures the action type, affected entity, actor's user ID, and the originating IP address.

- **Admins** can see all logs and filter by user, entity, action, or IP
- **Analysts** can only see their own activity
- **Viewers** get `403`

---

## Rate Limiting

Limits are enforced using [SlowAPI](https://github.com/laurentS/slowapi). When authenticated, limits are keyed by user ID. For unauthenticated endpoints (auth routes), the IP address is used.

| Endpoint type | Limit |
|---|---|
| Auth (login, register) | 5 requests / minute |
| General APIs | 20 requests / minute |
| Audit Logs | 10 requests / minute |

Hitting a limit returns `429 Too Many Requests`.

---

## Error Responses

All errors follow the same shape:

```json
{
  "error": "Short message",
  "code": "ERROR_CODE",
  "details": "More context if available",
  "path": "/api/v1/...",
  "timestamp": "2026-04-05T04:00:00Z"
}
```

Common status codes: `401` (invalid/missing token), `403` (no permission), `404` (not found), `409` (conflict), `422` (validation), `429` (rate limit), `503` (DB unavailable).

---

## Soft Delete

Financial records are never physically deleted. Deleting a record sets a `deleted_at` timestamp. Deleted records are excluded from all standard list and dashboard queries, but they remain in the database for audit purposes. The same pattern applies to user deactivation — deactivated users aren't removed, just marked as `is_active = false`.

---

## Tech Stack

- **FastAPI** — API framework
- **PostgreSQL** — primary database (hosted on Supabase)
- **SQLAlchemy** — ORM
- **python-jose** — JWT
- **passlib / bcrypt** — password hashing
- **SlowAPI** — rate limiting
- **Loguru** — logging
- **Pydantic v2** — request validation and settings
- **Docker** — containerized deployment (multi-stage build, non-root user)

---

## Setup

### Option A — Local (Python)

**1. Clone the repo**
```bash
git clone <repo-url>
cd finance-rbac-backend
```

**2. Create a virtual environment and install dependencies**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**3. Configure environment variables**

Copy the example below into a `.env` file and fill in your values:
```env
DEBUG=false
ENVIRONMENT=production
DATABASE_URL=postgresql://user:password@host:port/dbname
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
BCRYPT_ROUNDS=12
PORT=8000
```

**4. Seed the database**

This creates roles, permissions, and three sample users.
```bash
python -m scripts.seed
```

Sample accounts created by the seed:
| Email | Password | Role |
|---|---|---|
| admin@fintech.com | T42#@fwDER3 | Admin |
| alice@fintech.com | @efWe3KT42f | Analyst |
| victor@fintech.com | 5FqFE232nVg | Viewer |

**5. Run the server**
```bash
uvicorn main:app --reload --port 8000
```

---

### Option B — Docker Compose

Runs the app container using your `.env` for configuration. Make sure your `DATABASE_URL` in `.env` points to an accessible database (e.g. Supabase, RDS, or a local Postgres instance).

**1. Configure your `.env`**
```env
DEBUG=false
ENVIRONMENT=production
DATABASE_URL=postgresql://user:password@host:port/dbname
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
BCRYPT_ROUNDS=12
PORT=8000
```

**2. Start the app**
```bash
docker compose up --build
```

The app will be available on port `8000`.

**3. Seed the database**

In a separate terminal:
```bash
docker compose exec app python -m scripts.seed
```

**4. Stop**
```bash
docker compose down
```

---

## Deployed API

**Base URL:** https://task.fynxz.com  
**Swagger UI:** https://task.fynxz.com/docs

You can test everything directly from the Swagger UI — register an account, grab the token from the response, click **Authorize**, and all endpoints unlock.

### Test Accounts

The following accounts are pre-seeded on the deployed instance. Use them to test different access levels without registering:

| Email | Password | Role |
|---|---|---|
| admin@fintech.com | T42#@fwDER3 | Admin |
| alice@fintech.com | @efWe3KT42f | Analyst |
| victor@fintech.com | 5FqFE232nVg | Viewer |

Log in via `POST /api/v1/auth/login`, copy the `access_token`, click **Authorize** in Swagger, and paste it as `Bearer <token>`.

---

## Assumptions

- Each user has exactly one role. There's no multi-role support currently.
- Roles and permissions are seeded manually via `scripts/seed.py`. There's no admin UI or API to manage them.
- The `Analyst` role can delete their own records (this was a deliberate design choice to give them meaningful write access).
- Financial amounts are stored as `DECIMAL(19, 4)` to handle large values without floating-point precision issues.
- All timestamps are stored in UTC.

---

## Tradeoffs

- **Roles loaded from DB on every request** — adds a small DB hit per request, but ensures role changes take effect immediately without token invalidation. For this scale, it's worth the tradeoff.
- **No Alembic migrations** — tables are created at startup via `Base.metadata.create_all`. Simpler to set up, but not ideal for production schema changes. Would switch to Alembic for anything beyond a demo.
- **CORS is open (`*`)** — fine for a testing environment, but would need to be scoped to specific origins in production.

---

## What I Focused On

- Getting the RBAC model right — permissions are flexible and DB-driven, not hardcoded in conditionals scattered around the codebase
- Consistent error handling — one factory function, one shape, used everywhere
- Audit coverage — every sensitive action is logged with enough context to be useful
- Clean layering — routes don't touch the DB, services don't know about HTTP, repositories don't know about business rules

---

## Potential Improvements

- Add Alembic for proper migration management
- Introduce refresh tokens to avoid forcing re-login after expiry
- Add email verification on registration
- Move permission checks to middleware instead of per-route dependencies for better scalability
- Add an admin API for managing roles and permissions dynamically
