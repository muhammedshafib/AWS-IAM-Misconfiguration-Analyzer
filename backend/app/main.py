
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from app.database.connection import Base, engine
from app.models import Scan, Finding

from app.api.routes.connection import router as connection_router
from app.api.routes.scan import router as scan_router
from app.api.routes.findings import router as findings_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create the in-memory SQLite tables when the backend starts.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AWS IAM Misconfiguration Analyzer",
    description="Analyze AWS IAM security misconfigurations.",
    version="2.0.0",
    lifespan=lifespan,
)


# Allow requests from the local React development frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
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


# Register API routes.
app.include_router(connection_router)
app.include_router(scan_router)
app.include_router(findings_router)


@app.get("/")
def root():
    return {
        "message": "AWS IAM Misconfiguration Analyzer API is running"
    }


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }
