from pydantic import BaseModel, Field


class AWSConnectionRequest(BaseModel):
    profile_name: str = Field(
        default="iam-analyzer",
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9_-]+$"
    )