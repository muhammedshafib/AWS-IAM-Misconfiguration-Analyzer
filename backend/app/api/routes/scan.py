from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.scan import ScanRequest

from app.collector.iam_collector import IAMCollector

from app.collector.aws_connection import AWSConnectionError

from app.analyzer.risk_engine import evaluate_scan

from app.repositories.scan_repository import (
    save_scan,
    get_scan_by_id,
    get_latest_scan,
    get_scan_history,
)


router = APIRouter(
    prefix="/api/scan",
    tags=["Scan"],
)


def format_scan(scan):

    if not scan:

        return None

    return {

        "scan_id": scan.scan_id,

        "status": scan.status,

        "timestamp": (
            scan.completed_at or scan.started_at
        ),

        "profile_name": scan.profile_name,

        "result": scan.result_data or {},
    }


@router.post("/start")
def start_scan(
    request: ScanRequest,
    db: Session = Depends(get_db),
):

    try:

        # Collect AWS IAM information
        collector = IAMCollector(
            profile_name=request.profile_name
        )

        collected_data = collector.collect_all()

        # Analyze collected data
        analysis_result = evaluate_scan(
            collected_data
        )

        # Save result in SQLite memory
        saved_scan = save_scan(
            db=db,
            profile_name=request.profile_name,
            result=analysis_result,
        )

        return format_scan(saved_scan)

    except AWSConnectionError as error:

        raise HTTPException(
            status_code=400,
            detail=f"AWS connection failed: {str(error)}",
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Scan failed. Check backend logs.",
        )


@router.get("/latest")
def latest_scan(
    db: Session = Depends(get_db),
):

    scan = get_latest_scan(db)

    if not scan:

        raise HTTPException(
            status_code=404,
            detail="No scans found.",
        )

    return format_scan(scan)


@router.get("/history")
def scan_history(
    limit: int = 50,
    db: Session = Depends(get_db),
):

    if limit < 1 or limit > 100:

        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100.",
        )

    scans = get_scan_history(
        db,
        limit=limit,
    )

    return [

        {
            "scan_id": scan.scan_id,

            "profile_name": scan.profile_name,

            "status": scan.status,

            "started_at": scan.started_at,

            "completed_at": scan.completed_at,

            "total_findings": scan.total_findings,

            "risk_score": scan.risk_score,

            "risk_level": scan.risk_level,
        }

        for scan in scans

    ]


@router.get("/{scan_id}")
def scan_by_id(
    scan_id: str,
    db: Session = Depends(get_db),
):

    scan = get_scan_by_id(
        db,
        scan_id,
    )

    if not scan:

        raise HTTPException(
            status_code=404,
            detail="Scan not found.",
        )

    return format_scan(scan)