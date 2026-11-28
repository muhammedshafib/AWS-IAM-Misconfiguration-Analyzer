# AWS IAM Misconfiguration Analyzer

## Project Overview

AWS IAM Misconfiguration Analyzer is a security
assessment application designed to identify IAM
security weaknesses in AWS environments.

## Main Objectives

- Connect securely to AWS.
- Collect IAM configuration information.
- Identify excessive permissions.
- Detect wildcard permissions.
- Identify privilege escalation risks.
- Detect missing MFA.
- Identify unrestricted PassRole permissions.
- Analyze IAM trust policies.
- Calculate security severity.
- Generate security reports.

## Technology Stack

- Python
- FastAPI
- Boto3
- React.js
- PostgreSQL
- SQLAlchemy
- AWS IAM
- AWS STS

## Architecture

React Frontend
      |
      v
FastAPI Backend
      |
      v
Boto3 AWS SDK
      |
      v
AWS IAM Services
      |
      v
IAM Analysis Engine
      |
      v
Severity Engine
      |
      v
Security Findings

## Project Status

Part 1 - Project Initialization
Completed.