"""Data models for the application."""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class DocumentBase(SQLModel):
    """Base document model with common fields."""

    filename: str
    size: int
    content_type: str
    uploaded_at: datetime
    file_path: str


class Document(DocumentBase, table=True):
    """Document model for database storage."""

    id: Optional[int] = Field(default=None, primary_key=True)


class DocumentResponse(DocumentBase):
    """Document response model for API responses."""

    id: int

