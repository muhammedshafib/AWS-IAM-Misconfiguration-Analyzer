from pydantic import BaseModel, Field, field_validator
import re


class ScanRequest(BaseModel):
    profile_name: str = Field(
        default="iam-analyzer",
        min_length=1,
        max_length=64,
        description="Name of the configured AWS CLI profile",
    )

    @field_validator("profile_name")
    @classmethod
    def validate_profile_name(cls, value: str) -> str:
        value = value.strip()

        if not re.fullmatch(r"[a-zA-Z0-9_-]+", value):
            raise ValueError(
                "Profile name may contain only letters, numbers, "
                "underscores, and hyphens."
            )

        return value