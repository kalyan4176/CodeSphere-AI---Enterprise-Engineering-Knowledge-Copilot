from uuid import UUID
from typing import List, Dict, Any
from app.interfaces.repositories.document_repo import DocumentRepository
from app.services.index_service import IndexService
from app.services.llm_service import LLMService
from app.utils.rrf import reciprocal_rank_fusion


class SearchService:
    def __init__(
        self,
        document_repo: DocumentRepository,
        index_service: IndexService,
        llm_service: LLMService
    ):
        self.document_repo = document_repo
        self.index_service = index_service
        self.llm_service = llm_service

    async def search_hybrid(
        self, project_id: UUID, query: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Run hybrid RRF search combining pgvector dense lookup and Elasticsearch BM25 sparse index."""
        # 1. Fetch dense query vector from Ollama
        query_vector = await self.llm_service.get_embedding(query)

        # 2. Query pgvector (dense semantic search)
        dense_hits = await self.document_repo.search_dense(
            project_id=project_id, query_vector=query_vector, limit=20
        )
        dense_results = [
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "content": chunk.content,
                "metadata": chunk.metadata,
                "score": score
            }
            for chunk, score in dense_hits
        ]

        # 3. Query Elasticsearch (sparse keyword search)
        sparse_results = await self.index_service.search_chunks(
            project_id=project_id, query=query, limit=20
        )

        # 4. Merge results using Reciprocal Rank Fusion (RRF)
        fused = reciprocal_rank_fusion(dense_results, sparse_results, limit=limit)

        # 5. Hydrate documents details for citations
        final_results = []
        doc_cache = {}  # Keep doc details in cache to minimize repetitive DB calls

        for item in fused:
            doc_id_str = item.get("document_id")
            if doc_id_str:
                doc_id = UUID(doc_id_str)
                if doc_id not in doc_cache:
                    doc = await self.document_repo.get_by_id(doc_id)
                    doc_cache[doc_id] = doc
                
                doc_obj = doc_cache[doc_id]
                if doc_obj:
                    item["citation"] = {
                        "filename": doc_obj.filename,
                        "file_type": doc_obj.file_type,
                        "storage_path": doc_obj.storage_path
                    }
            
            final_results.append(item)

        return final_results
