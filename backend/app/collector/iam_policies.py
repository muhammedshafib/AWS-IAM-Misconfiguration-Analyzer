from app.utils.aws_helpers import paginate


def collect_iam_policies(
    iam_client,
    users,
    roles,
    groups
):

    # Collect attached policy ARNs from all resources.

    attached_policy_arns = set()

    for user in users:

        for policy in user["attached_policies"]:

            attached_policy_arns.add(
                policy["policy_arn"]
            )

    for role in roles:

        for policy in role["attached_policies"]:

            attached_policy_arns.add(
                policy["policy_arn"]
            )

    for group in groups:

        for policy in group["attached_policies"]:

            attached_policy_arns.add(
                policy["policy_arn"]
            )

    # Collect customer-managed policies.
    # Scope=Local means policies created in this account.

    local_policies = paginate(
        iam_client,
        "list_policies",
        Scope="Local"
    )

    for policy in local_policies:

        attached_policy_arns.add(
            policy["Arn"]
        )

    collected_policies = []

    # Retrieve metadata and default policy document.

    for policy_arn in sorted(attached_policy_arns):

        policy_response = iam_client.get_policy(
            PolicyArn=policy_arn
        )

        policy = policy_response["Policy"]

        default_version_id = policy.get(
            "DefaultVersionId"
        )

        version_response = iam_client.get_policy_version(
            PolicyArn=policy_arn,
            VersionId=default_version_id
        )

        policy_document = version_response[
            "PolicyVersion"
        ].get("Document", {})

        collected_policies.append({

            "policy_name": policy.get(
                "PolicyName"
            ),

            "policy_id": policy.get(
                "PolicyId"
            ),

            "policy_arn": policy.get(
                "Arn"
            ),

            "path": policy.get(
                "Path"
            ),

            "description": policy.get(
                "Description"
            ),

            "create_date": policy.get(
                "CreateDate"
            ),

            "update_date": policy.get(
                "UpdateDate"
            ),

            "default_version_id": default_version_id,

            "attachment_count": policy.get(
                "AttachmentCount"
            ),

            "is_attachable": policy.get(
                "IsAttachable"
            ),

            "policy_document": policy_document

        })

    return collected_policies