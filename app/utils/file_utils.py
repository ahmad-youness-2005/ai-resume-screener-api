import os
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status


ALLOWED_CV_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
}

MAX_CV_SIZE = 5 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


def validate_cv_file(file: UploadFile) -> None:
    if file.content_type not in ALLOWED_CV_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are allowed",
        )


def validate_file_content(file_path: Path, content_type: str) -> None:
    with open(file_path, "rb") as file:
        header = file.read(4)

    if content_type == "application/pdf":
        if not header.startswith(b"%PDF"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PDF file content",
            )
        return

    if content_type == (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ):
        with open(file_path, "rb") as file:
            signature = file.read(2)
        if signature != b"PK":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid DOCX file content",
            )


def generate_unique_filename(file: UploadFile) -> str:
    extension = ALLOWED_CV_TYPES.get(file.content_type)

    if extension is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type",
        )

    return f"{uuid4()}{extension}"


def ensure_upload_directory(upload_dir: str) -> None:
    Path(upload_dir).mkdir(parents=True, exist_ok=True)


def remove_file_if_exists(file_path: Path) -> None:
    if file_path.exists():
        file_path.unlink()


def save_upload_stream(source, destination: Path) -> int:
    total = 0

    try:
        with open(destination, "wb") as buffer:
            while True:
                chunk = source.read(CHUNK_SIZE)
                if not chunk:
                    break

                total += len(chunk)
                if total > MAX_CV_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            f"File size exceeds the maximum allowed size of "
                            f"{MAX_CV_SIZE // (1024 * 1024)} MB"
                        ),
                    )

                buffer.write(chunk)
    except OSError:
        remove_file_if_exists(destination)
        raise

    return total


def get_file_size(file_path: str) -> int:
    return os.path.getsize(file_path)
