from fastapi import APIRouter, HTTPException, status
from typing import Annotated
from sqlalchemy import func
from app.dependencies import AdminUser, DbDependency
from app.models import User
from app.schemas import AdminStats, RecrawlRequest
from app.services.semantic_search import get_collection_stats
from ingestion.pipeline import run_pipeline


router = APIRouter(prefix="/admin", tags=["Admin"])


# ─── Stats 

@router.get(
    "/stats",
    response_model=AdminStats,
    status_code=status.HTTP_200_OK
)
async def get_stats(
    _: AdminUser,
    db: DbDependency
) -> AdminStats:
    try:
        # single optimised query — no full table scan
        total_users = db.query(func.count(User.id)).scalar()
        stats = get_collection_stats()

        return AdminStats(
            total_documents=stats["total_documents"],
            total_users=total_users,
            collection_name=stats["collection_name"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get stats: {e}"
        )


# ─── Recrawl 

@router.post(
    "/recrawl",
    status_code=status.HTTP_200_OK
)
async def recrawl(
    request: Annotated[RecrawlRequest, "Recrawl request with URL and max pages"],
    _: AdminUser
) -> dict:
    try:
        result = run_pipeline(
            url=str(request.url),
            max_pages=request.max_pages
        )
        return {
            "message":         "Recrawl completed successfully",
            "url":             result["url"],
            "pages_crawled":   result["pages_crawled"],
            "total_chunks":    result["total_chunks"],
            "collection_name": result["collection_name"],
        }
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Recrawl failed: {e}"
        )