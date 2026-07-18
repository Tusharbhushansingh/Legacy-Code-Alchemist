from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.git_repository_repository import GitRepositoryRepository
from app.repositories.project_repository import ProjectRepository


class GitRepositoryService:

    @staticmethod
    def create_repository(
        db: Session,
        project_id: int,
        name: str,
        repository_url: str,
        provider: str | None = None,
        default_branch: str | None = None
    ):
        project = ProjectRepository.get_project(db, project_id)

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        existing_repository = (
            GitRepositoryRepository.get_repository_by_project_and_url(
                db,
                project_id,
                repository_url
            )
        )

        if existing_repository is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository already exists for this project"
            )

        return GitRepositoryRepository.create_repository(
            db,
            project_id=project_id,
            name=name,
            repository_url=repository_url,
            provider=provider or GitRepositoryService.infer_provider(
                repository_url
            ),
            default_branch=default_branch
        )

    @staticmethod
    def get_project_repositories(db: Session, project_id: int):
        project = ProjectRepository.get_project(db, project_id)

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        return GitRepositoryRepository.get_project_repositories(
            db,
            project_id
        )

    @staticmethod
    def get_repository(db: Session, repository_id: int):
        repository = GitRepositoryRepository.get_repository(
            db,
            repository_id
        )

        if repository is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )

        return repository

    @staticmethod
    def infer_provider(repository_url: str):
        repository_url = repository_url.lower()

        if "github.com" in repository_url:
            return "github"

        if "gitlab.com" in repository_url:
            return "gitlab"

        if "bitbucket.org" in repository_url:
            return "bitbucket"

        return "other"
