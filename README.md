
# AWS IAM Misconfiguration Analyzer

A local web application that collects AWS IAM configuration data, analyzes potential security misconfigurations, calculates risk scores, and generates security reports.

## Features

- AWS connection using credentials entered in the frontend.
- AWS IAM user, role, group, policy, and access-key collection.
- IAM security analysis and risk scoring.
- Security findings with severity and remediation recommendations.
- Scan history while the backend process is running.
- CSV, JSON, and HTML report downloads.
- React dashboard and FastAPI backend.
- In-memory SQLite storage.

Detection coverage depends on the rules implemented in the analyzer. Review the analyzer source code and tests to confirm which checks are supported.

## Technology

| Technology | Purpose |
|---|---|
| Python | Backend |
| FastAPI | REST API |
| Boto3 | AWS integration |
| React | Frontend |
| Vite | Frontend development |
| SQLite in-memory | Temporary scan storage |
| SQLAlchemy | Database operations |
| Pydantic | Input validation |
| Pytest | Backend tests |

## Prerequisites

Install:

- Python 3.10 or later
- Node.js and npm
- Git
- An AWS account
- An authorized AWS IAM identity

Check installations:

```powershell
python --version
node --version
npm --version
git --version
```

AWS CLI configuration is not required by this version.

## Project Setup

Clone the repository:

```powershell
git clone https://github.com/muhammedshafib/AWS-IAM-Misconfiguration-Analyzer.git
cd AWS-IAM-Misconfiguration-Analyzer
```

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### Frontend

Open another PowerShell terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env` if required:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Open:

http://localhost:5173

## Using the Application

1. Open the IAM Scanner page.
2. Enter the AWS Access Key ID.
3. Enter the AWS Secret Access Key.
4. Select the AWS Region.
5. Enter a Session Token only when using temporary AWS credentials.
6. Test the AWS connection.
7. Start the IAM scan.
8. Review findings and risk information.
9. Download the scan report in CSV, JSON, or HTML format.

Use a dedicated IAM identity with only the permissions required by the collector. Do not use AWS root credentials.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health |
| POST | `/api/connection/test` | Verify AWS credentials |
| POST | `/api/scan/start` | Start IAM scan |
| GET | `/api/scan/latest` | Latest scan |
| GET | `/api/scan/history` | Scan history |
| GET | `/api/scan/{scan_id}` | Specific scan |
| GET | `/api/findings` | Security findings |
| PATCH | `/api/findings/{finding_id}/status` | Update finding status |
| GET | `/api/reports/{scan_id}?format=csv` | CSV report |
| GET | `/api/reports/{scan_id}?format=json` | JSON report |
| GET | `/api/reports/{scan_id}?format=html` | HTML report |

## Report Downloads

Reports are generated from saved scan results.

Supported formats:

- CSV: spreadsheet-compatible finding data.
- JSON: structured scan and finding information.
- HTML: standalone browser-readable report.

Example:

```text
http://127.0.0.1:8000/api/reports/latest?format=json
```

## Database

The application uses SQLite in-memory storage.

Scan history and findings are available while the backend process is running. Stopping the backend clears the in-memory database.

Refreshing the browser does not by itself clear the database.

## Security

- Only scan AWS accounts for which you have authorization.
- Do not use AWS root credentials.
- Never commit AWS keys, secret keys, or session tokens to GitHub.
- The frontend holds credentials temporarily in React memory.
- The backend must run on `127.0.0.1` for this local-development version.
- Do not expose this version to the public internet.
- Local HTTP does not provide encryption against other local processes.
- Production deployment requires HTTPS, proper authentication and authorization, and a secure credential strategy.
- Review findings before changing AWS permissions.

## Testing

Backend:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest -v
```

Frontend:

```powershell
cd frontend
npm run build
```

## Limitations

- Scan history is temporary.
- Scans run synchronously.
- AWS access depends on the permissions of the supplied identity.
- Detection coverage depends on the implemented analyzer rules.
- The application is intended for local development and demonstration, not production multi-user use.

## Disclaimer

This project is intended for authorized AWS IAM security assessment and educational purposes only.
