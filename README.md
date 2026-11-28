# AWS IAM Misconfiguration Analyzer

## 1. Introduction

The AWS IAM Misconfiguration Analyzer is a security assessment tool that helps security analysts identify potential misconfigurations in AWS Identity and Access Management (IAM).

Manually reviewing IAM users, roles, groups, policies, permissions, MFA configurations, and access keys can be time-consuming.

This application automates the collection and analysis of IAM configuration information and presents potential security findings through a web dashboard.

### Main Features

- AWS account connection using Boto3.
- IAM user collection.
- IAM role collection.
- IAM group collection.
- IAM policy analysis.
- Wildcard permission detection.
- Excessive permission checks.
- PassRole permission checks.
- IAM role trust policy checks.
- MFA configuration checks.
- Inactive IAM user checks.
- Old access-key checks.
- Finding severity classification.
- Risk scoring.
- Security recommendations.
- Scan history during the backend process lifetime.
- API-key authentication.

**Note:** The actual detection coverage depends on the security rules implemented in the analyzer. Review the source code and tests for the currently supported checks.

---

## 2. Technology Stack

| Technology       | Purpose                     |
| ---------------- | --------------------------- |
| Python           | Backend programming         |
| FastAPI          | Backend REST API            |
| Boto3            | AWS integration             |
| React            | Frontend                    |
| Vite             | Frontend development server |
| SQLite in-memory | Temporary scan storage      |
| SQLAlchemy       | Database operations         |
| Pydantic         | Request validation          |
| Pytest           | Backend testing             |

---

## 3. Prerequisites

Install the following software before starting.

1. Python 3.10 or later, compatible with the project dependencies.
2. Node.js and npm.
3. Git.
4. AWS CLI.
5. An AWS account with authorized IAM resources.
6. An IAM identity with the read-only permissions required by the collector.

Check your installations:

```powershell
python --version
node --version
npm --version
git --version
aws --version
```

---

## 4. Download the Project

Open PowerShell.

Clone the repository:

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the HTTPS or SSH URL shown on the GitHub repository page.

Enter the project folder:

```powershell
cd IAM-Misconfiguration-Analyzer
```

---

## 5. Configure AWS Credentials

The application uses an AWS CLI profile.

It does not require users to enter AWS secret keys into the React website.

### Step 1: Create an AWS IAM identity

Create or use a dedicated IAM identity authorized to read the IAM configuration required by the collector.

Attach an appropriately scoped read-only policy.

Do not use AWS root credentials.

### Step 2: Configure the AWS CLI

Run:

```powershell
aws configure --profile iam-analyzer
```

Enter the requested information:

```text
AWS Access Key ID: YOUR_ACCESS_KEY_ID
AWS Secret Access Key: YOUR_SECRET_ACCESS_KEY
Default region name: ap-south-1
Default output format: json
```

Use your own AWS region where appropriate.

### Step 3: Verify the AWS identity

Run:

```powershell
aws sts get-caller-identity --profile iam-analyzer
```

If successful, AWS returns the account and identity information.

The application uses this profile to connect to AWS.

Never upload AWS credentials to GitHub.

---

## 6. Backend Installation

Open PowerShell in the project directory.

Enter the backend folder:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

### Configure backend environment variables

Create a file named `.env` inside the backend folder.

Add:

```env
IAM_API_KEY=YOUR_GENERATED_API_KEY
```

Generate a strong API key using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the generated value into `backend/.env`.

Do not commit this file to GitHub.

---

## 7. Start the Backend

From the backend folder, run:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend should start at:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

Open the API documentation:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Check the health endpoint:

[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

Keep the backend terminal running.

---

## 8. Frontend Installation

Open another PowerShell terminal.

Go to the frontend directory:

```powershell
cd IAM-Misconfiguration-Analyzer/frontend
```

Install dependencies:

```powershell
npm install
```

Create or update the frontend `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Do not place your AWS credentials or backend API key in this file.

Start React:

```powershell
npm run dev
```

Open the application:

[http://localhost:5173](http://localhost:5173)

---

## 9. How to Use the Application

### Step 1: Open the Dashboard

Visit:

[http://localhost:5173](http://localhost:5173)

The IAM Analyzer dashboard should appear.

### Step 2: Enter the API Key

When the application asks for the backend API key, enter the value configured in `backend/.env`.

### Step 3: Test AWS Connection

Use the AWS profile:

```text
iam-analyzer
```

Run the connection test.

The application should verify that the backend can communicate with AWS using the configured profile.

### Step 4: Start an IAM Scan

Click the scan button on the dashboard.

The frontend sends a request to:

```text
POST /api/scan/start
```

The backend collects the permitted IAM configuration information and passes it to the analyzer.

### Step 5: Review Security Findings

After the scan completes, review the findings.

A finding may include:

- Finding title.
- Affected IAM resource.
- Severity.
- Description.
- Evidence.
- Risk points.
- Recommended remediation.

### Step 6: Review Risk Summary

Review the risk score, risk level, total findings, and severity distribution.

These values are calculated using the rules implemented in the project's risk engine.

### Step 7: Review Scan History

Open the scan history section to review scans saved during the current backend process.

### Step 8: Update Finding Status

Where supported, update a finding to one of the available statuses:

- Open.
- Acknowledged.
- Resolved.
- False Positive.

---

## 10. API Endpoints

The main backend endpoints are:

| Method | Endpoint                            | Purpose                    |
| ------ | ----------------------------------- | -------------------------- |
| GET    | `/health`                           | Check backend health       |
| POST   | `/api/connection/test`              | Test AWS connection        |
| POST   | `/api/scan/start`                   | Start IAM scan             |
| GET    | `/api/scan/latest`                  | Retrieve latest scan       |
| GET    | `/api/scan/history`                 | Retrieve scan history      |
| GET    | `/api/scan/{scan_id}`               | Retrieve a specific scan   |
| GET    | `/api/findings`                     | Retrieve security findings |
| PATCH  | `/api/findings/{finding_id}/status` | Update finding status      |

Protected API endpoints require the `X-API-Key` header.

API documentation is available at:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 11. Running Automated Tests

Enter the backend folder:

```powershell
cd backend
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run tests:

```powershell
pytest -v
```

Build the frontend:

```powershell
cd ../frontend
npm run build
```

Review the test results before using the application for a real security assessment.

---

## 12. Troubleshooting

### Problem 1: Unable to connect to the remote server

**Possible reason:** Backend is not running.

Solution:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Problem 2: 401 Unauthorized

**Possible reason:** Missing or incorrect API key.

Solution:

- Check `backend/.env`.
- Enter the correct API key in the frontend.
- Restart the backend after changing the key.

### Problem 3: AWS credentials not found

**Possible reason:** AWS CLI profile is not configured.

Solution:

```powershell
aws configure --profile iam-analyzer
```

Verify:

```powershell
aws sts get-caller-identity --profile iam-analyzer
```

### Problem 4: AccessDenied error

**Possible reason:** The AWS identity does not have the required read permissions.

Solution:

- Review the collector's required AWS IAM actions.
- Attach the appropriate read-only permissions.
- Retry the connection and scan.

### Problem 5: No scans found

**Possible reason:** No scan has been completed and saved.

Solution:

- Open the dashboard.
- Start a new IAM scan.
- Check scan history again.

### Problem 6: Frontend cannot communicate with backend

**Possible reason:** Incorrect backend URL.

Check `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Restart the Vite development server after changing the environment file.

---

## 13. Database Information

This project uses SQLite in-memory storage.

Scan information is held temporarily in memory while the backend process is running.

When the backend process stops, the scan history and findings stored in that in-memory database are lost.

Closing or refreshing the browser alone does not clear the database.

This implementation is intended for local development and demonstration, not permanent multi-user scan storage.

---

## 14. Security Considerations

- Only scan AWS accounts for which you have authorization.
- Use a dedicated AWS IAM identity with least-privilege read-only access.
- Never use AWS root credentials.
- Never upload AWS access keys or secret keys to GitHub.
- Keep the backend API key in the backend environment file.
- Do not expose the development backend publicly.
- Use HTTPS and proper individual user authentication before production deployment.
- Review findings before making any AWS permission changes.

---

## 15. Project Limitations

- Scan history is temporary.
- The current API-key approach is designed for development and demonstration.
- The scan process is synchronous.
- Detection coverage depends on implemented analysis rules.
- Results should be reviewed by an authorized security analyst.
- Production deployment requires additional authentication, authorization, monitoring, and operational controls.

---

## 16. Future Enhancements

- Individual user authentication.
- Multi-user AWS account integration.
- AWS cross-account role assumption.
- Persistent encrypted scan history.
- PDF and CSV security reports.
- Scheduled IAM scans.
- Advanced privilege-escalation analysis.
- Background scan processing.
- Audit logging.

---

## 17. Author and Disclaimer

**Project:** AWS IAM Misconfiguration Analyzer

**Purpose:** AWS IAM security assessment and educational project.

This project is intended for authorized security testing and assessment only. Always obtain permission before scanning an AWS environment.
