from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from app.domain.document import Document, DocumentChunk


class DocumentRepository(ABC):
    @abstractmethod
    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        """Fetch document metadata by UUID."""
        pass

    @abstractmethod
    async def get_by_content_hash(
        self, project_id: UUID, content_hash: str
    ) -> Optional[Document]:
        """Fetch document in a project with a matching content hash (for de-duplication)."""
        pass

    @abstractmethod
    async def list_by_project(self, project_id: UUID) -> List[Document]:
        """List all documents belonging to a project."""
        pass

    @abstractmethod
    async def create(
        self,
        project_id: UUID,
        filename: str,
        storage_path: str,
        content_hash: str,
        file_type: str,
        size_bytes: int
    ) -> Document:
        """Store initial document record in database."""
        pass

    @abstractmethod
    async def update_status(
        self, document_id: UUID, status: str, error_message: Optional[str] = None
    ) -> Document:
        """Update processing status (e.g. processing, completed, failed)."""
        pass

    @abstractmethod
    async def delete(self, document_id: UUID) -> bool:
        """Remove document and its child chunks from DB."""
        pass

    @abstractmethod
    async def create_chunks(
        self, document_id: UUID, chunks: List[dict]
    ) -> List[DocumentChunk]:
        """Bulk insert document text chunks."""
        pass

    @abstractmethod
    async def list_chunks(self, document_id: UUID) -> List[DocumentChunk]:
        """Fetch all chunks of a specific document."""
        pass

    @abstractmethod
    async def search_dense(
        self, project_id: UUID, query_vector: List[float], limit: int = 20
    ) -> List[tuple]:
        """Query dense embeddings using cosine similarity inside pgvector."""
        pass
