"""Delete a CV's analyses when the CV is deleted

Revision ID: a1b2c3d4e5f6
Revises: 672d0b93c86c
Create Date: 2026-07-05 09:00:00.000000
"""
from typing import Sequence, Union

from alembic import op


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "672d0b93c86c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("ats_analyses_cv_file_id_fkey", "ats_analyses", type_="foreignkey")
    op.create_foreign_key(
        "ats_analyses_cv_file_id_fkey",
        "ats_analyses",
        "cv_files",
        ["cv_file_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("ats_analyses_cv_file_id_fkey", "ats_analyses", type_="foreignkey")
    op.create_foreign_key(
        "ats_analyses_cv_file_id_fkey",
        "ats_analyses",
        "cv_files",
        ["cv_file_id"],
        ["id"],
    )
