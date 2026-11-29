# AWS IAM Misconfiguration Analyzer

A local web application for collecting selected AWS IAM configuration data, identifying supported IAM security risks, reviewing findings, and exporting scan reports.

> **Implementation status:** This README describes the code currently present in the repository. This is not a complete AWS security audit tool. See [Current checks and limitations](#10-current-checks-and-limitations) before relying on scan results.

## Contents

1. [What the application does](#1-what-the-application-does)
2. [Architecture and folder structure](#2-architecture-and-folder-structure)
3. [Requirements](#3-requirements)
4. [Download the project](#4-download-the-project)
5. [Install and start the backend](#5-install-and-start-the-backend)
6. [Install and start the frontend](#6-install-and-start-the-frontend)
7. [Start backend and frontend with one command](#7-start-backend-and-frontend-with-one-command-windows)
8. [Connect an AWS account](#8-connect-an-aws-account)
9. [Run a scan and use the dashboard](#9-run-a-scan-and-use-the-dashboard)
10. [API endpoints and reports](#10-api-endpoints-and-reports)
11. [Current checks and limitations](#11-current-checks-and-limitations)
12. [AWS permissions required](#12-aws-permissions-required)
13. [Run tests and build the frontend](#13-run-tests-and-build-the-frontend)
14. [Troubleshooting](#14-troubleshooting)
15. [Data storage and security](#15-data-storage-and-security)
16. [Update the project](#16-update-the-project)

## 1. What the application does

The application has two parts:

- **Frontend:** React and Vite. Provides the AWS credential form, dashboard, findings table, finding details, and report downloads.
- **Backend:** Python and FastAPI. Uses Boto3 to connect to AWS, collects selected IAM data, runs the analyzers, stores scan results, and serves API responses and reports.

The scan flow is:

1. The user enters AWS credentials in the Scan page.
2. The frontend sends the credentials to the local FastAPI backend.
3. The backend creates a Boto3 session and verifies it using AWS STS.
4. The IAM collector retrieves supported users, roles, groups, policies, and access-key metadata.
5. The analysis engine evaluates the collected data.
6. The risk engine assigns severity points and calculates an account risk score.
7. The scan and findings are saved to the configured database.
8. The frontend displays findings and allows report downloads.

## 2. Architecture and folder structure

```text
AWS-IAM-Misconfiguration-Analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app, middleware, routers
│   │   ├── api/routes/              # Connection, scan, findings, reports APIs
│   │   ├── analyzer/                # IAM checks and risk calculations
│   │   ├── collector/               # AWS connection and IAM collection
│   │   ├── core/                    # Shared security helpers
│   │   ├── database/                # SQLAlchemy engine and sessions
│   │   ├── models/                  # Scan and Finding database models
│   │   ├── repositories/             # Database read/write operations
│   │   ├── schemas/                 # Request and response schemas
│   │   ├── services/                # Report generation and scan storage
│   │   └── utils/                   # AWS pagination and severity helpers
│   ├── tests/                       # Pytest tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/              # Forms, tables, detail drawer, reports
│   │   ├── pages/Dashboard.jsx
│   │   ├── services/api.js          # Frontend-to-backend API calls
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── package-lock.json
├── start-frontend.ps1               # Windows frontend startup helper
├── requirements.txt                 # Root-level dependency file; not used by the steps below
├── .gitignore
└── README.md
```

Important backend modules:

| File | Purpose |
|---|---|
| `collector/aws_connection.py` | Creates the supplied-credential Boto3 session and verifies identity with STS |
| `collector/iam_collector.py` | Coordinates IAM collection |
| `collector/iam_users.py` | Collects users, MFA devices, user policies and group membership |
| `collector/iam_roles.py` | Collects roles, trust policies, role policies and role details |
| `collector/iam_groups.py` | Collects groups, group members and group policies |
| `collector/iam_policies.py` | Retrieves managed policy metadata and default policy documents |
| `collector/iam_access_keys.py` | Collects user access-key metadata and last-used details |
| `analyzer/analyzer_engine.py` | Calls the analyzers and builds the finding list |
| `analyzer/risk_engine.py` | Calculates risk points and the account risk summary |
| `repositories/scan_repository.py` | Saves scans/findings and updates finding status |
| `services/report_service.py` | Generates CSV, JSON and HTML reports |

## 3. Requirements

Install:

- Git
- Python 3.10 or newer
- Node.js version supported by the Vite version in `frontend/package.json` (use a current Node.js LTS release)
- npm (included with Node.js)
- An AWS account and authorized read-only scanning credentials to perform a real scan

Check the installations:

```powershell
git --version
python --version
node --version
npm --version
```

The commands below are written for **Windows PowerShell**. Linux/macOS alternatives are included where useful.

## 4. Download the project

### Option A — Git clone (recommended)

Open PowerShell in the folder where you want the project:

```powershell
git clone https://github.com/muhammedshafib/AWS-IAM-Misconfiguration-Analyzer.git
cd AWS-IAM-Misconfiguration-Analyzer
```

Open it in VS Code if installed:

```powershell
code .
```

### Option B — Download ZIP

1. Open the [GitHub repository](https://github.com/muhammedshafib/AWS-IAM-Misconfiguration-Analyzer).
2. Select **Code → Download ZIP**.
3. Extract the ZIP file.
4. Open the extracted `AWS-IAM-Misconfiguration-Analyzer` folder in VS Code.

## 5. Install and start the backend

Open the first VS Code terminal. From the project root:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, run this in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Start FastAPI:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Keep this terminal open. The backend should be available at:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

The health check should return a healthy status and database connection information.

### Linux/macOS backend commands

From the project root:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 6. Install and start the frontend

Open a **second** terminal. Do not stop the backend terminal.

From the project root, run the included Windows helper:

```powershell
.\start-frontend.ps1
```

The script changes into the frontend folder, runs `npm install` if `node_modules` does not exist, and starts Vite.

Alternatively, run the commands manually:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally:

http://localhost:5173

Keep this terminal open too.

For later starts, dependencies normally do not need reinstalling. Start the backend in one terminal and run `npm run dev` in the frontend folder in another. Run `npm install` again only when dependencies or the lockfile have changed, or when installing for the first time.

## 7. Start backend and frontend with one command (Windows)

The repository includes a root-level `start.ps1` launcher. It starts the FastAPI backend and React/Vite frontend in separate PowerShell windows and opens the frontend in your default browser.

After cloning the project and completing the one-time prerequisites below, open PowerShell in the project root (the folder containing `start.ps1`) and run:

```powershell
.\\start.ps1
```

The launcher:

1. Checks that the backend and frontend startup files exist.
2. Creates the backend Python virtual environment if it does not exist.
3. Installs backend requirements only when the requirements file has changed since the last successful install.
4. Starts the backend in a separate PowerShell window on `127.0.0.1:8000`.
5. Starts the frontend in another PowerShell window on Vite's default port `5173`.
6. Waits for the frontend port and opens `http://localhost:5173` in your browser.

On the first run, make sure Python and Node.js/npm are installed and that the computer has internet access so dependencies can be installed. The frontend helper installs npm packages if `frontend/node_modules` does not exist.

**Daily use:** open the project folder in PowerShell and run only `.\\start.ps1`. Keep the two server windows open while using the app. To stop the servers, press Ctrl+C in each server window or close those windows.

If PowerShell blocks the launcher, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\\start.ps1
```

If port 8000 or 5173 is already in use, the launcher skips starting another server on that port. Close the old server window and run the command again. The launcher is for Windows PowerShell; the manual backend and frontend instructions remain available below for other operating systems.

## 8. Connect an AWS account

### 7.1 Prepare AWS credentials

Use an authorized IAM user or assumed role intended for security assessment. Prefer short-lived credentials where possible.

The form accepts:

- **AWS Access Key ID**
- **AWS Secret Access Key**
- **AWS Region** (the form defaults to `ap-south-1`)
- **AWS Session Token** (optional; required when using temporary credentials)

Do not use root account access keys. Never paste AWS credentials into GitHub, README files, source code, screenshots, or chat messages.

### 7.2 Connect in the application

1. Open http://localhost:5173.
2. Select **Scan** / **IAM Scanner** in the sidebar.
3. Enter the Access Key ID and Secret Access Key.
4. Select the region.
5. Enter the Session Token if the credentials are temporary.
6. Select **Test AWS Connection**.
7. Confirm the displayed AWS account ID and identity ARN.
8. Select **Start IAM Scan**.

The connection test calls the backend endpoint `POST /api/connection/test`. The backend calls AWS STS `GetCallerIdentity` to verify the supplied credentials.

The scan endpoint is `POST /api/scan/start`. It creates a new AWS session from the credentials in that request and then starts collection. A successful connection test does not guarantee that the identity has permission to perform every IAM collection call.

## 9. Run a scan and use the dashboard

After starting a scan, wait for the backend request to finish.

### Dashboard

The dashboard shows the latest scan's risk summary, severity counts, analyzed resource counts, and recent findings.

### Findings

1. Open **Findings**.
2. Search by finding title, resource name, resource type, or check ID.
3. Filter by severity, status, and resource type.
4. Select a finding to open its details.
5. Review the resource, description, evidence, and remediation recommendation.
6. Change the finding status when appropriate:
   - `open`
   - `acknowledged`
   - `resolved`
   - `false_positive`
7. Save the status change.

Changing a finding status updates the finding record and the saved scan result in the database. It does not change the AWS resource or automatically remediate the misconfiguration.

### Settings

The Settings page explains that AWS credentials are entered through the Scan page. The credential form is held in frontend component state; credentials are sent to the backend when connection or scan requests are made.

## 10. API endpoints and reports

The backend exposes these main endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome response |
| GET | `/health` | Backend/database health check |
| POST | `/api/connection/test` | Verify supplied AWS credentials |
| POST | `/api/scan/start` | Collect IAM data, analyze it and save a scan |
| GET | `/api/scan/latest` | Retrieve the latest scan |
| GET | `/api/scan/history?limit=50` | Retrieve scan history |
| GET | `/api/scan/{scan_id}` | Retrieve a scan by ID |
| GET | `/api/findings` | Retrieve findings |
| PATCH | `/api/findings/{finding_id}/status` | Update finding status |
| GET | `/api/reports/{scan_id}?format=csv` | Download CSV report |
| GET | `/api/reports/{scan_id}?format=json` | Download JSON report |
| GET | `/api/reports/{scan_id}?format=html` | Download HTML report |

You can inspect request schemas and try API calls in http://127.0.0.1:8000/docs while the backend is running.

### Download reports from the UI

After a scan has completed:

1. Open the Dashboard.
2. Find the **Download Security Report** section.
3. Choose CSV, JSON, or HTML.
4. The browser downloads the report for the selected scan.

Reports are generated from the saved scan result. Review the report before sharing it because it may contain account identifiers, resource names, ARNs, policy details, and security evidence.

## 11. Current checks and limitations

The current analyzer code includes the following checks or review indicators:

| Check | What the current code does |
|---|---|
| Wildcard actions | Flags Allow statements containing `Action: "*"` or service wildcards such as `iam:*` |
| Administrator access | Flags an unrestricted Allow with `Action: "*"` and `Resource: "*"` and no condition |
| PassRole | Flags statements whose actions match `iam:PassRole`; severity considers broad resource scope |
| IAM privilege escalation | Looks for a configured set of IAM policy/version/attachment/credential-management actions |
| NotAction / NotResource | Creates a review finding when an Allow statement uses either element |
| Broad role trust | Flags wildcard principals in Allow trust statements |
| Cross-account trust | Flags external AWS account principals for review |
| Possible confused deputy | Flags service principals only when neither `aws:SourceArn` nor `aws:SourceAccount` is found |
| Missing user MFA | Flags collected IAM users with no MFA device |
| Old access keys | Flags active user access keys older than the configured 90-day threshold |
| Unused access keys | Flags active keys with no last-used timestamp or last use older than 90 days |
| Old console password use | Flags a user when the recorded console password use is older than 90 days |
| Inline policies | Reviews inline policy documents and emits informational review findings |
| Role permissions boundary | Emits an informational finding for roles without a permissions boundary |
| Role session duration | Emits a low-severity finding for role maximum session duration greater than 3,600 seconds |

### Important checks that are not currently implemented

Do not assume the current version detects all of the following:

- Root account MFA and root access keys.
- IAM credential report analysis.
- Dormant roles based on complete activity history.
- All forms of effective permissions, including every interaction among identity policies, resource policies, boundaries, session policies, and SCPs.
- Context-aware validation of every service's confused-deputy requirements.
- Delegated-administrator-specific permissions-boundary enforcement.
- AWS Organizations SCP guardrails.
- S3 bucket resource policies or public bucket access.
- KMS key policies.
- Source-code and environment-file secret scanning.
- All possible IAM privilege-escalation paths.
- CI/CD role and service-linked role risk analysis.

The current trust-policy check is a basic heuristic: it checks whether both source condition keys are absent for a service principal. AWS service requirements differ, so this is not a definitive confused-deputy test. Cross-account access is a review signal; an ExternalId is required for some third-party access patterns, not every cross-account role.

The current inactive-user check is based on console password last-use data. It does not establish that the user has had no API activity. The current role-boundary check applies to all roles as an informational review item, not only delegated administrators.

The analyzer's privilege-escalation action list currently contains `iam:UpdateRole`, which is not the correct IAM trust-policy update action; `iam:UpdateAssumeRolePolicy` is also included. Treat the result as a heuristic and review the action list before relying on it.

The risk score is a simple sum of configured severity points, capped at 100. It is a prioritization indicator, not an AWS-native risk score or a guarantee that the account is secure.

## 12. AWS permissions required

The scanning identity needs permission to call the read operations used by the current collectors. The main operations include:

- STS: `sts:GetCallerIdentity`
- IAM users: `iam:ListUsers`, `iam:ListMFADevices`, `iam:ListAttachedUserPolicies`, `iam:ListUserPolicies`, `iam:GetUserPolicy`, `iam:ListGroupsForUser`
- IAM roles: `iam:ListRoles`, `iam:GetRole`, `iam:ListAttachedRolePolicies`, `iam:ListRolePolicies`, `iam:GetRolePolicy`
- IAM groups: `iam:ListGroups`, `iam:GetGroup`, `iam:ListAttachedGroupPolicies`, `iam:ListGroupPolicies`, `iam:GetGroupPolicy`
- IAM managed policies: `iam:ListPolicies`, `iam:GetPolicy`, `iam:GetPolicyVersion`
- IAM access keys: `iam:ListAccessKeys`, `iam:GetAccessKeyLastUsed`

These are the API operations visible in the current collection flow. Confirm the exact permissions and resource constraints in your AWS environment before attaching a policy. Start with read-only permissions and do not grant administrative access just to make a scan pass.

IAM is an account-level service. The region field is used when creating the AWS session and clients; it does not mean the tool scans every regional AWS service.

## 13. Run tests and build the frontend

### Backend tests

Open a terminal:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest -v
```

If the virtual environment has not been created, follow [Install and start the backend](#5-install-and-start-the-backend) first.

### Run the complete-analysis sample

From the backend folder, with the virtual environment active:

```powershell
python test_complete_analysis.py
```

This runs the analyzer against the sample data in that file. It does not connect to AWS.

### Frontend production build

Open another terminal:

```powershell
cd frontend
npm install
npm run build
```

A successful Vite build creates the production files in `frontend/dist`.

## 14. Troubleshooting

### Python is not recognized

Install Python 3.10 or newer, reopen PowerShell, and run `python --version`. On some systems use `py --version`.

### PowerShell blocks virtual environment activation

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### Backend says a module is missing

Confirm that the terminal is in `backend`, the virtual environment is active, and run:

```powershell
pip install -r requirements.txt
```

### Frontend says dependencies are missing

From `frontend`, run:

```powershell
npm install
npm run dev
```

### Port 8000 or 5173 is already in use

Stop the older server using Ctrl+C in its terminal. If the port is still occupied, identify and stop the process using it, or configure a different port and update the frontend API URL and backend allowed-origin settings consistently.

### Frontend cannot reach the backend

Check that the backend is running at `http://127.0.0.1:8000`, the frontend is at `http://localhost:5173`, and the backend terminal has no startup errors. Check the browser developer console and backend terminal for the actual error.

### Backend returns 403

The backend middleware permits local host names `localhost` and `127.0.0.1`, and allows the configured local frontend origins. Do not access it through a LAN IP or a different hostname without deliberately changing the local-only protections.

### AWS authentication fails

Check the Access Key ID, Secret Access Key, region, and Session Token. Temporary credentials expire. Do not send credentials to anyone for debugging.

### AWS scan fails after connection succeeds

A successful STS identity check only verifies the credentials. The scanning identity may still be missing one or more IAM read permissions required by the collector. Read the backend terminal traceback and grant only the missing read permission after verifying it is needed.

### No findings are returned

A clean result means no findings were generated by the checks that ran on the collected data. It does not prove the AWS account has no security issues. Check scan completion, collection permissions, and the limitations above.

### Scan history disappears after restarting the backend

This version uses an in-memory SQLite database. Data is lost when the backend process stops. See the next section.

## 15. Data storage and security

### Database behavior

The current database engine is configured with `sqlite://` and `StaticPool`, which is an in-memory SQLite database shared by the backend process.

- Tables are created when FastAPI starts.
- Scan and finding records exist only while that backend process is running.
- Stopping or restarting the backend loses scan history and findings.
- The root-level `requirements.txt` includes PostgreSQL-related packages, but the current backend database configuration does not use PostgreSQL. Follow the backend-specific installation instructions in this README.

### AWS credentials

- The frontend holds entered credentials in component state and sends them to the backend for connection and scan requests.
- The backend creates a Boto3 session from the supplied credentials.
- The scan repository saves scan results and findings, not the AWS credential fields.
- Do not expose the backend to the public internet.
- Do not commit real AWS credentials or API secrets.

The file `backend/.env.example` is not required for the current normal local startup flow. The API-key helper in `backend/app/core/security.py` is not currently wired as a dependency on the routes described above. Do not treat it as active API authentication. Replace any example secret with a non-secret placeholder before distributing a sample environment file.

The backend middleware is intended for local development: it checks the Host header and browser Origin and the documented startup command binds to `127.0.0.1`. This is not a substitute for production authentication, authorization, TLS, secure secret storage, audit logging, or deployment hardening.

Only scan AWS accounts for which you have explicit authorization. Review findings and recommendations before changing IAM permissions or disabling credentials.

## 16. Update the project

If the project was cloned with Git, open PowerShell in the repository folder:

```powershell
git pull origin main
```

If backend dependencies changed:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If frontend dependencies changed:

```powershell
cd frontend
npm install
```

## GitHub repository

[https://github.com/muhammedshafib/AWS-IAM-Misconfiguration-Analyzer](https://github.com/muhammedshafib/AWS-IAM-Misconfiguration-Analyzer)

## Project objective

The project aims to help security analysts collect selected AWS IAM configuration, identify supported identity and policy risks, review evidence and remediation guidance, and export a security assessment report.
