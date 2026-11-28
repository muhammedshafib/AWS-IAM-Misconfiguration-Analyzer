from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from sqlalchemy import text

from app.database.connection import Base, engine
from app.models import Scan, Finding

from app.core.security import require_api_key

from app.api.routes.connection import router as connection_router
from app.api.routes.scan import router as scan_router
from app.api.routes.findings import router as findings_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables when the application starts.
    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title="AWS IAM Misconfiguration Analyzer",
    description="Analyze AWS IAM security misconfigurations.",
    version="1.0.0",
    lifespan=lifespan
)


# Allow only the local React development frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "X-API-Key"]
)


# Add basic security response headers.
@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"

    return response


# Require API-key authentication for these routers.
app.include_router(
    connection_router,
    dependencies=[Depends(require_api_key)]
)

app.include_router(
    scan_router,
    dependencies=[Depends(require_api_key)]
)

app.include_router(
    findings_router,
    dependencies=[Depends(require_api_key)]
)


@app.get("/")
def root():
    return {
        "message": "AWS IAM Misconfiguration Analyzer API is running"
    }


@app.get("/health")
def health():
    # This endpoint checks whether the backend and database respond.
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected"
    }