"""Document management endpoints."""
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status, Query
from sqlmodel import Session, select, func

from app.models import Document, DocumentResponse
from app.database import get_session
from app.services import validate_and_save_file, delete_file

router = APIRouter(prefix="/documents", tags=["documents"])


class PaginationMeta:
    """Pagination metadata."""

    def __init__(self, total: int, page: int, limit: int):
        self.total = total
        self.page = page
        self.limit = limit
        self.pages = (total + limit - 1) // limit


@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...), session: Session = Depends(get_session)
):
    """
    Upload a new document.

    Accepts PDF, TXT, and DOCX files. Extracts metadata and stores the file.

    Args:
        file: The document file to upload
        session: Database session

    Returns:
        DocumentResponse with the uploaded document metadata and ID

    Raises:
        400: If file type is invalid or file is empty
        500: If file cannot be saved
    """
    # Validate and save the file
    file_path, file_size, content_type = await validate_and_save_file(file)

    # Create document record in database
    document = Document(
        filename=file.filename,
        size=file_size,
        content_type=content_type,
        uploaded_at=datetime.now(timezone.utc),
        file_path=file_path,
    )

    session.add(document)
    session.commit()
    session.refresh(document)

    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        size=document.size,
        content_type=document.content_type,
        uploaded_at=document.uploaded_at,
        file_path=document.file_path,
    )


@router.get("/")
async def list_documents(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(10, ge=1, le=100, description="Results per page"),
    session: Session = Depends(get_session),
):
    """
    List all documents with pagination.

    Args:
        page: Page number (1-indexed, default 1)
        limit: Number of results per page (default 10, max 100)
        session: Database session

    Returns:
        Paginated list of documents with metadata
    """
    # Calculate offset
    offset = (page - 1) * limit

    # Get total count
    total = session.exec(select(func.count(Document.id))).one()

    # Get paginated results
    statement = select(Document).offset(offset).limit(limit)
    documents = session.exec(statement).all()

    # Create pagination metadata
    pagination = PaginationMeta(total, page, limit)

    return {
        "data": [
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                size=doc.size,
                content_type=doc.content_type,
                uploaded_at=doc.uploaded_at,
                file_path=doc.file_path,
            )
            for doc in documents
        ],
        "pagination": {
            "total": pagination.total,
            "page": pagination.page,
            "limit": pagination.limit,
            "pages": pagination.pages,
        },
    }


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int, session: Session = Depends(get_session)
):
    """
    Retrieve a specific document by ID.

    Args:
        document_id: The ID of the document to retrieve
        session: Database session

    Returns:
        DocumentResponse with the requested document metadata

    Raises:
        404: If document with given ID is not found
    """
    document = session.get(Document, document_id)

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {document_id} not found",
        )

    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        size=document.size,
        content_type=document.content_type,
        uploaded_at=document.uploaded_at,
        file_path=document.file_path,
    )

