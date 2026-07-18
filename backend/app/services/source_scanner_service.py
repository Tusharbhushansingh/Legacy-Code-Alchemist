from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.git_repository_repository import GitRepositoryRepository
from app.repositories.source_file_repository import SourceFileRepository


class SourceScannerService:
    SUPPORTED_SOURCE_TYPES = {
        ".rpgle": "RPGLE",
        ".rpg": "RPG",
        ".sqlrpgle": "SQLRPGLE",
        ".clle": "CLLE",
        ".clp": "CL",
        ".cl": "CL",
        ".pf": "DDS_PF",
        ".lf": "DDS_LF",
        ".dspf": "DSPF",
        ".prtf": "PRTF",
        ".cmd": "CMD",
        ".cbl": "COBOL",
        ".cob": "COBOL",
        ".cobol": "COBOL",
        ".sql": "SQL",
    }
    SKIPPED_FOLDERS = {
        ".git",
        "node_modules",
        "venv",
        ".venv",
        "__pycache__",
        ".pytest_cache",
    }
    SCANNABLE_REPOSITORY_STATUSES = {
        "CLONED",
        "SCANNED",
    }

    @staticmethod
    def scan_repository(db: Session, repository_id: int):
        repository = GitRepositoryRepository.get_repository(
            db,
            repository_id
        )

        if repository is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )

        if repository.status not in SourceScannerService.SCANNABLE_REPOSITORY_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository must be cloned before scanning"
            )

        if repository.local_path is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository local path does not exist"
            )

        repository_root = Path(repository.local_path)

        if not repository_root.exists():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository local path does not exist"
            )

        GitRepositoryRepository.update_status(
            db,
            repository,
            status="SCANNING"
        )

        SourceFileRepository.delete_repository_source_files(
            db,
            repository_id
        )

        source_files = SourceScannerService.discover_source_files(
            repository_root,
            repository.project_id,
            repository.id
        )

        SourceFileRepository.create_source_files(
            db,
            source_files
        )

        repository = GitRepositoryRepository.update_status(
            db,
            repository,
            status="SCANNED"
        )

        return {
            "repository_id": repository.id,
            "project_id": repository.project_id,
            "scanned_files_count": len(source_files),
            "status": repository.status
        }

    @staticmethod
    def get_repository_source_files(db: Session, repository_id: int):
        repository = GitRepositoryRepository.get_repository(
            db,
            repository_id
        )

        if repository is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )

        return SourceFileRepository.get_repository_source_files(
            db,
            repository_id
        )

    @staticmethod
    def get_source_file(db: Session, source_file_id: int):
        source_file = SourceFileRepository.get_source_file(
            db,
            source_file_id
        )

        if source_file is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Source file not found"
            )

        return source_file

    @staticmethod
    def discover_source_files(
        repository_root: Path,
        project_id: int,
        repository_id: int
    ):
        source_files = []

        for path in repository_root.rglob("*"):
            if SourceScannerService.should_skip_path(repository_root, path):
                continue

            if not path.is_file():
                continue

            extension = path.suffix.lower()
            source_type = SourceScannerService.SUPPORTED_SOURCE_TYPES.get(
                extension
            )

            if source_type is None:
                continue

            source_files.append({
                "project_id": project_id,
                "repository_id": repository_id,
                "file_path": path.relative_to(repository_root).as_posix(),
                "file_name": path.name,
                "extension": extension,
                "source_type": source_type,
                "size_bytes": path.stat().st_size,
                "line_count": SourceScannerService.count_lines(path),
                "status": "DISCOVERED"
            })

        return source_files

    @staticmethod
    def should_skip_path(repository_root: Path, path: Path):
        relative_parts = path.relative_to(repository_root).parts

        return any(
            part in SourceScannerService.SKIPPED_FOLDERS
            for part in relative_parts
        )

    @staticmethod
    def count_lines(path: Path):
        content = path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        return len(content.splitlines())
