from fastapi import APIRouter, HTTPException, Query

from app.services.scan_store import get_latest_scan
from app.analyzer.finding_manager import filter_findings


router = APIRouter(
    prefix="/api/findings",
    tags=["Findings"],
)


@router.get("")
def get_findings(
    severity: str | None = Query(
        default=None,
        description="critical, high, medium, low, informational",
    ),
    status: str | None = Query(
        default=None,
        description="open, in_progress, resolved, accepted_risk",
    ),
    resource_type: str | None = Query(
        default=None,
        description="user, role, group, access_key",
    ),
):
    """
    Get findings from the latest scan.
    """

    latest = get_latest_scan()

    if latest is None:
        raise HTTPException(
            status_code=404,
            detail="No scan is available. Start a scan first.",
        )

    findings = latest["result"].get("findings", [])

    filtered = filter_findings(
        findings=findings,
        severity=severity,
        status=status,
        resource_type=resource_type,
    )

    return {
        "scan_id": latest["scan_id"],
        "total_findings": len(filtered),
        "filters": {
            "severity": severity,
            "status": status,
            "resource_type": resource_type,
        },
        "findings": filtered,
    }