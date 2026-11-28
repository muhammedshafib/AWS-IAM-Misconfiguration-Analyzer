def collect_iam_access_keys(iam_client, users):

    collected_keys = []

    for user in users:

        username = user["user_name"]

        # IAM users can have up to two access keys.

        response = iam_client.list_access_keys(
            UserName=username
        )

        access_keys = response.get(
            "AccessKeyMetadata", []
        )

        for key in access_keys:

            access_key_id = key.get(
                "AccessKeyId"
            )

            # Retrieve last-used information.

            last_used_response = (
                iam_client.get_access_key_last_used(
                    AccessKeyId=access_key_id
                )
            )

            last_used = last_used_response.get(
                "AccessKeyLastUsed", {}
            )

            collected_keys.append({

                "user_name": username,

                "access_key_id": access_key_id,

                "status": key.get(
                    "Status"
                ),

                "created_date": key.get(
                    "CreateDate"
                ),

                "last_used_date": last_used.get(
                    "LastUsedDate"
                ),

                "last_used_service": last_used.get(
                    "ServiceName"
                ),

                "last_used_region": last_used.get(
                    "Region"
                )

            })

    return collected_keys