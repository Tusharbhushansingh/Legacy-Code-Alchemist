from datetime import datetime

from pydantic import BaseModel


class SourceFileResponse(BaseModel):
    id: int
    project_id: int
    repository_id: int
    file_path: str
    file_name: str
    extension: str
    source_type: str
    size_bytes: int
    line_count: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SourceScanSummaryResponse(BaseModel):
    repository_id: int
    project_id: int
    scanned_files_count: int
    status: str
