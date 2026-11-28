
import csv
import html
import io
import json


def get_report_data(scan):
    """Build a report from a saved scan."""

    result = scan.result_data or {}

    return {
        "scan_id": scan.scan_id,
        "account": scan.profile_name,
        "status": scan.status,
        "started_at": (
            scan.started_at.isoformat()
            if scan.started_at else None
        ),
        "completed_at": (
            scan.completed_at.isoformat()
            if scan.completed_at else None
        ),
        "risk_summary": result.get(
            "risk_summary",
            scan.risk_summary or {},
        ),
        "summary": result.get(
            "summary",
            scan.summary or {},
        ),
        "findings": result.get("findings", []),
    }


def generate_json_report(scan):
    """Generate a JSON security report."""

    report = get_report_data(scan)

    return json.dumps(
        report,
        indent=4,
        default=str,
    )


def safe_csv_value(value):
    """Reduce spreadsheet formula injection risk."""

    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        value = json.dumps(value, default=str)

    value = str(value)

    # Spreadsheet applications may interpret these
    # leading characters as formulas.
    if value.lstrip().startswith(
        ("=", "+", "-", "@", "\t", "\r")
    ):
        value = "'" + value

    return value


def generate_csv_report(scan):
    """Generate a CSV report containing all findings."""

    report = get_report_data(scan)

    output = io.StringIO(newline="")

    writer = csv.writer(output)

    writer.writerow([
        "Scan ID",
        "AWS Account",
        "Risk Level",
        "Risk Score",
        "Finding ID",
        "Check ID",
        "Finding Title",
        "Resource Name",
        "Resource Type",
        "Resource ARN",
        "Severity",
        "Status",
        "Risk Points",
        "Description",
        "Evidence",
        "Recommendation",
    ])

    risk = report["risk_summary"]

    findings = report["findings"]

    if not findings:
        writer.writerow([
            report["scan_id"],
            report["account"],
            risk.get("risk_level", ""),
            risk.get("risk_score", 0),
            "",
            "",
            "No findings detected",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
        ])

    for finding in findings:
        writer.writerow([
            safe_csv_value(report["scan_id"]),
            safe_csv_value(report["account"]),
            safe_csv_value(risk.get("risk_level")),
            safe_csv_value(risk.get("risk_score")),
            safe_csv_value(finding.get("finding_id")),
            safe_csv_value(finding.get("check_id")),
            safe_csv_value(finding.get("title")),
            safe_csv_value(finding.get("resource_name")),
            safe_csv_value(finding.get("resource_type")),
            safe_csv_value(finding.get("resource_arn")),
            safe_csv_value(finding.get("severity")),
            safe_csv_value(finding.get("status")),
            safe_csv_value(finding.get("risk_points")),
            safe_csv_value(finding.get("description")),
            safe_csv_value(finding.get("evidence")),
            safe_csv_value(finding.get("recommendation")),
        ])

    return output.getvalue()


def generate_html_report(scan):
    """Generate a standalone HTML security report."""

    report = get_report_data(scan)

    risk = report["risk_summary"]
    findings = report["findings"]

    rows = []

    for finding in findings:
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(finding.get('title') or ''))}</td>"
            f"<td>{html.escape(str(finding.get('resource_name') or ''))}</td>"
            f"<td>{html.escape(str(finding.get('severity') or ''))}</td>"
            f"<td>{html.escape(str(finding.get('status') or ''))}</td>"
            f"<td>{html.escape(str(finding.get('risk_points') or 0))}</td>"
            f"<td>{html.escape(str(finding.get('recommendation') or ''))}</td>"
            "</tr>"
        )

    if not rows:
        rows.append(
            '<tr><td colspan="6">No findings detected</td></tr>'
        )

    account = html.escape(str(report["account"]))
    scan_id = html.escape(str(report["scan_id"]))
    risk_level = html.escape(str(risk.get("risk_level", "unknown")))
    risk_score = html.escape(str(risk.get("risk_score", 0)))
    total_findings = html.escape(
        str(risk.get("total_findings", len(findings)))
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AWS IAM Security Report</title>
<style>
body {{
    font-family: Arial, sans-serif;
    margin: 35px;
    color: #202b3c;
    background: #f5f7fb;
}}
header, .summary, .report-table {{
    background: white;
    padding: 22px;
    border-radius: 10px;
    margin-bottom: 20px;
}}
h1 {{ color: #153b60; }}
.summary-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
}}
.metric {{
    padding: 15px;
    background: #edf4fa;
    border-radius: 8px;
}}
.metric strong {{
    display: block;
    font-size: 22px;
    margin-top: 8px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    background: white;
}}
th, td {{
    border-bottom: 1px solid #dce3eb;
    padding: 12px;
    text-align: left;
    vertical-align: top;
    font-size: 13px;
    overflow-wrap: anywhere;
}}
th {{
    background: #eaf0f6;
}}
@media print {{
    body {{ background: white; margin: 10px; }}
    header, .summary, .report-table {{ box-shadow: none; }}
}}
@media (max-width: 700px) {{
    body {{ margin: 12px; }}
    .summary-grid {{ grid-template-columns: 1fr; }}
    .report-table {{ overflow-x: auto; }}
    table {{ min-width: 700px; }}
}}
</style>
</head>
<body>
<header>
    <h1>AWS IAM Misconfiguration Analyzer</h1>
    <p>Security Assessment Report</p>
    <p><strong>AWS Account:</strong> {account}</p>
    <p><strong>Scan ID:</strong> {scan_id}</p>
</header>

<section class="summary">
    <h2>Risk Summary</h2>
    <div class="summary-grid">
        <div class="metric">
            Risk Level
            <strong>{risk_level}</strong>
        </div>
        <div class="metric">
            Risk Score
            <strong>{risk_score}</strong>
        </div>
        <div class="metric">
            Total Findings
            <strong>{total_findings}</strong>
        </div>
    </div>
</section>

<section class="report-table">
    <h2>Security Findings</h2>
    <table>
        <thead>
            <tr>
                <th>Finding</th>
                <th>Resource</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Risk Points</th>
                <th>Recommendation</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>
</section>

<footer>
    <p>Generated by AWS IAM Misconfiguration Analyzer.</p>
    <p>Review findings before making AWS permission changes.</p>
</footer>
</body>
</html>"""
