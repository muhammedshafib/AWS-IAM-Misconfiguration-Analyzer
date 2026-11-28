from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from app.database.connection import engine, Base

# Import models so SQLAlchemy registers their tables
from app.models import Scan, Finding

# API routes
from app.api.routes.connection import router as connection_router

from app.api.routes.scan import router as scan_router

from app.api.routes.findings import router as findings_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create missing tables when application starts
    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(

    title="IAM Misconfiguration Analyzer",

    description="AWS IAM Security Assessment Platform",

    version="1.0.0",

    lifespan=lifespan,

)


# CORS configuration
app.add_middleware(

    CORSMiddleware,

    allow_origins=["http://localhost:5173"],

    allow_credentials=True,

    allow_methods=["GET", "POST", "PATCH"],

    allow_headers=["Content-Type", "Authorization"],

)


# Register API routers
app.include_router(connection_router)

app.include_router(scan_router)

app.include_router(findings_router)


@app.get("/")
def root():

    return {

        "message": "IAM Misconfiguration Analyzer API",

        "status": "running",

    }


@app.get("/health")
def health():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {

            "status": "healthy",

            "database": "connected",

        }

    except Exception:

        raise HTTPException(

            status_code=503,

            detail="Database connection failed.",

        )