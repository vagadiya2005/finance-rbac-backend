import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.core.limiter import limiter
from app.api.v1.router import router
from app.exceptions.exception_handlers import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


app = FastAPI(
    title="Finance RBAC Backend",
    version="1.0.0",
    description="""
A backend system for managing personal and team financial records, built with role-based access control (RBAC) and a clean layered architecture.

Each user belongs to one of three roles. Their role determines which APIs they can call and which data they can see.

### Roles
| Role | Permissions |
|------|-------------|
| **Viewer** | Can read their own financial records. No write access. |
| **Analyst** | Can create, read, and update records. Can also access the dashboard and analytics. |
| **Admin** | Full access — manages users, sees all records across the system, and can view audit logs. |

### How to Authenticate
1. Call `POST /api/v1/auth/register` to create an account, or `POST /api/v1/auth/login` if you already have one.
2. Copy the `access_token` from the response.
3. Click **Authorize** (top right of this page) and paste the token as: `Bearer <your_token>`.
4. All protected endpoints will now work.

### Test Accounts

The following accounts are pre-seeded and ready to use — no registration needed:

| Email | Password | Role |
|---|---|---|
| admin@fintech.com | T42#@fwDER3 | Admin |
| alice@fintech.com | @efWe3KT42f | Analyst |
| victor@fintech.com | 5FqFE232nVg | Viewer |

Use `POST /api/v1/auth/login` with any of these, then click **Authorize** above.

### Data Scoping
Most read endpoints are automatically scoped by role. If you are a Viewer or Analyst, you only ever see your own data — no extra filtering needed. Admins see everything.

### Rate Limiting
Some endpoints are rate-limited to prevent abuse and ensure fair usage. Limits vary by endpoint type:
- **Auth** (login/register) — 5 requests per minute
- **General APIs** — 20 requests per minute
- **Audit Logs** — 10 requests per minute

If you hit a limit, you'll receive a `429 Too Many Requests` response. Wait a moment and try again.

### Error Responses
All errors are returned in a consistent format:
```json
{ "error": "Short message", "details": "More context if available" }
```
Common codes: `401` unauthorized, `403` forbidden, `404` not found, `422` invalid input, `429` rate limit exceeded.
""",
    lifespan=lifespan,
)

register_exception_handlers(app)

# Attach limiter state so slowapi can find it on each request
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

PORT = settings.PORT

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
