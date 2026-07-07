from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.project_repository import ProjectRepository


class ProjectService:

    @staticmethod
    def create_project(
        db: Session,
        name: str,
        repository_url: str | None = None
    ):
        return ProjectRepository.create_project(
            db,
            name=name,
            repository_url=repository_url
        )

    @staticmethod
    def get_projects(db: Session):
        return ProjectRepository.get_projects(db)

    @staticmethod
    def get_project(db: Session, project_id: int):
        project = ProjectRepository.get_project(
            db,
            project_id
        )

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        return project
