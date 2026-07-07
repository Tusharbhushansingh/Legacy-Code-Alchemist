from sqlalchemy.orm import Session

from app.models.project import Project


class ProjectRepository:

    @staticmethod
    def create_project(
        db: Session,
        name: str,
        repository_url: str | None = None
    ):
        project = Project(
            name=name,
            repository_url=repository_url
        )

        db.add(project)
        db.commit()
        db.refresh(project)

        return project

    @staticmethod
    def get_projects(db: Session):
        return db.query(Project).all()

    @staticmethod
    def get_project(db: Session, project_id: int):
        return (
            db.query(Project)
            .filter(Project.id == project_id)
            .first()
        )