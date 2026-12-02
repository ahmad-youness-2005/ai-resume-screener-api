"""Add CV file metadata columns

Revision ID: 672d0b93c86c
Revises: 3506571305f8
Create Date: 2026-07-05 08:15:10.308001
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "672d0b93c86c"
down_revision: Union[str, Sequence[str], None] = "3506571305f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("cv_files", sa.Column("original_filename", sa.String(length=255), nullable=False))
    op.add_column("cv_files", sa.Column("file_type", sa.String(length=50), nullable=False))
    op.add_column("cv_files", sa.Column("file_size", sa.Integer(), nullable=False))
    op.add_column("cv_files", sa.Column("upload_status", sa.String(length=50), nullable=False))
    op.alter_column(
        "cv_files",
        "file_path",
        existing_type=sa.VARCHAR(length=255),
        type_=sa.String(length=500),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "cv_files",
        "file_path",
        existing_type=sa.String(length=500),
        type_=sa.VARCHAR(length=255),
        existing_nullable=False,
    )
    op.drop_column("cv_files", "upload_status")
    op.drop_column("cv_files", "file_size")
    op.drop_column("cv_files", "file_type")
    op.drop_column("cv_files", "original_filename")
