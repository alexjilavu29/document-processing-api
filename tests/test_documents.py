"""Test suite for document management API."""
import io
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from app.main import app
from app.database import get_session
from app.models import Document


@pytest.fixture(name="session")
def session_fixture():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    """Create a test client with a mock database session."""

    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


class TestDocumentUpload:
    """Tests for document upload functionality."""

    def test_upload_txt_file_success(self, client: TestClient, session: Session):
        """Test successful upload of a TXT file."""
        file_content = b"Sample text content"
        files = {
            "file": ("test.txt", io.BytesIO(file_content), "text/plain")
        }

        response = client.post("/documents/", files=files)

        assert response.status_code == 201
        data = response.json()
        assert data["filename"] == "test.txt"
        assert data["size"] == len(file_content)
        assert data["content_type"] == "text/plain"
        assert "id" in data
        assert "uploaded_at" in data
        assert "file_path" in data

        # Verify document was saved to database
        documents = session.exec(select(Document)).all()
        assert len(documents) == 1
        assert documents[0].filename == "test.txt"

    def test_upload_pdf_file_success(self, client: TestClient, session: Session):
        """Test successful upload of a PDF file."""
        file_content = b"%PDF-1.4\n%Sample PDF content"
        files = {
            "file": ("test.pdf", io.BytesIO(file_content), "application/pdf")
        }

        response = client.post("/documents/", files=files)

        assert response.status_code == 201
        data = response.json()
        assert data["filename"] == "test.pdf"
        assert data["content_type"] == "application/pdf"

    def test_upload_docx_file_success(self, client: TestClient):
        """Test successful upload of a DOCX file."""
        file_content = b"PK\x03\x04\x14\x00\x06\x00"  # DOCX magic bytes
        files = {
            "file": (
                "test.docx",
                io.BytesIO(file_content),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        }

        response = client.post("/documents/", files=files)

        assert response.status_code == 201
        data = response.json()
        assert data["filename"] == "test.docx"

    def test_upload_invalid_file_type(self, client: TestClient):
        """Test upload of invalid file type (exe)."""
        file_content = b"MZ\x90\x00"  # EXE magic bytes
        files = {
            "file": ("malware.exe", io.BytesIO(file_content), "application/octet-stream")
        }

        response = client.post("/documents/", files=files)

        assert response.status_code == 400
        data = response.json()
        assert "not allowed" in data["detail"].lower()

    def test_upload_empty_file(self, client: TestClient):
        """Test upload of empty file."""
        files = {"file": ("empty.txt", io.BytesIO(b""), "text/plain")}

        response = client.post("/documents/", files=files)

        assert response.status_code == 400
        data = response.json()
        assert "empty" in data["detail"].lower()

    def test_upload_invalid_mime_type(self, client: TestClient):
        """Test upload with mismatched MIME type is accepted if extension is valid."""
        # Since we validate by extension, a file with valid extension but wrong MIME type
        # should be accepted (MIME type is not validated, only extension)
        file_content = b"This is text but claimed to be PDF"
        files = {"file": ("test.txt", io.BytesIO(file_content), "application/pdf")}

        response = client.post("/documents/", files=files)

        # Should succeed because .txt extension is valid
        assert response.status_code == 201
        data = response.json()
        assert data["filename"] == "test.txt"

    def test_upload_no_filename(self, client: TestClient):
        """Test upload with no filename returns validation error."""
        files = {"file": ("", io.BytesIO(b"content"), "text/plain")}

        response = client.post("/documents/", files=files)

        # FastAPI returns 422 for validation errors with clear message
        assert response.status_code == 422
        detail = response.json()["detail"]
        # Verify error message is informative
        assert len(detail) > 0


class TestDocumentListing:
    """Tests for document listing functionality."""

    def test_list_documents_empty(self, client: TestClient):
        """Test listing documents when none exist."""
        response = client.get("/documents/")

        assert response.status_code == 200
        data = response.json()
        assert data["data"] == []
        assert data["pagination"]["total"] == 0
        assert data["pagination"]["pages"] == 0

    def test_list_documents_with_pagination(self, client: TestClient, session: Session):
        """Test listing documents with pagination."""
        # Upload 15 documents
        for i in range(15):
            file_content = f"Document {i}".encode()
            files = {
                "file": (f"doc_{i}.txt", io.BytesIO(file_content), "text/plain")
            }
            client.post("/documents/", files=files)

        # Test default pagination (page 1, limit 10)
        response = client.get("/documents/")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 10
        assert data["pagination"]["total"] == 15
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["limit"] == 10
        assert data["pagination"]["pages"] == 2

        # Test page 2
        response = client.get("/documents/?page=2&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 5
        assert data["pagination"]["page"] == 2

    def test_list_documents_custom_limit(self, client: TestClient):
        """Test listing documents with custom limit."""
        # Upload 5 documents
        for i in range(5):
            file_content = f"Document {i}".encode()
            files = {
                "file": (f"doc_{i}.txt", io.BytesIO(file_content), "text/plain")
            }
            client.post("/documents/", files=files)

        response = client.get("/documents/?limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["pages"] == 3

    def test_list_documents_invalid_page(self, client: TestClient):
        """Test listing documents with invalid page number."""
        response = client.get("/documents/?page=0")
        assert response.status_code == 422  # Validation error

    def test_list_documents_limit_too_high(self, client: TestClient):
        """Test listing documents with limit exceeding maximum."""
        response = client.get("/documents/?limit=101")
        assert response.status_code == 422  # Validation error


class TestDocumentRetrieval:
    """Tests for document retrieval functionality."""

    def test_get_document_success(self, client: TestClient):
        """Test retrieving a document by ID."""
        file_content = b"Test document content"
        files = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
        upload_response = client.post("/documents/", files=files)
        doc_id = upload_response.json()["id"]

        response = client.get(f"/documents/{doc_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == doc_id
        assert data["filename"] == "test.txt"
        assert data["size"] == len(file_content)

    def test_get_document_not_found(self, client: TestClient):
        """Test retrieving a non-existent document."""
        response = client.get("/documents/999")

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_get_document_invalid_id(self, client: TestClient):
        """Test retrieving a document with invalid ID format."""
        response = client.get("/documents/invalid")

        assert response.status_code == 422  # Validation error


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestErrorHandling:
    """Tests for error handling and edge cases."""

    def test_upload_multiple_files_sequentially(self, client: TestClient):
        """Test uploading multiple files sequentially."""
        for i in range(3):
            file_content = f"Document {i}".encode()
            files = {
                "file": (f"doc_{i}.txt", io.BytesIO(file_content), "text/plain")
            }
            response = client.post("/documents/", files=files)
            assert response.status_code == 201

        # Verify all are listed
        response = client.get("/documents/")
        assert len(response.json()["data"]) == 3

    def test_documents_have_unique_ids(self, client: TestClient):
        """Test that uploaded documents have unique IDs."""
        ids = []
        for i in range(5):
            file_content = f"Document {i}".encode()
            files = {
                "file": (f"doc_{i}.txt", io.BytesIO(file_content), "text/plain")
            }
            response = client.post("/documents/", files=files)
            ids.append(response.json()["id"])

        # Verify all IDs are unique
        assert len(ids) == len(set(ids))

