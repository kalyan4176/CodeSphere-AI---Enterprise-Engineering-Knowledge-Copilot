from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.document import Document, DocumentChunk
from app.interfaces.repositories.document_repo import DocumentRepository
from app.repositories.postgres.orm_models import DocumentORM, DocumentChunkORM


class PostgresDocumentRepository(DocumentRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        stmt = select(DocumentORM).where(DocumentORM.id == document_id)
        result = await self.db.execute(stmt)
        doc = result.scalar_one_or_none()
        return Document.model_validate(doc) if doc else None

    async def get_by_content_hash(
        self, project_id: UUID, content_hash: str
    ) -> Optional[Document]:
        stmt = select(DocumentORM).where(
            DocumentORM.project_id == project_id,
            DocumentORM.content_hash == content_hash
        )
        result = await self.db.execute(stmt)
        doc = result.scalar_one_or_none()
        return Document.model_validate(doc) if doc else None

    async def list_by_project(self, project_id: UUID) -> List[Document]:
        stmt = select(DocumentORM).where(DocumentORM.project_id == project_id).order_by(
            DocumentORM.created_at.desc()
        )
        result = await self.db.execute(stmt)
        docs = result.scalars().all()
        return [Document.model_validate(doc) for doc in docs]

    async def create(
        self,
        project_id: UUID,
        filename: str,
        storage_path: str,
        content_hash: str,
        file_type: str,
        size_bytes: int
    ) -> Document:
        doc_orm = DocumentORM(
            project_id=project_id,
            filename=filename,
            storage_path=storage_path,
            content_hash=content_hash,
            file_type=file_type,
            size_bytes=size_bytes,
            status="pending"
        )
        self.db.add(doc_orm)
        await self.db.flush()
        return Document.model_validate(doc_orm)

    async def update_status(
        self, document_id: UUID, status: str, error_message: Optional[str] = None
    ) -> Document:
        stmt = select(DocumentORM).where(DocumentORM.id == document_id)
        result = await self.db.execute(stmt)
        doc_orm = result.scalar_one_or_none()
        if not doc_orm:
            raise ValueError(f"Document with ID '{document_id}' not found")
        doc_orm.status = status
        doc_orm.error_message = error_message
        await self.db.flush()
        return Document.model_validate(doc_orm)

    async def delete(self, document_id: UUID) -> bool:
        stmt = delete(DocumentORM).where(DocumentORM.id == document_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def create_chunks(
        self, document_id: UUID, chunks: List[dict]
    ) -> List[DocumentChunk]:
        chunk_orms = []
        for c in chunks:
            chunk_orm = DocumentChunkORM(
                document_id=document_id,
                chunk_index=c["chunk_index"],
                content=c["content"],
                metadata=c.get("metadata", {}),
                embedding=c.get("embedding")
            )
            self.db.add(chunk_orm)
            chunk_orms.append(chunk_orm)
        await self.db.flush()
        return [DocumentChunk.model_validate(co) for co in chunk_orms]

    async def list_chunks(self, document_id: UUID) -> List[DocumentChunk]:
        stmt = select(DocumentChunkORM).where(
            DocumentChunkORM.document_id == document_id
        ).order_by(DocumentChunkORM.chunk_index.asc())
        result = await self.db.execute(stmt)
        chunks = result.scalars().all()
        return [DocumentChunk.model_validate(c) for c in chunks]

    async def search_dense(
        self, project_id: UUID, query_vector: List[float], limit: int = 20
    ) -> List[tuple]:
        """Query pgvector dense embeddings using cosine similarity."""
        distance_col = DocumentChunkORM.embedding.cosine_distance(query_vector)
        stmt = select(DocumentChunkORM, distance_col).join(DocumentORM).where(
            DocumentORM.project_id == project_id,
            DocumentChunkORM.embedding.is_not(None)
        ).order_by(distance_col).limit(limit)
        
        result = await self.db.execute(stmt)
        rows = result.all()
        return [
            (DocumentChunk.model_validate(row[0]), 1.0 - float(row[1]))
            for row in rows
        ]
