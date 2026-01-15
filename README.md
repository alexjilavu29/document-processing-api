# Document Processing API

A clean, scalable REST API for document management with metadata extraction and storage.

## Features

- **Multi-format Support**: Upload and store PDF, TXT, and DOCX files
- **Automatic Metadata Extraction**: Captures filename, file size, content type, and upload timestamp
- **RESTful Endpoints**: Clean, intuitive API design for document operations
- **Pagination Support**: Efficiently list large document collections with customizable limits and pages
- **Comprehensive Error Handling**: Graceful validation with clear, user-friendly error messages
- **Full Test Suite**: 18+ test cases ensuring reliability, edge case coverage, and performance
- **Timezone-Aware Timestamps**: UTC timestamps for consistent cross-timezone operations
- **Unique File Storage**: Timestamped filenames prevent collisions and enable version tracking

## Tech Stack

- **Framework**: FastAPI (Python 3.10+)
- **Database**: SQLite with SQLModel ORM
- **Testing**: Pytest with 100% endpoint coverage
- **Linting**: Ruff for code quality
- **Async Support**: Built-in async/await for scalability

## Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Installation

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # OR
   venv\Scripts\activate  # On Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at: **http://localhost:8000**

### Access Points

- **Interactive API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative API Documentation**: http://localhost:8000/redoc (ReDoc)
- **Health Check**: http://localhost:8000/health

## Testing

### Run All Tests
```bash
pytest tests/test_documents.py -v
```

### Run Tests with Coverage
```bash
pytest tests/test_documents.py -v --tb=short
```

### Test Coverage

The test suite includes:
- ✓ File upload tests (PDF, TXT, DOCX)
- ✓ Invalid file type rejection
- ✓ Empty file detection
- ✓ Pagination functionality
- ✓ Document retrieval by ID
- ✓ Error handling (404, 400, 422 responses)
- ✓ Unique document IDs
- ✓ Health check endpoint

**All 18 tests pass** with comprehensive error handling validation.

## API Endpoints

### 1. Upload Document
**POST** `/documents/`

Upload a new document file (PDF, TXT, or DOCX).

**Request:**
- Content-Type: multipart/form-data
- Parameter: `file` (required, File)

**Response (201 Created):**
```json
{
  "id": 1,
  "filename": "document.txt",
  "size": 1024,
  "content_type": "text/plain",
  "uploaded_at": "2026-01-15T10:30:00+00:00",
  "file_path": "uploads/20260115_103000_123456_document.txt"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid file type, empty file, or file too large
- `422 Unprocessable Entity`: Missing file parameter

### 2. List Documents
**GET** `/documents/`

Retrieve paginated list of all uploaded documents.

**Query Parameters:**
- `page` (optional, integer, default: 1): Page number (1-indexed)
- `limit` (optional, integer, default: 10, max: 100): Results per page

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": 1,
      "filename": "document.txt",
      "size": 1024,
      "content_type": "text/plain",
      "uploaded_at": "2026-01-15T10:30:00+00:00",
      "file_path": "uploads/20260115_103000_123456_document.txt"
    }
  ],
  "pagination": {
    "total": 42,
    "page": 1,
    "limit": 10,
    "pages": 5
  }
}
```

**Error Responses:**
- `422 Unprocessable Entity`: Invalid page or limit parameters

### 3. Retrieve Document
**GET** `/documents/{id}`

Retrieve metadata for a specific document by ID.

**Path Parameters:**
- `id` (required, integer): Document ID

**Response (200 OK):**
```json
{
  "id": 1,
  "filename": "document.txt",
  "size": 1024,
  "content_type": "text/plain",
  "uploaded_at": "2026-01-15T10:30:00+00:00",
  "file_path": "uploads/20260115_103000_123456_document.txt"
}
```

**Error Responses:**
- `404 Not Found`: Document with given ID does not exist
- `422 Unprocessable Entity`: Invalid ID format

## File Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application initialization
│   ├── database.py          # SQLite connection & setup
│   ├── models.py            # SQLModel definitions
│   ├── services.py          # File validation & storage logic
│   └── routers/
│       ├── __init__.py
│       └── documents.py     # Document endpoints
├── tests/
│   ├── __init__.py
│   └── test_documents.py    # 18+ test cases
├── documents.db             # SQLite database (auto-created)
├── uploads/                 # Stored document files
├── requirements.txt         # Python dependencies
├── ruff.toml               # Code quality configuration
├── README.md               # This file
└── POSTMAN_TESTING_GUIDE.md # Manual testing guide
```

## Allowed File Types

| Extension | MIME Type | Status |
|-----------|-----------|--------|
| .txt | text/plain | ✓ Allowed |
| .pdf | application/pdf | ✓ Allowed |
| .docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document | ✓ Allowed |

**Note**: File validation is extension-based for consistency and security.

## Constraints & Limits

- **Maximum File Size**: 50 MB
- **Database**: SQLite (suitable for up to 100GB+ with optimization)
- **Max Pagination Limit**: 100 documents per page
- **Supported Extensions**: .txt, .pdf, .docx (case-insensitive)

## Error Handling

All endpoints implement comprehensive error handling with clear, actionable messages:

- **400 Bad Request**: Invalid file type, empty file, file too large
- **404 Not Found**: Document ID not found
- **422 Unprocessable Entity**: Validation errors (invalid parameters, missing fields)
- **500 Internal Server Error**: File system or database errors

## Performance Considerations

- **Async Operations**: Built-in async file I/O for scalability
- **Pagination**: Efficient database queries with offset/limit
- **Timestamped Filenames**: Prevents file collisions and enables sorting
- **UTC Timestamps**: Consistent timestamp handling across timezones

## Future Enhancements

- Content extraction (text, metadata from PDF/DOCX)
- File deletion endpoint with cleanup
- Document search by filename or metadata
- S3/cloud storage integration
- Authentication & authorization
- Rate limiting & API keys
- Database migration to PostgreSQL for production

## License

MIT

## Contributing

This project was built following clean code principles and best practices for REST API development.
