import boto3

from botocore.exceptions import (
    ProfileNotFound,
    NoCredentialsError,
    PartialCredentialsError,
    ClientError,
    BotoCoreError
)


class AWSConnectionError(Exception):
    """Custom exception for AWS connection failures."""
    pass


class AWSConnection:

    def __init__(self, profile_name: str = "iam-analyzer"):

        self.profile_name = profile_name
        self.session = None
        self.sts_client = None

    def create_session(self):

        try:

            self.session = boto3.Session(
                profile_name=self.profile_name
            )

            return self.session

        except ProfileNotFound:

            raise AWSConnectionError(
                "AWS profile was not found. "
                "Please check your AWS CLI configuration."
            )

        except (NoCredentialsError, PartialCredentialsError):

            raise AWSConnectionError(
                "AWS credentials are missing or incomplete."
            )

        except BotoCoreError:

            raise AWSConnectionError(
                "Unable to initialize AWS session."
            )

    def verify_connection(self):

        if self.session is None:
            self.create_session()

        try:

            region = (
                self.session.region_name or "us-east-1"
            )

            self.sts_client = self.session.client(
                "sts",
                region_name=region
            )

            identity = self.sts_client.get_caller_identity()

            arn = identity.get("Arn", "")

            if ":user/" in arn:
                identity_type = "IAM User"

            elif ":assumed-role/" in arn:
                identity_type = "Assumed IAM Role"

            elif ":role/" in arn:
                identity_type = "IAM Role"

            elif ":root" in arn:
                identity_type = "Root User"

            else:
                identity_type = "AWS Identity"

            return {
                "connected": True,
                "account_id": identity.get("Account"),
                "user_id": identity.get("UserId"),
                "arn": arn,
                "identity_type": identity_type,
                "profile_name": self.profile_name,
                "region": region
            }

        except ClientError:

            raise AWSConnectionError(
                "AWS rejected the identity verification request."
            )

        except BotoCoreError:

            raise AWSConnectionError(
                "AWS communication failed. "
                "Check your network and AWS configuration."
            )

        except Exception:

            raise AWSConnectionError(
                "An unexpected error occurred during AWS verification."
            )