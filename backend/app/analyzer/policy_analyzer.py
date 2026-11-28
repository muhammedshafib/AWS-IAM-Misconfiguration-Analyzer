from typing import Any


PRIVILEGE_ESCALATION_ACTIONS = {
    "iam:createpolicyversion",
    "iam:setdefaultpolicyversion",
    "iam:attachuserpolicy",
    "iam:attachrolepolicy",
    "iam:attachgrouppolicy",
    "iam:putuserpolicy",
    "iam:putrolepolicy",
    "iam:putgrouppolicy",
    "iam:passrole",
    "iam:createaccesskey",
    "iam:updateloginprofile",
    "iam:addusertogroup",
}


def _as_list(value: Any) -> list:
    if value is None:
        return []

    if isinstance(value, list):
        return value

    return [value]


def _get_statements(policy_document: Any) -> list[dict]:
    if not isinstance(policy_document, dict):
        return []

    return [
        statement
        for statement in _as_list(
            policy_document.get("Statement")
        )
        if isinstance(statement, dict)
    ]


def _get_actions(statement: dict) -> list[str]:
    return [
        str(action).lower()
        for action in _as_list(statement.get("Action"))
        if action is not None
    ]


def _get_resources(statement: dict) -> list[str]:
    return [
        str(resource)
        for resource in _as_list(statement.get("Resource"))
        if resource is not None
    ]


def _make_finding(
    check_id: str,
    title: str,
    severity: str,
    entity_type: str,
    entity: dict,
    policy_name: str,
    description: str,
    evidence: dict,
    recommendation: str,
) -> dict:
    return {
        "check_id": check_id,
        "title": title,
        "severity": severity,
        "resource_type": entity_type,
        "resource_name": entity.get("user_name")
        or entity.get("role_name")
        or entity.get("group_name")
        or "Unknown",
        "resource_arn": entity.get("arn"),
        "description": description,
        "evidence": {
            "policy_name": policy_name,
            **evidence,
        },
        "recommendation": recommendation,
        "status": "open",
    }


def analyze_policy_document(
    policy_document: dict,
    entity_type: str,
    entity: dict,
    policy_name: str,
) -> list[dict]:

    findings = []

    for statement in _get_statements(policy_document):
        # Ignore Deny statements: they do not grant permissions.
        if str(statement.get("Effect", "")).lower() != "allow":
            continue

        actions = _get_actions(statement)
        resources = _get_resources(statement)
        conditions = statement.get("Condition")

        if not actions:
            continue

        # 1. Broad wildcard permissions
        wildcard_actions = [
            action for action in actions
            if action == "*" or action.endswith(":*")
        ]

        if wildcard_actions:
            is_full_admin_pattern = (
                "*" in wildcard_actions
                and "*" in resources
                and not conditions
            )

            findings.append(
                _make_finding(
                    check_id="wildcard_permissions",
                    title="Wildcard permissions detected",
                    severity="critical" if is_full_admin_pattern else "high",
                    entity_type=entity_type,
                    entity=entity,
                    policy_name=policy_name,
                    description=(
                        "The policy contains an Allow statement with "
                        "wildcard actions. The actual risk depends on "
                        "resource scope, conditions, and other controls."
                    ),
                    evidence={
                        "actions": wildcard_actions,
                        "resources": resources,
                        "condition_present": bool(conditions),
                    },
                    recommendation=(
                        "Replace wildcard actions with only the specific "
                        "actions required. Restrict resources and add "
                        "appropriate conditions."
                    ),
                )
            )

        # 2. Broad administrative permissions
        if "*" in actions and "*" in resources and not conditions:
            findings.append(
                _make_finding(
                    check_id="administrator_access",
                    title="Broad administrator-level access",
                    severity="critical",
                    entity_type=entity_type,
                    entity=entity,
                    policy_name=policy_name,
                    description=(
                        "An Allow statement grants all actions on all "
                        "resources without a statement-level condition."
                    ),
                    evidence={
                        "actions": actions,
                        "resources": resources,
                    },
                    recommendation=(
                        "Remove unrestricted administrative access unless "
                        "it is explicitly required. Apply least privilege "
                        "and separate administrative roles."
                    ),
                )
            )

        # 3. Potential privilege-escalation permissions
        risky_actions = [
            action for action in actions
            if action in PRIVILEGE_ESCALATION_ACTIONS
        ]

        if risky_actions:
            findings.append(
                _make_finding(
                    check_id="privilege_escalation",
                    title="Potential privilege-escalation permissions",
                    severity="high",
                    entity_type=entity_type,
                    entity=entity,
                    policy_name=policy_name,
                    description=(
                        "The policy grants IAM permissions that can be "
                        "involved in privilege escalation. This is a "
                        "potential risk, not proof of an exploitable path."
                    ),
                    evidence={
                        "risky_actions": risky_actions,
                        "resources": resources,
                        "condition_present": bool(conditions),
                    },
                    recommendation=(
                        "Review each permission, restrict resource scope, "
                        "and use conditions and permission boundaries where "
                        "appropriate. Validate escalation paths separately."
                    ),
                )
            )

        # 4. PassRole with broad resource scope
        if "iam:passrole" in actions:
            broad_resource = (
                not resources
                or "*" in resources
            )

            findings.append(
                _make_finding(
                    check_id="passrole_permissions",
                    title="PassRole permission requires review",
                    severity="high" if broad_resource else "medium",
                    entity_type=entity_type,
                    entity=entity,
                    policy_name=policy_name,
                    description=(
                        "The policy allows iam:PassRole. Broad resource "
                        "scope can allow a principal to pass roles that "
                        "should not be available to it."
                    ),
                    evidence={
                        "action": "iam:PassRole",
                        "resources": resources,
                        "broad_resource_scope": broad_resource,
                        "condition_present": bool(conditions),
                    },
                    recommendation=(
                        "Limit iam:PassRole to explicitly approved role "
                        "ARNs. Use iam:PassedToService conditions where "
                        "appropriate and review the permissions of the "
                        "roles being passed."
                    ),
                )
            )

    return findings


def analyze_entity_policies(
    entity_type: str,
    entity: dict,
    managed_policies: dict[str, dict],
) -> list[dict]:

    findings = []

    # Attached managed policies
    for attached_policy in entity.get("attached_policies", []):
        policy_arn = attached_policy.get("PolicyArn")

        policy_data = managed_policies.get(policy_arn, {})
        document = policy_data.get("PolicyDocument")

        if document:
            policy_name = (
                policy_data.get("PolicyName")
                or attached_policy.get("PolicyName")
                or "Managed policy"
            )

            findings.extend(
                analyze_policy_document(
                    document,
                    entity_type,
                    entity,
                    policy_name,
                )
            )

    # Inline policies
    for inline_policy in entity.get("inline_policies", []):
        document = inline_policy.get("PolicyDocument")

        if document:
            policy_name = inline_policy.get(
                "PolicyName",
                "Inline policy"
            )

            findings.extend(
                analyze_policy_document(
                    document,
                    entity_type,
                    entity,
                    policy_name,
                )
            )

    return findings