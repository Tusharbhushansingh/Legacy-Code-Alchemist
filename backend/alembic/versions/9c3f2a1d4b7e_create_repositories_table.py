"""create repositories table

Revision ID: 9c3f2a1d4b7e
Revises: 01ea59afb5ce
Create Date: 2026-07-18 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9c3f2a1d4b7e'
down_revision: Union[str, Sequence[str], None] = '01ea59afb5ce'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "repositories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("repository_url", sa.String(), nullable=False),
        sa.Column("provider", sa.String(), nullable=False),
        sa.Column("default_branch", sa.String(), nullable=True),
        sa.Column("local_path", sa.String(), nullable=True),
        sa.Column(
            "status",
            sa.String(),
            server_default="REGISTERED",
            nullable=False
        ),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "repository_url",
            name="uq_repositories_project_id_repository_url"
        ),
    )
    op.create_index("ix_repositories_id", "repositories", ["id"], unique=False)
    op.create_index(
        "ix_repositories_project_id",
        "repositories",
        ["project_id"],
        unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_repositories_project_id", table_name="repositories")
    op.drop_index("ix_repositories_id", table_name="repositories")
    op.drop_table("repositories")
