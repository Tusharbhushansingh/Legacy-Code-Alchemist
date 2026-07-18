from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.git_repository import (
    GitRepositoryCreate,
    GitRepositoryResponse,
)
from app.services.git_clone_service import GitCloneService
from app.services.git_repository_service import GitRepositoryService

router = APIRouter(
    tags=["Repositories"]
)


@router.post(
    "/projects/{project_id}/repositories",
    response_model=GitRepositoryResponse
)
def create_repository(
    project_id: int,
    repository: GitRepositoryCreate,
    db: Session = Depends(get_db)
):
    return GitRepositoryService.create_repository(
        db,
        project_id=project_id,
        name=repository.name,
        repository_url=repository.repository_url,
        provider=repository.provider,
        default_branch=repository.default_branch
    )


@router.get(
    "/projects/{project_id}/repositories",
    response_model=list[GitRepositoryResponse]
)
def get_project_repositories(
    project_id: int,
    db: Session = Depends(get_db)
):
    return GitRepositoryService.get_project_repositories(
        db,
        project_id
    )


@router.get(
    "/repositories/{repository_id}",
    response_model=GitRepositoryResponse
)
def get_repository(
    repository_id: int,
    db: Session = Depends(get_db)
):
    return GitRepositoryService.get_repository(
        db,
        repository_id
    )


@router.post(
    "/repositories/{repository_id}/clone",
    response_model=GitRepositoryResponse
)
def clone_repository(
    repository_id: int,
    db: Session = Depends(get_db)
):
    return GitCloneService.clone_repository(
        db,
        repository_id
    )
