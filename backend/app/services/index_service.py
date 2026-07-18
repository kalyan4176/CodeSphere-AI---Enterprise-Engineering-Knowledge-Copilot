from elasticsearch import AsyncElasticsearch, ConnectionError
from app.core.config import settings
from app.core.logging import logger
from typing import List, Dict, Any


class IndexService:
    def __init__(self):
        # Initialize async Elasticsearch client
        self.es = AsyncElasticsearch(settings.ELASTICSEARCH_URL)
        self.index_name = "codesphere_chunks"

    async def ensure_index_exists(self) -> None:
        """Verify Elasticsearch connectivity and create index mappings if missing."""
        try:
            exists = await self.es.indices.exists(index=self.index_name)
            if not exists:
                mappings = {
                    "mappings": {
                        "properties": {
                            "chunk_id": {"type": "keyword"},
                            "document_id": {"type": "keyword"},
                            "project_id": {"type": "keyword"},
                            "content": {"type": "text", "analyzer": "standard"},
                            "metadata": {"type": "object", "enabled": False}
                        }
                    }
                }
                await self.es.indices.create(index=self.index_name, body=mappings)
                logger.info(f"Elasticsearch index '{self.index_name}' successfully initialized.")
        except ConnectionError:
            logger.warning(
                f"Could not connect to Elasticsearch at '{settings.ELASTICSEARCH_URL}'. "
                "Hybrid keyword retrieval will run in fallback mock mode."
            )
        except Exception as e:
            logger.exception("Error checking/creating Elasticsearch index mappings")

    async def index_chunk(
        self, chunk_id: str, document_id: str, project_id: str, content: str, metadata: dict
    ) -> None:
        """Push a parsed document chunk to the Elasticsearch search index."""
        try:
            await self.es.index(
                index=self.index_name,
                id=chunk_id,
                body={
                    "chunk_id": chunk_id,
                    "document_id": document_id,
                    "project_id": project_id,
                    "content": content,
                    "metadata": metadata
                }
            )
        except ConnectionError:
            pass  # Fallback silently on connection issues
        except Exception as e:
            logger.error(f"Failed to index chunk '{chunk_id}' in Elasticsearch: {str(e)}")

    async def delete_chunks_by_document(self, document_id: str) -> None:
        """Wipe all index records belonging to a deleted document."""
        try:
            query = {
                "query": {
                    "term": {
                        "document_id": document_id
                    }
                }
            }
            await self.es.delete_by_query(index=self.index_name, body=query)
        except ConnectionError:
            pass
        except Exception as e:
            logger.error(f"Failed to delete document chunks from Elasticsearch: {str(e)}")

    async def search_chunks(
        self, project_id: str, query: str, limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Run BM25 sparse keyword query against Elasticsearch chunks."""
        try:
            body = {
                "size": limit,
                "query": {
                    "bool": {
                        "must": [
                            {"match": {"content": query}}
                        ],
                        "filter": [
                            {"term": {"project_id": str(project_id)}}
                        ]
                    }
                }
            }
            response = await self.es.search(index=self.index_name, body=body)
            hits = response["hits"]["hits"]
            
            results = []
            for hit in hits:
                source = hit["_source"]
                results.append({
                    "chunk_id": source["chunk_id"],
                    "content": source["content"],
                    "metadata": source["metadata"],
                    "score": hit["_score"]
                })
            return results
        except ConnectionError:
            logger.warning("Elasticsearch disconnected. Returning empty sparse search list.")
            return []
        except Exception as e:
            logger.error(f"Elasticsearch search failed: {str(e)}")
            return []

    async def close(self) -> None:
        """Close connection pools."""
        await self.es.close()
