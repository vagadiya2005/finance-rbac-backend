import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.api.v1.router import router
from app.exceptions.exception_handlers import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)   # ← only runs on actual server start
    yield
    engine.dispose()


app = FastAPI(
    title="Finance Data Processing & Access Control",
    version="1.0.0",
    description="""
A production-grade fintech backend with:

- **JWT Authentication** — token contains only `user_id`
- **DB-Driven RBAC** — roles and permissions fetched fresh on every request
- **Decimal Money Handling** — IEEE 754 float issues avoided
- **Soft Delete** — financial records are never physically removed
- **SQL Aggregations** — dashboard analytics via SUM/GROUP BY at DB level
- **Audit Logging** — immutable trail of all significant actions

### Roles
| Role | Permissions |
|------|-------------|
| Viewer | read_record |
| Analyst | read_record, view_analytics |
| Admin | All permissions including manage_users |

""",
    lifespan=lifespan,
)

register_exception_handlers(app)

# ── Middleware ────────────────────────────────────────────────────────────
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