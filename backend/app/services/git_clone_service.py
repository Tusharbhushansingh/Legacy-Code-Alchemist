import subprocess
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.git_repository_repository import GitRepositoryRepository


class GitCloneService:
    STORAGE_ROOT = Path("storage")
    CLONE_TIMEOUT_SECONDS = 120

    @staticmethod
    def clone_repository(db: Session, repository_id: int):
        repository = GitRepositoryRepository.get_repository(
            db,
            repository_id
        )

        if repository is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )

        target_path = (
            GitCloneService.STORAGE_ROOT
            / "repositories"
            / str(repository.project_id)
            / str(repository.id)
        )

        if target_path.exists():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository already cloned at target path"
            )

        GitRepositoryRepository.update_clone_state(
            db,
            repository,
            status="CLONING"
        )

        target_path.parent.mkdir(parents=True, exist_ok=True)
        command = GitCloneService.build_clone_command(
            repository.repository_url,
            target_path,
            repository.default_branch
        )

        try:
            subprocess.run(
                command,
                shell=False,
                check=True,
                capture_output=True,
                text=True,
                timeout=GitCloneService.CLONE_TIMEOUT_SECONDS
            )

        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
            GitRepositoryRepository.update_clone_state(
                db,
                repository,
                status="FAILED"
            )

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Git clone failed"
            )

        return GitRepositoryRepository.update_clone_state(
            db,
            repository,
            status="CLONED",
            local_path=str(target_path)
        )

    @staticmethod
    def build_clone_command(
        repository_url: str,
        target_path: Path,
        default_branch: str | None = None
    ):
        command = [
            "git",
            "clone",
            "--depth",
            "1"
        ]

        if default_branch is not None:
            command.extend([
                "--branch",
                default_branch
            ])

        command.extend([
            repository_url,
            str(target_path)
        ])

        return command
