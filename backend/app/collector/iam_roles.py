from app.utils.aws_helpers import paginate


def collect_iam_roles(iam_client):

    roles = paginate(
        iam_client,
        "list_roles"
    )

    collected_roles = []

    for role in roles:

        role_name = role["RoleName"]

        # Attached managed policies

        attached_policies = paginate(
            iam_client,
            "list_attached_role_policies",
            RoleName=role_name
        )

        # Inline policy names

        inline_policy_names = paginate(
            iam_client,
            "list_role_policies",
            RoleName=role_name
        )

        # Retrieve inline policy documents

        inline_policies = []

        for policy_name in inline_policy_names:

            policy_response = iam_client.get_role_policy(
                RoleName=role_name,
                PolicyName=policy_name
            )

            inline_policies.append({

                "policy_name": policy_name,

                "document": policy_response.get(
                    "PolicyDocument", {}
                )

            })

        # Trust relationship

        trust_policy = role.get(
            "AssumeRolePolicyDocument", {}
        )

        # Role last used information

        role_last_used = role.get(
            "RoleLastUsed", {}
        )

        collected_roles.append({

            "role_name": role_name,

            "role_id": role.get("RoleId"),

            "arn": role.get("Arn"),

            "path": role.get("Path"),

            "created_date": role.get(
                "CreateDate"
            ),

            "description": role.get(
                "Description"
            ),

            "max_session_duration": role.get(
                "MaxSessionDuration"
            ),

            "trust_policy": trust_policy,

            "last_used_date": role_last_used.get(
                "LastUsedDate"
            ),

            "last_used_region": role_last_used.get(
                "Region"
            ),

            "attached_policies": [

                {
                    "policy_name": policy.get(
                        "PolicyName"
                    ),

                    "policy_arn": policy.get(
                        "PolicyArn"
                    )
                }

                for policy in attached_policies

            ],

            "inline_policies": inline_policies

        })

    return collected_roles