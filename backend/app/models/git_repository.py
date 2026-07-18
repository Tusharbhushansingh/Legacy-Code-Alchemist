from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint

from app.database import Base


class GitRepository(Base):
    __tablename__ = "repositories"
    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "repository_url",
            name="uq_repositories_project_id_repository_url"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    name = Column(String, nullable=False)
    repository_url = Column(String, nullable=False)
    provider = Column(String, nullable=False)
    default_branch = Column(String, nullable=True)
    local_path = Column(String, nullable=True)
    status = Column(String, nullable=False, default="REGISTERED")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
