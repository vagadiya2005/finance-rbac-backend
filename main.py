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
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


app = FastAPI(
    title="Finance RBAC Backend",
    version="1.0.0",
    description="""
Backend system to manage financial records with **role-based access control** and simple analytics.

### Roles & Access
| Role | What they can do |
|------|-----------------|
| **Viewer** | Read their own financial records |
| **Analyst** | Read + create + update records, view dashboard |
| **Admin** | Everything — including managing users and viewing all data |

### Auth
All protected endpoints require a `Bearer` token from `/api/auth/login`.

### Errors
All errors follow the format: `{ "error": "...", "details": "..." }`
""",
    lifespan=lifespan,
)

register_exception_handlers(app)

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