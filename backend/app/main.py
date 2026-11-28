from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import connection, scan, findings


app = FastAPI(
    title="AWS IAM Misconfiguration Analyzer",
    description=(
        "A security analysis API for detecting AWS IAM "
        "misconfigurations and calculating risk."
    ),
    version="1.0.0",
)


# React frontend development origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


# Register API routes
app.include_router(connection.router)
app.include_router(scan.router)
app.include_router(findings.router)


@app.get("/")
def root():
    return {
        "message": "AWS IAM Misconfiguration Analyzer API",
        "status": "running",
        "documentation": "/docs",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "IAM Analyzer API",
    }