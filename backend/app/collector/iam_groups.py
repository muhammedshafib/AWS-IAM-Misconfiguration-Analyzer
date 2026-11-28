from app.utils.aws_helpers import paginate


def collect_iam_groups(iam_client):

    groups = paginate(
        iam_client,
        "list_groups"
    )

    collected_groups = []

    for group in groups:

        group_name = group["GroupName"]

        # Retrieve group details and members.
        # GetGroup supports pagination using Marker.

        members = []
        marker = None

        while True:

            params = {
                "GroupName": group_name
            }

            if marker:
                params["Marker"] = marker

            response = iam_client.get_group(
                **params
            )

            members.extend(
                response.get("Users", [])
            )

            if not response.get("IsTruncated"):
                break

            marker = response.get("Marker")

            if not marker:
                break

        # Attached policies

        attached_policies = paginate(
            iam_client,
            "list_attached_group_policies",
            GroupName=group_name
        )

        # Inline policy names

        inline_policy_names = paginate(
            iam_client,
            "list_group_policies",
            GroupName=group_name
        )

        # Inline policy documents

        inline_policies = []

        for policy_name in inline_policy_names:

            policy_response = iam_client.get_group_policy(
                GroupName=group_name,
                PolicyName=policy_name
            )

            inline_policies.append({

                "policy_name": policy_name,

                "document": policy_response.get(
                    "PolicyDocument", {}
                )

            })

        collected_groups.append({

            "group_name": group_name,

            "group_id": group.get("GroupId"),

            "arn": group.get("Arn"),

            "path": group.get("Path"),

            "created_date": group.get(
                "CreateDate"
            ),

            "users": [

                {
                    "user_name": member.get(
                        "UserName"
                    ),

                    "user_id": member.get(
                        "UserId"
                    )

                }

                for member in members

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

            "inline_policies": inline_policies

        })

    return collected_groups