from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint

from app.database import Base


class SourceFile(Base):
    __tablename__ = "source_files"
    __table_args__ = (
        UniqueConstraint(
            "repository_id",
            "file_path",
            name="uq_source_files_repository_id_file_path"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    repository_id = Column(
        Integer,
        ForeignKey("repositories.id"),
        nullable=False,
        index=True
    )
    file_path = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    extension = Column(String, nullable=False)
    source_type = Column(String, nullable=False)
    size_bytes = Column(Integer, nullable=False)
    line_count = Column(Integer, nullable=False)
    status = Column(String, nullable=False, default="DISCOVERED")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
