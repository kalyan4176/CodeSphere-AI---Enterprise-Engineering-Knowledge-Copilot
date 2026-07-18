from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from app.api.deps import get_current_user, get_search_service
from app.domain.user import User
from app.schemas.search import SearchResult
from app.services.search_service import SearchService

router = APIRouter()


@router.get(
    "/projects/{project_id}/search",
    response_model=List[SearchResult],
    status_code=status.HTTP_200_OK
)
async def query_hybrid_search(
    project_id: UUID,
    q: str = Query(..., min_length=1, description="Search query string"),
    limit: int = Query(10, ge=1, le=50, description="Max results to return"),
    search_service: SearchService = Depends(get_search_service),
    current_user: User = Depends(get_current_user)
) -> List[SearchResult]:
    """Execute reciprocal rank fusion hybrid search over vector database and keyword indexes."""
    return await search_service.search_hybrid(
        project_id=project_id, query=q, limit=limit
    )
