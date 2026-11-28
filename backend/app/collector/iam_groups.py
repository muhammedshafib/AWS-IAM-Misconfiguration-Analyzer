from app.utils.aws_helpers import paginate


def collect_iam_groups(iam_client):
    groups = paginate(iam_client, "list_groups")
    collected_groups = []

    for group in groups:
        group_name = group["GroupName"]

        members = paginate(
            iam_client,
            "get_group",
            GroupName=group_name,
            result_key="Users",
        )

        attached = paginate(
            iam_client,
            "list_attached_group_policies",
            GroupName=group_name,
        )

        inline_names = paginate(
            iam_client,
            "list_group_policies",
            GroupName=group_name,
        )

        inline_policies = []

        for name in inline_names:
            response = iam_client.get_group_policy(
                GroupName=group_name,
                PolicyName=name,
            )

            document = response.get("PolicyDocument", {})

            inline_policies.append({
                "policy_name": name,
                "PolicyName": name,
                "document": document,
                "PolicyDocument": document,
            })

        collected_groups.append({
            "group_name": group_name,
            "group_id": group.get("GroupId"),
            "arn": group.get("Arn"),
            "path": group.get("Path"),
            "created_date": group.get("CreateDate"),

            "users": [
                {
                    "user_name": member.get("UserName"),
                    "user_id": member.get("UserId"),
                }
                for member in members
            ],

            "attached_policies": [
                {
                    "policy_name": item.get("PolicyName"),
                    "PolicyName": item.get("PolicyName"),
                    "policy_arn": item.get("PolicyArn"),
                    "PolicyArn": item.get("PolicyArn"),
                }
                for item in attached
            ],

            "inline_policies": inline_policies,
        })

    return collected_groups