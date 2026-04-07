from fastapi import APIRouter, HTTPException, status
from typing import Annotated
from app.dependencies import CurrentUser
from app.schemas import SearchRequest, SearchResponse
from app.services.semantic_search import semantic_search


router = APIRouter(prefix="/search", tags=["Search"])


@router.post(
    "/",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK
)
async def search(
    request: Annotated[SearchRequest, "Search request with query and filters"],
    _: CurrentUser
) -> SearchResponse:
    try:
        results = await semantic_search(request)
        return results
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {e}"
        )