from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.source_file import (
    SourceFileResponse,
    SourceScanSummaryResponse,
)
from app.services.source_scanner_service import SourceScannerService

router = APIRouter(
    tags=["Source Files"]
)


@router.post(
    "/repositories/{repository_id}/scan",
    response_model=SourceScanSummaryResponse
)
def scan_repository(
    repository_id: int,
    db: Session = Depends(get_db)
):
    return SourceScannerService.scan_repository(
        db,
        repository_id
    )


@router.get(
    "/repositories/{repository_id}/source-files",
    response_model=list[SourceFileResponse]
)
def get_repository_source_files(
    repository_id: int,
    db: Session = Depends(get_db)
):
    return SourceScannerService.get_repository_source_files(
        db,
        repository_id
    )


@router.get(
    "/source-files/{source_file_id}",
    response_model=SourceFileResponse
)
def get_source_file(
    source_file_id: int,
    db: Session = Depends(get_db)
):
    return SourceScannerService.get_source_file(
        db,
        source_file_id
    )
