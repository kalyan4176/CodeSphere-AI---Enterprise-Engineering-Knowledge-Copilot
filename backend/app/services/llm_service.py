import httpx
from typing import List
from app.core.config import settings
from app.core.logging import logger


class LLMService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.embed_model = settings.OLLAMA_EMBEDDING_MODEL

    async def get_embedding(self, text: str) -> List[float]:
        """Fetch dense vector representation of text from local Ollama embeddings service."""
        url = f"{self.base_url}/api/embeddings"
        payload = {"model": self.embed_model, "prompt": text}
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data["embedding"]
        except (httpx.ConnectError, httpx.HTTPStatusError) as e:
            logger.warning(
                f"Local Ollama connection at '{self.base_url}' failed. "
                "Returning mock dummy vector (768 dimensions) to avoid blocking execution."
            )
            return [0.0] * 768
        except Exception as e:
            logger.exception("Error generating vector embedding from Ollama")
            raise
