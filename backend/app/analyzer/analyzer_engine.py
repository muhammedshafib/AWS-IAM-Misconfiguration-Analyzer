import hashlib

from app.analyzer.policy_analyzer import analyze_entity_policies
from app.analyzer.user_analyzer import analyze_users
from app.analyzer.role_analyzer import analyze_roles
from app.analyzer.access_key_analyzer import analyze_access_keys


def _build_policy_map(policies) -> dict:
    """
    Convert collected managed policies into:
    {
        "policy ARN": {
            "PolicyName": "...",
            "PolicyDocument": {...}
        }
    }
    """
    if isinstance(policies, dict):
        policy_items = list(policies.values())
    elif isinstance(policies, list):
        policy_items = policies
    else:
        policy_items = []

    policy_map = {}

    for policy in policy_items:
        if not isinstance(policy, dict):
            continue

        arn = policy.get("PolicyArn") or policy.get("arn")

        if arn:
            policy_map[arn] = policy

    return policy_map


def _assign_finding_ids(findings: list[dict]) -> list[dict]:
    """
    Create stable IDs so the same finding has the same ID
    when the same scan evidence is analysed again.
    """
    for finding in findings:
        identity = "|".join([
            finding.get("check_id", ""),
            finding.get("resource_type", ""),
            finding.get("resource_name", ""),
            str(finding.get("evidence", {})),
        ])

        digest = hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()[:16]

        finding["finding_id"] = f"F-{digest}"

    return findings


def analyze_scan_data(scan_data: dict) -> dict:
    """
    Analyse the output returned by IAMCollector.collect_all().
    This function does not make AWS API calls.
    """

    data = scan_data.get("data", {})

    users = data.get("users", [])
    roles = data.get("roles", [])
    groups = data.get("groups", [])
    access_keys = data.get("access_keys", [])
    policies = data.get("policies", [])

    managed_policy_map = _build_policy_map(policies)

    findings = []

    # 1. User-level checks
    findings.extend(analyze_users(users))

    # 2. Role trust policy and inline policy checks
    findings.extend(analyze_roles(roles))

    # 3. Access-key checks
    findings.extend(analyze_access_keys(access_keys))

    # 4. Managed and inline policy permission checks
    for user in users:
        findings.extend(
            analyze_entity_policies(
                "user",
                user,
                managed_policy_map,
            )
        )

    for role in roles:
        findings.extend(
            analyze_entity_policies(
                "role",
                role,
                managed_policy_map,
            )
        )

    for group in groups:
        findings.extend(
            analyze_entity_policies(
                "group",
                group,
                managed_policy_map,
            )
        )

    findings = _assign_finding_ids(findings)

    severity_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "informational": 0,
    }

    for finding in findings:
        severity = finding.get("severity", "informational").lower()

        if severity in severity_counts:
            severity_counts[severity] += 1

    return {
        "scan_metadata": scan_data.get("scan_metadata", {}),
        "summary": {
            "total_findings": len(findings),
            "severity_counts": severity_counts,
            "resources_analyzed": {
                "users": len(users),
                "roles": len(roles),
                "groups": len(groups),
                "access_keys": len(access_keys),
                "managed_policies": len(managed_policy_map),
            },
        },
        "findings": findings,
    }