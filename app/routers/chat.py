from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.services.retrieval_service import search_documents
from app.services.llm_service import generate_answer
from app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    add_message,
)

from app.services.query_service import rewrite_query
from app.services.auth_service import get_current_user

from sqlalchemy.orm import Session
from app.database.connection import get_db

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = None
    k: int = Field(default=5, ge=1, le=20)


@router.post("/")
def chat(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    try:
        user_id = current_user["user_id"]

        # Step 1: Create or retrieve conversation
        conversation_id = request.conversation_id

        if not conversation_id:
            conversation_id = create_conversation(db, user_id)

        history = get_conversation_history(db, conversation_id, user_id)

        # Step 2: Rewrite follow up question using Gemini
        rewritten_query = rewrite_query(query=request.query, history=history)

        # Step 3: Retrieve relevant document context
        context = search_documents(query=rewritten_query, user_id=user_id, k=request.k)

        # print("\n--- REWRITTEN QUERY ---")
        # print(rewritten_query)

        # print("\n--- RETRIEVED CONTEXT ---")
        # for item in context:
        #     print(
        #         f"Page: {item['metadata']['page_number']}\n"
        #         f"Text: {item['text'][:500]}\n"
        #     )

        if not context:
            answer = (
                "I could not find any relevant information" "in the uploaded documents."
            )
            sources = []
        else:
            # step 4 : Generate grounded answer
            answer = generate_answer(
                query=request.query, context=context, history=history
            )

            sources = []

            seen_sources = set()

            for item in context:
                metadata = item["metadata"]

                source_key = (metadata.get("document_id"), metadata.get("page_number"))

                if source_key not in seen_sources:
                    seen_sources.add(source_key)

                    sources.append(
                        {
                            "document_id": metadata.get("document_id"),
                            "filename": metadata.get("filename"),
                            "page_number": metadata.get("page_number"),
                        }
                    )

        # step 5 : save conversation messages
        add_message(db, conversation_id, "user", request.query)
        add_message(db, conversation_id, "assistant", answer)

        return {
            "conversation_id": conversation_id,
            "query": request.query,
            "rewritten_query": rewritten_query,
            "answer": answer,
            "sources": sources,
        }

    except HTTPException:
        raise

    except Exception:
        import logging

        logging.exception("Chat error")
        raise HTTPException(status_code=500, detail="Failed to generate answer")
