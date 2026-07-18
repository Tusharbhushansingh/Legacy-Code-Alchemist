from sqlalchemy.orm import Session

from app.models.git_repository import GitRepository


class GitRepositoryRepository:

    @staticmethod
    def create_repository(
        db: Session,
        project_id: int,
        name: str,
        repository_url: str,
        provider: str,
        default_branch: str | None = None
    ):
        repository = GitRepository(
            project_id=project_id,
            name=name,
            repository_url=repository_url,
            provider=provider,
            default_branch=default_branch,
            status="REGISTERED"
        )

        db.add(repository)
        db.commit()
        db.refresh(repository)

        return repository

    @staticmethod
    def get_project_repositories(db: Session, project_id: int):
        return (
            db.query(GitRepository)
            .filter(GitRepository.project_id == project_id)
            .all()
        )

    @staticmethod
    def get_repository(db: Session, repository_id: int):
        return (
            db.query(GitRepository)
            .filter(GitRepository.id == repository_id)
            .first()
        )

    @staticmethod
    def get_repository_by_project_and_url(
        db: Session,
        project_id: int,
        repository_url: str
    ):
        return (
            db.query(GitRepository)
            .filter(
                GitRepository.project_id == project_id,
                GitRepository.repository_url == repository_url
            )
            .first()
        )

    @staticmethod
    def update_clone_state(
        db: Session,
        repository: GitRepository,
        status: str,
        local_path: str | None = None
    ):
        repository.status = status

        if local_path is not None:
            repository.local_path = local_path

        db.commit()
        db.refresh(repository)

        return repository

    @staticmethod
    def update_status(
        db: Session,
        repository: GitRepository,
        status: str
    ):
        repository.status = status

        db.commit()
        db.refresh(repository)

        return repository
