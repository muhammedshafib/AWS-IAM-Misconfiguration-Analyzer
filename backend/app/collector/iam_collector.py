from datetime import datetime, timezone

from app.collector.aws_connection import AWSConnection

from app.collector.iam_users import collect_iam_users
from app.collector.iam_roles import collect_iam_roles
from app.collector.iam_groups import collect_iam_groups
from app.collector.iam_policies import collect_iam_policies
from app.collector.iam_access_keys import collect_iam_access_keys


class IAMCollector:

    def __init__(self, profile_name="iam-analyzer"):

        self.profile_name = profile_name

        self.aws_connection = AWSConnection(
            profile_name=profile_name
        )

    def collect_all(self):

        # Step 1: Verify AWS identity.

        identity = (
            self.aws_connection.verify_connection()
        )

        # Step 2: Reuse authenticated Boto3 session.

        session = self.aws_connection.session

        # Step 3: Create IAM client.

        iam_client = session.client("iam")

        # Step 4: Collect IAM users.

        users = collect_iam_users(
            iam_client
        )

        # Step 5: Collect IAM roles.

        roles = collect_iam_roles(
            iam_client
        )

        # Step 6: Collect IAM groups.

        groups = collect_iam_groups(
            iam_client
        )

        # Step 7: Collect IAM access keys.

        access_keys = collect_iam_access_keys(
            iam_client,
            users
        )

        # Step 8: Collect managed policies.

        policies = collect_iam_policies(
            iam_client,
            users,
            roles,
            groups
        )

        # Step 9: Build final structured result.

        collection_result = {

            "scan_metadata": {

                "account_id": identity["account_id"],

                "identity_arn": identity["arn"],

                "profile_name": self.profile_name,

                "collection_time": datetime.now(
                    timezone.utc
                ).isoformat(),

                "collection_status": "completed"

            },

            "summary": {

                "total_users": len(users),

                "total_roles": len(roles),

                "total_groups": len(groups),

                "total_access_keys": len(access_keys),

                "total_policies": len(policies)

            },

            "data": {

                "users": users,

                "roles": roles,

                "groups": groups,

                "access_keys": access_keys,

                "policies": policies

            }

        }

        return collection_result