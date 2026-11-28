from app.utils.aws_helpers import paginate


def collect_iam_users(iam_client):

    users = paginate(
        iam_client,
        "list_users"
    )

    collected_users = []

    for user in users:

        username = user["UserName"]

        # Collect MFA devices

        mfa_devices = paginate(
            iam_client,
            "list_mfa_devices",
            UserName=username
        )

        # Collect attached managed policies

        attached_policies = paginate(
            iam_client,
            "list_attached_user_policies",
            UserName=username
        )

        # Collect inline policy names

        inline_policy_names = paginate(
            iam_client,
            "list_user_policies",
            UserName=username
        )

        # Collect inline policy documents

        inline_policies = []

        for policy_name in inline_policy_names:

            policy_response = iam_client.get_user_policy(
                UserName=username,
                PolicyName=policy_name
            )

            inline_policies.append({
                "policy_name": policy_name,
                "document": policy_response.get(
                    "PolicyDocument", {}
                )
            })

        # Collect group memberships

        groups = paginate(
            iam_client,
            "list_groups_for_user",
            UserName=username
        )

        collected_users.append({

            "user_name": username,

            "user_id": user.get("UserId"),

            "arn": user.get("Arn"),

            "path": user.get("Path"),

            "created_date": user.get(
                "CreateDate"
            ),

            "password_last_used": user.get(
                "PasswordLastUsed"
            ),

            "mfa_enabled": len(mfa_devices) > 0,

            "mfa_devices": [
                {
                    "serial_number": device.get(
                        "SerialNumber"
                    ),
                    "device_type": (
                        "Virtual" if device.get(
                            "SerialNumber", ""
                        ).startswith("arn:aws:iam::")
                        else "Hardware"
                    )
                }
                for device in mfa_devices
            ],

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

            "inline_policies": inline_policies,

            "groups": [
                group.get("GroupName")
                for group in groups
            ]

        })

    return collected_users