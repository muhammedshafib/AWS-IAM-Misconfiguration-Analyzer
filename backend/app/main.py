from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.connection import router as connection_router


app = FastAPI(
    title="AWS IAM Misconfiguration Analyzer",
    description="AWS IAM Security Assessment Platform",
    version="1.0.0"
)


# Frontend communication configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


# Register API routes

app.include_router(connection_router)


@app.get("/")
def root():

    return {
        "message": "AWS IAM Misconfiguration Analyzer API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "IAM Analyzer"
    }