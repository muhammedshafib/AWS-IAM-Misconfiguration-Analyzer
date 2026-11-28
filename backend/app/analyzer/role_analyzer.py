def _as_list(value):
    if value is None:
        return []

    return value if isinstance(value, list) else [value]


def analyze_roles(roles: list[dict]) -> list[dict]:
    findings = []

    for role in roles:
        role_name = role.get("role_name", "Unknown")
        role_arn = role.get("arn")
        trust_policy = role.get("assume_role_policy_document", {})

        statements = _as_list(
            trust_policy.get("Statement", [])
            if isinstance(trust_policy, dict)
            else []
        )

        for statement in statements:
            if not isinstance(statement, dict):
                continue

            if str(statement.get("Effect", "")).lower() != "allow":
                continue

            principal = statement.get("Principal", {})
            condition = statement.get("Condition")

            broad_principal = (
                principal == "*"
                or (
                    isinstance(principal, dict)
                    and (
                        principal.get("AWS") == "*"
                        or principal.get("Federated") == "*"
                    )
                )
            )

            if broad_principal:
                findings.append({
                    "check_id": "broad_role_trust",
                    "title": "Role trust policy has a wildcard principal",
                    "severity": "critical" if not condition else "high",
                    "resource_type": "role",
                    "resource_name": role_name,
                    "resource_arn": role_arn,
                    "description": (
                        "The role trust policy allows a wildcard principal. "
                        "Review the trust relationship and its conditions."
                    ),
                    "evidence": {
                        "principal": principal,
                        "condition_present": bool(condition),
                        "action": statement.get("Action"),
                    },
                    "recommendation": (
                        "Replace wildcard principals with specific trusted "
                        "AWS accounts, roles, or identity providers. Add "
                        "appropriate conditions such as external ID or "
                        "audience restrictions when applicable."
                    ),
                    "status": "open",
                })

            # A cross-account root principal can delegate trust to
            # identities in that account. It is not automatically unsafe.
            aws_principals = []

            if isinstance(principal, dict):
                aws_principals = _as_list(principal.get("AWS"))

            external_accounts = [
                value for value in aws_principals
                if isinstance(value, str)
                and value.startswith("arn:aws:iam::")
                and value.endswith(":root")
            ]

            if external_accounts:
                findings.append({
                    "check_id": "cross_account_role_trust_review",
                    "title": "Cross-account role trust requires review",
                    "severity": "medium",
                    "resource_type": "role",
                    "resource_name": role_name,
                    "resource_arn": role_arn,
                    "description": (
                        "The trust policy references one or more AWS "
                        "account root principals. This can allow identities "
                        "in those accounts to assume the role if their own "
                        "permissions also allow it."
                    ),
                    "evidence": {
                        "trusted_account_principals": external_accounts,
                        "condition_present": bool(condition),
                    },
                    "recommendation": (
                        "Confirm that each trusted account is approved. "
                        "Where possible, trust specific role principals "
                        "and use suitable external ID or other conditions."
                    ),
                    "status": "open",
                })

        # Inline role policy review
        inline_policies = role.get("inline_policies", [])

        if inline_policies:
            findings.append({
                "check_id": "role_inline_policy_review",
                "title": "Role has inline policies",
                "severity": "informational",
                "resource_type": "role",
                "resource_name": role_name,
                "resource_arn": role_arn,
                "description": (
                    "One or more inline policies are embedded directly "
                    "in this role."
                ),
                "evidence": {
                    "inline_policy_names": [
                        policy.get("PolicyName", "Unknown")
                        for policy in inline_policies
                    ]
                },
                "recommendation": (
                    "Review the inline policy permissions and consider "
                    "reusable managed policies where appropriate."
                ),
                "status": "open",
            })

    return findings