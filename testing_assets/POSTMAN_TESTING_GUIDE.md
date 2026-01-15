# Postman Testing Guide - Document Processing API

## API Base URL
```
http://localhost:8000
```

## API Documentation
Access the interactive API documentation at: http://localhost:8000/docs

---

## Test Case 1: Upload test.txt File

**Endpoint:** `POST /documents/`

**Steps:**
1. Open Postman
2. Create a new request (POST)
3. Enter URL: `http://localhost:8000/documents/`
4. Go to the **Body** tab
5. Select **form-data**
6. Add a key named `file` (set Type to **File**)
7. Click the value field and select `test.txt` from the root directory
8. Click **Send**

**Expected Response (201 Created):**
```json
{
  "id": 1,
  "filename": "test.txt",
  "size": 28,
  "content_type": "text/plain",
  "uploaded_at": "2026-01-15T11:10:00.123456+00:00",
  "file_path": "uploads/20260115_111000_123456_test.txt"
}
```

**What to verify:**
- Status code is 201
- ID is assigned and unique
- Size matches the file size (28 bytes for test.txt)
- Content type is text/plain
- File path is generated with timestamp prefix

---

## Test Case 2: Upload test.pdf File

**Endpoint:** `POST /documents/`

**Steps:**
1. Create another new POST request
2. Enter URL: `http://localhost:8000/documents/`
3. Go to the **Body** tab, select **form-data**
4. Add key `file` (Type: **File**)
5. Select `test.pdf` from the root directory
6. Click **Send**

**Expected Response (201 Created):**
```json
{
  "id": 2,
  "filename": "test.pdf",
  "size": <actual_pdf_size>,
  "content_type": "application/pdf",
  "uploaded_at": "2026-01-15T11:10:05.123456+00:00",
  "file_path": "uploads/20260115_111005_123456_test.pdf"
}
```

**What to verify:**
- Status code is 201
- ID is 2 (incremented from previous)
- Content type is application/pdf
- File size is correctly reported

---

## Test Case 3: Upload test.docx File

**Endpoint:** `POST /documents/`

**Steps:**
1. Create another new POST request
2. Enter URL: `http://localhost:8000/documents/`
3. Go to the **Body** tab, select **form-data**
4. Add key `file` (Type: **File**)
5. Select `test.docx` from the root directory
6. Click **Send**

**Expected Response (201 Created):**
```json
{
  "id": 3,
  "filename": "test.docx",
  "size": <actual_docx_size>,
  "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "uploaded_at": "2026-01-15T11:10:10.123456+00:00",
  "file_path": "uploads/20260115_111010_123456_test.docx"
}
```

**What to verify:**
- Status code is 201
- ID is 3 (incremented)
- Content type is correct for DOCX
- File saved successfully

---

## Test Case 4: List All Documents (with Pagination)

**Endpoint:** `GET /documents/`

**Steps:**
1. Create a new GET request
2. Enter URL: `http://localhost:8000/documents/`
3. Click **Send**

**Expected Response (200 OK):**
```json
{
  "data": [
    {
      "id": 1,
      "filename": "test.txt",
      "size": 28,
      "content_type": "text/plain",
      "uploaded_at": "2026-01-15T11:10:00.123456+00:00",
      "file_path": "uploads/20260115_111000_123456_test.txt"
    },
    {
      "id": 2,
      "filename": "test.pdf",
      "size": <pdf_size>,
      "content_type": "application/pdf",
      "uploaded_at": "2026-01-15T11:10:05.123456+00:00",
      "file_path": "uploads/20260115_111005_123456_test.pdf"
    },
    {
      "id": 3,
      "filename": "test.docx",
      "size": <docx_size>,
      "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "uploaded_at": "2026-01-15T11:10:10.123456+00:00",
      "file_path": "uploads/20260115_111010_123456_test.docx"
    }
  ],
  "pagination": {
    "total": 3,
    "page": 1,
    "limit": 10,
    "pages": 1
  }
}
```

**What to verify:**
- Status code is 200
- All 3 documents are listed
- Pagination shows total: 3, pages: 1
- Default page is 1 and limit is 10

---

## Test Case 5: List with Custom Pagination

**Endpoint:** `GET /documents/`

**Steps:**
1. Create a new GET request
2. Enter URL: `http://localhost:8000/documents/?page=1&limit=2`
3. Click **Send**

**Expected Response (200 OK):**
```json
{
  "data": [
    <first 2 documents>
  ],
  "pagination": {
    "total": 3,
    "page": 1,
    "limit": 2,
    "pages": 2
  }
}
```

**What to verify:**
- Status code is 200
- Only 2 documents returned (due to limit=2)
- Total is 3, but pages is now 2
- Pagination respects the limit parameter

---

## Test Case 6: Retrieve Specific Document by ID

**Endpoint:** `GET /documents/{id}`

**Steps:**
1. Create a new GET request
2. Enter URL: `http://localhost:8000/documents/1`
3. Click **Send**

**Expected Response (200 OK):**
```json
{
  "id": 1,
  "filename": "test.txt",
  "size": 28,
  "content_type": "text/plain",
  "uploaded_at": "2026-01-15T11:10:00.123456+00:00",
  "file_path": "uploads/20260115_111000_123456_test.txt"
}
```

**What to verify:**
- Status code is 200
- Correct document returned with ID 1
- All metadata is present and accurate

---

## Test Case 7: Retrieve Non-Existent Document (Error Handling)

**Endpoint:** `GET /documents/{id}`

**Steps:**
1. Create a new GET request
2. Enter URL: `http://localhost:8000/documents/999`
3. Click **Send**

**Expected Response (404 Not Found):**
```json
{
  "detail": "Document with ID 999 not found"
}
```

**What to verify:**
- Status code is 404
- Clear error message indicating document not found
- No data returned

---

## Test Case 8: Upload Invalid File Type (Error Handling)

**Endpoint:** `POST /documents/`

**Steps:**
1. Create a new POST request
2. Enter URL: `http://localhost:8000/documents/`
3. Go to the **Body** tab, select **form-data**
4. Create any file with `.exe` or `.jpg` extension (or use an existing non-allowed type)
5. Add key `file` (Type: **File**) and select this file
6. Click **Send**

**Expected Response (400 Bad Request):**
```json
{
  "detail": "File type not allowed. Allowed types: .docx, .pdf, .txt"
}
```

**What to verify:**
- Status code is 400
- Clear error message listing allowed file types
- Request properly rejected

---

## Test Case 9: Upload Empty File (Error Handling)

**Endpoint:** `POST /documents/`

**Steps:**
1. Create a new POST request
2. Enter URL: `http://localhost:8000/documents/`
3. Go to the **Body** tab, select **form-data**
4. Create an empty text file (0 bytes)
5. Add key `file` (Type: **File**) and select this empty file
6. Click **Send**

**Expected Response (400 Bad Request):**
```json
{
  "detail": "File is empty"
}
```

**What to verify:**
- Status code is 400
- Clear error message about empty file
- File rejected before processing

---

## Test Case 10: Health Check Endpoint

**Endpoint:** `GET /health`

**Steps:**
1. Create a new GET request
2. Enter URL: `http://localhost:8000/health`
3. Click **Send**

**Expected Response (200 OK):**
```json
{
  "status": "healthy"
}
```

**What to verify:**
- Status code is 200
- API is responsive and healthy

---

## Summary of Test Results

After running all test cases, you should have:

✓ Test 1: Uploaded test.txt successfully
✓ Test 2: Uploaded test.pdf successfully
✓ Test 3: Uploaded test.docx successfully
✓ Test 4: Listed all 3 documents with pagination
✓ Test 5: Verified custom pagination (page/limit parameters)
✓ Test 6: Retrieved specific document by ID
✓ Test 7: Verified 404 error for non-existent document
✓ Test 8: Verified rejection of invalid file types
✓ Test 9: Verified rejection of empty files
✓ Test 10: Verified health check endpoint

All endpoints working correctly with proper error handling and validation!

