"""File service for handling document uploads and storage."""
import os
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from datetime import datetime, timezone

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def init_upload_directory():
    """Create uploads directory if it doesn't exist."""
    UPLOAD_DIR.mkdir(exist_ok=True)


async def validate_and_save_file(file: UploadFile) -> tuple[str, int, str]:
    """
    Validate and save an uploaded file.

    Args:
        file: The uploaded file

    Returns:
        Tuple of (file_path, file_size, content_type)

    Raises:
        HTTPException: If file is invalid or cannot be saved
    """
    # Validate filename and extension
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided",
        )

    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Read file content to validate it's not empty and check size
    file_content = await file.read()
    file_size = len(file_content)

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is empty",
        )

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / 1024 / 1024}MB",
        )

    # Generate unique filename to avoid collisions
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    safe_filename = Path(file.filename).stem
    unique_filename = f"{timestamp}_{safe_filename}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    # Ensure upload directory exists
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # Save file
    try:
        with open(file_path, "wb") as f:
            f.write(file_content)
    except IOError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}",
        )

    return str(file_path), file_size, file.content_type


def delete_file(file_path: str):
    """
    Delete a file from storage.

    Args:
        file_path: Path to the file to delete
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except OSError:
        # Silently fail if file doesn't exist or can't be deleted
        pass

