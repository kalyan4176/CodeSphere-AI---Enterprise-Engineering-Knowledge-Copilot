import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.api.deps import (
    get_user_repository,
    get_workspace_repository,
    get_project_repository,
    get_document_repository,
    get_search_service,
    get_current_user
)
from app.domain.user import User
from app.domain.document import Document, DocumentChunk
from uuid import uuid4
from datetime import datetime, timezone

# Create mock repositories & services
mock_user_repo = AsyncMock()
mock_workspace_repo = AsyncMock()
mock_project_repo = MagicMock()
mock_project_repo.get_by_id = AsyncMock()
mock_document_repo = MagicMock()
mock_document_repo.get_by_content_hash = AsyncMock()
mock_document_repo.create = AsyncMock()
mock_document_repo.list_by_project = AsyncMock()
mock_document_repo.list_chunks = AsyncMock()
mock_search_service = AsyncMock()

# Mock active user session
dummy_user = User(
    id=uuid4(),
    email="tester@example.com",
    hashed_password="mocked_hashed_password",
    full_name="Tester User",
    is_active=True,
    is_superuser=False,
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc)
)

# Register overrides
app.dependency_overrides[get_user_repository] = lambda: mock_user_repo
app.dependency_overrides[get_workspace_repository] = lambda: mock_workspace_repo
app.dependency_overrides[get_project_repository] = lambda: mock_project_repo
app.dependency_overrides[get_document_repository] = lambda: mock_document_repo
app.dependency_overrides[get_search_service] = lambda: mock_search_service
app.dependency_overrides[get_current_user] = lambda: dummy_user

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_mocks():
    mock_user_repo.reset_mock()
    mock_workspace_repo.reset_mock()
    mock_project_repo.get_by_id.reset_mock()
    mock_document_repo.get_by_content_hash.reset_mock()
    mock_document_repo.create.reset_mock()
    mock_document_repo.list_by_project.reset_mock()
    mock_document_repo.list_chunks.reset_mock()
    mock_search_service.reset_mock()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user_success():
    email = "test@example.com"
    user_id = uuid4()
    
    mock_user_repo.get_by_email.return_value = None
    mock_user_repo.create.return_value = User(
        id=user_id,
        email=email,
        hashed_password="mocked_hashed_password",
        full_name="Test User",
        is_active=True,
        is_superuser=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "securepassword123", "full_name": "Test User"}
    )
    
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["email"] == email
    assert json_data["full_name"] == "Test User"
    assert "hashed_password" not in json_data


def test_upload_document_success():
    project_id = uuid4()
    doc_id = uuid4()
    
    mock_project_repo.get_by_id.return_value = MagicMock()
    mock_document_repo.get_by_content_hash.return_value = None
    
    mock_document_repo.create.return_value = Document(
        id=doc_id,
        project_id=project_id,
        filename="test_script.py",
        storage_path=f"projects/{project_id}/docs/{doc_id}.py",
        content_hash="mock_hash",
        file_type="py",
        size_bytes=100,
        status="pending",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    file_payload = {"file": ("test_script.py", b"print('hello world')", "text/x-python")}
    
    response = client.post(
        f"/api/v1/projects/{project_id}/documents/upload",
        files=file_payload
    )
    
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["filename"] == "test_script.py"
    assert json_data["status"] == "pending"


def test_list_documents():
    project_id = uuid4()
    doc_id = uuid4()
    
    mock_document_repo.list_by_project.return_value = [
        Document(
            id=doc_id,
            project_id=project_id,
            filename="document.pdf",
            storage_path="path/to/s3",
            content_hash="hash",
            file_type="pdf",
            size_bytes=1024,
            status="completed",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
    ]

    response = client.get(f"/api/v1/projects/{project_id}/documents")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["filename"] == "document.pdf"
    assert json_data[0]["status"] == "completed"


def test_hybrid_search_success():
    project_id = uuid4()
    chunk_id = uuid4()
    doc_id = uuid4()
    
    mock_search_service.search_hybrid.return_value = [
        {
            "chunk_id": str(chunk_id),
            "document_id": str(doc_id),
            "content": "fused RRF search result",
            "metadata": {"type": "text_block"},
            "rrf_score": 0.0325,
            "citation": {
                "filename": "guide.md",
                "file_type": "md",
                "storage_path": "path/to/minio"
            }
        }
    ]

    response = client.get(f"/api/v1/projects/{project_id}/search?q=JWT")
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["content"] == "fused RRF search result"
    assert json_data[0]["rrf_score"] == pytest.approx(0.0325)
    assert json_data[0]["citation"]["filename"] == "guide.md"
