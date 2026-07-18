import hashlib
import uuid
from typing import List, Optional
from uuid import UUID
from app.core.exceptions import EntityAlreadyExistsError, EntityNotFoundError
from app.core.logging import logger
from app.domain.document import Document, DocumentChunk
from app.interfaces.repositories.document_repo import DocumentRepository
from app.interfaces.repositories.project_repo import ProjectRepository
from app.services.parser_service import ParserService
from app.services.storage_service import StorageService
from app.services.llm_service import LLMService
from app.services.index_service import IndexService
from app.utils.chunker import recursive_character_split


class DocumentService:
    def __init__(
        self,
        document_repo: DocumentRepository,
        project_repo: ProjectRepository,
        storage_service: StorageService,
        parser_service: ParserService,
        llm_service: LLMService,
        index_service: IndexService
    ):
        self.document_repo = document_repo
        self.project_repo = project_repo
        self.storage_service = storage_service
        self.parser_service = parser_service
        self.llm_service = llm_service
        self.index_service = index_service

    async def ingest_document(
        self, project_id: UUID, filename: str, content: bytes
    ) -> Document:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise EntityNotFoundError(f"Project with ID '{project_id}' not found")

        content_hash = hashlib.sha256(content).hexdigest()
        existing_doc = await self.document_repo.get_by_content_hash(
            project_id=project_id, content_hash=content_hash
        )
        if existing_doc:
            raise EntityAlreadyExistsError(
                f"Document '{filename}' is a duplicate. Content is already indexed (Document ID: {existing_doc.id})."
            )

        file_uuid = uuid.uuid4()
        file_ext = filename.split(".")[-1] if "." in filename else "txt"
        storage_path = f"projects/{project_id}/docs/{file_uuid}.{file_ext}"
        
        self.storage_service.upload_file(content, storage_path)

        doc = await self.document_repo.create(
            project_id=project_id,
            filename=filename,
            storage_path=storage_path,
            content_hash=content_hash,
            file_type=file_ext,
            size_bytes=len(content)
        )
        
        return doc

    async def process_document_background(
        self, document_id: UUID, content: bytes
    ) -> None:
        try:
            doc = await self.document_repo.update_status(document_id, "processing")
            file_ext = doc.file_type.lower()
            text_content = ""
            chunks_to_create = []

            if file_ext == "pdf":
                text_content = self.parser_service.parse_pdf(content)
                split_texts = recursive_character_split(
                    text_content, chunk_size=1000, chunk_overlap=200
                )
                for idx, txt in enumerate(split_texts):
                    embedding = await self.llm_service.get_embedding(txt)
                    chunks_to_create.append({
                        "chunk_index": idx,
                        "content": txt,
                        "metadata": {"source_page": "unknown"},
                        "embedding": embedding
                    })
            elif file_ext in ["py", "js", "ts", "sql", "java", "cpp", "go"]:
                code_str = self.parser_service.parse_text(content)
                parsed_blocks = self.parser_service.parse_code(code_str, file_ext)
                for idx, block in enumerate(parsed_blocks):
                    embedding = await self.llm_service.get_embedding(block["content"])
                    chunks_to_create.append({
                        "chunk_index": idx,
                        "content": block["content"],
                        "metadata": block.get("metadata", {}),
                        "embedding": embedding
                    })
            else:
                text_content = self.parser_service.parse_text(content)
                split_texts = recursive_character_split(
                    text_content, chunk_size=1000, chunk_overlap=200
                )
                for idx, txt in enumerate(split_texts):
                    embedding = await self.llm_service.get_embedding(txt)
                    chunks_to_create.append({
                        "chunk_index": idx,
                        "content": txt,
                        "metadata": {"type": "text_block"},
                        "embedding": embedding
                    })

            if chunks_to_create:
                created_chunks = await self.document_repo.create_chunks(document_id, chunks_to_create)
                
                for cc in created_chunks:
                    await self.index_service.index_chunk(
                        chunk_id=str(cc.id),
                        document_id=str(document_id),
                        project_id=str(doc.project_id),
                        content=cc.content,
                        metadata=cc.metadata
                    )
                
            await self.document_repo.update_status(document_id, "completed")
            logger.info(f"Successfully processed and indexed document '{document_id}'")

        except Exception as e:
            logger.exception(f"Failed to process document '{document_id}' in background")
            await self.document_repo.update_status(
                document_id, "failed", error_message=str(e)
            )

    async def list_documents_for_project(self, project_id: UUID) -> List[Document]:
        return await self.document_repo.list_by_project(project_id)

    async def list_chunks_for_document(self, document_id: UUID) -> List[DocumentChunk]:
        return await self.document_repo.list_chunks(document_id)

    async def delete_document(self, document_id: UUID) -> bool:
        doc = await self.document_repo.get_by_id(document_id)
        if not doc:
            raise EntityNotFoundError(f"Document with ID '{document_id}' not found")

        self.storage_service.delete_file(doc.storage_path)
        await self.index_service.delete_chunks_by_document(str(document_id))
        return await self.document_repo.delete(document_id)
