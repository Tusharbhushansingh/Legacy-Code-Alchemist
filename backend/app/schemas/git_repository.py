import re
from datetime import datetime

from pydantic import BaseModel, field_validator


HTTPS_GIT_URL_PATTERN = re.compile(r"^https://[^/\s]+/.+")
SSH_GIT_URL_PATTERN = re.compile(
    r"^(git@[^:\s]+:.+|ssh://(?:[^@\s]+@)?[^/\s]+/.+)"
)


class GitRepositoryCreate(BaseModel):
    name: str
    repository_url: str
    provider: str | None = None
    default_branch: str | None = None

    @field_validator("name", "repository_url")
    @classmethod
    def required_text_cannot_be_blank(cls, value: str):
        value = value.strip()

        if value == "":
            raise ValueError("Field cannot be blank")

        return value

    @field_validator("repository_url")
    @classmethod
    def repository_url_must_be_git_url(cls, value: str):
        if (
            not HTTPS_GIT_URL_PATTERN.match(value)
            and not SSH_GIT_URL_PATTERN.match(value)
        ):
            raise ValueError("Repository URL must be an HTTPS or SSH Git URL")

        return value

    @field_validator("provider", "default_branch")
    @classmethod
    def optional_text_cannot_be_blank(cls, value: str | None):
        if value is not None:
            value = value.strip()

            if value == "":
                raise ValueError("Field cannot be blank")

        return value


class GitRepositoryResponse(BaseModel):
    id: int
    project_id: int
    name: str
    repository_url: str
    provider: str
    default_branch: str | None = None
    local_path: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
