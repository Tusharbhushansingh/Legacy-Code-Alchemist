"""create source files table

Revision ID: f5e6d7c8b9a0
Revises: 9c3f2a1d4b7e
Create Date: 2026-07-18 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f5e6d7c8b9a0'
down_revision: Union[str, Sequence[str], None] = '9c3f2a1d4b7e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "source_files",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("repository_id", sa.Integer(), nullable=False),
        sa.Column("file_path", sa.String(), nullable=False),
        sa.Column("file_name", sa.String(), nullable=False),
        sa.Column("extension", sa.String(), nullable=False),
        sa.Column("source_type", sa.String(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("line_count", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.String(),
            server_default="DISCOVERED",
            nullable=False
        ),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.ForeignKeyConstraint(["repository_id"], ["repositories.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "repository_id",
            "file_path",
            name="uq_source_files_repository_id_file_path"
        ),
    )
    op.create_index("ix_source_files_id", "source_files", ["id"], unique=False)
    op.create_index(
        "ix_source_files_project_id",
        "source_files",
        ["project_id"],
        unique=False
    )
    op.create_index(
        "ix_source_files_repository_id",
        "source_files",
        ["repository_id"],
        unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_source_files_repository_id", table_name="source_files")
    op.drop_index("ix_source_files_project_id", table_name="source_files")
    op.drop_index("ix_source_files_id", table_name="source_files")
    op.drop_table("source_files")
