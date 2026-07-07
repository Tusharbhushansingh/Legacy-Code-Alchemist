from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    repository_url: str | None = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    repository_url: str | None = None

    class Config:
        from_attributes = True