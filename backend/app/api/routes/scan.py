from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.schemas.scan import ScanRequest
from app.collector.iam_collector import IAMCollector
from app.collector.aws_connection import AWSConnectionError
from app.analyzer.risk_engine import evaluate_scan
from app.services.scan_store import (
    save_scan,
    get_scan,
    get_latest_scan,
)


router = APIRouter(
    prefix="/api/scan",
    tags=["Scan"],
)


@router.post("/start")
def start_scan(request: ScanRequest):
    """
    Start a complete AWS IAM scan.

    1. Verify AWS connection.
    2. Collect IAM resources.
    3. Analyse collected resources.
    4. Calculate risk.
    5. Store the result temporarily.
    """

    scan_id = str(uuid4())

    try:
        # Step 1 and 2: Connect to AWS and collect IAM resources
        collector = IAMCollector(
            profile_name=request.profile_name
        )

        collected_data = collector.collect_all()

        # Step 3 and 4: Analyse and calculate risk
        evaluated_result = evaluate_scan(collected_data)

        # Step 5: Create final scan response
        scan_result = {
            "scan_id": scan_id,
            "scan_status": "completed",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "profile_name": request.profile_name,
            "result": evaluated_result,
        }

        save_scan(scan_id, scan_result)

        return scan_result

    except AWSConnectionError:
        raise HTTPException(
            status_code=401,
            detail={
                "error": "AWS_CONNECTION_FAILED",
                "message": (
                    "Unable to authenticate with AWS. "
                    "Check your AWS CLI profile and credentials."
                ),
            },
        )

    except Exception:
        # Avoid exposing credentials, internal paths, or raw
        # AWS error details to the API client.
        raise HTTPException(
            status_code=500,
            detail={
                "error": "SCAN_FAILED",
                "message": (
                    "The IAM scan could not be completed. "
                    "Check the backend logs for details."
                ),
            },
        )


@router.get("/latest")
def latest_scan():
    """
    Retrieve the latest completed scan.
    """

    result = get_latest_scan()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No scan has been completed yet.",
        )

    return result


@router.get("/{scan_id}")
def get_scan_by_id(scan_id: str):
    """
    Retrieve a scan using its ID.
    """

    result = get_scan(scan_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Scan not found.",
        )

    return result