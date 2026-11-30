from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.services.retrieval_service import search_documents
from app.services.auth_service import get_current_user

import traceback

router = APIRouter(prefix="/search", tags=["Search"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    k: int = Field(default=5, ge=1, le=20)


@router.post("/")
def search(request: SearchRequest, current_user: dict = Depends(get_current_user)):

    try:
        results = search_documents(
            query=request.query,
            user_id=current_user["user_id"],
            k=request.k,
        )

        return {
            "query": request.query,
            "total_results": len(results),
            "results": results,
        }

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Document search failed")
