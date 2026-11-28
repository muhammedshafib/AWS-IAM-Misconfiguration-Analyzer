
# AWS IAM Misconfiguration Analyzer

## Project Overview

The AWS IAM Misconfiguration Analyzer is a security assessment tool designed to identify potential Identity and Access Management (IAM) security weaknesses in AWS environments.

It collects IAM configuration information using AWS Boto3, analyzes the collected data using predefined security checks, calculates risk levels, and displays findings through a React dashboard.

## Objectives

- Identify potentially excessive IAM permissions.
- Detect wildcard permissions.
- Review potentially dangerous PassRole permissions.
- Analyze IAM role trust policies.
- Identify users without MFA.
- Review inactive IAM users.
- Identify old or potentially unused access keys.
- Review inline and directly attached policies.
- Present findings with severity and remediation guidance.

Note: Each check must be implemented and tested before it is advertised as fully supported.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Frontend tooling | Vite |
| Backend | Python |
| API framework | FastAPI |
| AWS integration | Boto3 |
| Database | SQLite in-memory |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Testing | Pytest |
| Version control | Git and GitHub |

## Architecture

React Frontend
       |
       | HTTP API requests
       v
FastAPI Backend
       |
       +---- API Authentication
       |
       +---- AWS IAM Collector
       |          |
       |          v
       |       AWS IAM APIs
       |
       +---- IAM Analyzer
       |
       +---- Risk Engine
       |
       +---- SQLite in-memory Database
                  |
                  v
             Scan Results

## Project Features

1. AWS profile connection testing.
2. IAM resource collection.
3. IAM misconfiguration analysis.
4. Finding severity classification.
5. Risk scoring.
6. Scan history during the backend process lifetime.
7. Finding status management.
8. API-key authentication.
9. React security dashboard.

## Project Structure

- backend/app/collector: AWS IAM collection modules.
- backend/app/analyzer: Misconfiguration checks and risk analysis.
- backend/app/api/routes: FastAPI endpoints.
- backend/app/database: Database connection and configuration.
- backend/app/models: SQLAlchemy database models.
- backend/app/repositories: Database operations.
- backend/app/schemas: Request and response validation.
- frontend/src: React dashboard and components.

## Requirements

- Python 3.10 or later, compatible with the selected dependencies.
- Node.js and npm.
- AWS account with IAM resources.
- AWS CLI configured with a suitable profile.
- Read-only IAM permissions for the analyzer.
- Git.

## AWS Configuration

Configure the AWS CLI profile:

```powershell
aws configure --profile iam-analyzer
```

Verify the identity:

```powershell
aws sts get-caller-identity --profile iam-analyzer
```

Use a dedicated least-privilege identity. Do not use AWS root credentials.

## Backend Setup

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create backend/.env using backend/.env.example as a template.

Start the backend:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

## Frontend Setup

Open another terminal:

```powershell
cd frontend

npm install

npm run dev
```

Open:

http://localhost:5173

Configure frontend/.env with the local backend URL.

Enter the backend API key when the frontend requests it.

## Testing

Run backend tests:

```powershell
cd backend

pytest -v
```

Build the frontend:

```powershell
cd frontend

npm run build
```

## Database Information

The project uses SQLite in-memory storage.

Scan information is held in memory while the backend process is running. It is not intended for permanent scan-history storage.

Restarting or stopping the backend process destroys the in-memory scan data.

## Security Considerations

- Use a dedicated read-only AWS identity.
- Never store AWS credentials in the frontend.
- Keep API keys in backend environment variables.
- Do not commit .env files.
- Run the development server on 127.0.0.1.
- Use HTTPS, individual authentication, and production-grade secret management before any public deployment.
- Review findings before making changes to AWS IAM resources.

## Limitations

- In-memory scan history is temporary.
- The development API-key approach is not a complete multi-user authentication system.
- Scan performance depends on the number of AWS IAM resources and API responses.
- Detection accuracy depends on the implemented analysis rules and available IAM information.
- Findings should be reviewed by a security professional before remediation.

## Future Improvements

- Individual user authentication and authorization.
- Persistent encrypted scan history.
- Scheduled IAM scans.
- PDF and CSV report generation.
- More advanced IAM privilege-escalation analysis.
- Multi-account AWS scanning.
- Background scan jobs.
- Audit logging and monitoring.

## Author

Add your name and professional contact information here.

## Disclaimer

This project is intended for authorized AWS security assessment and educational purposes. Only scan AWS accounts for which you have explicit permission.
