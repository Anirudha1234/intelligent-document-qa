from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pathlib import Path
from uuid import uuid4
from app.services.pdf_service import extract_pdf
from app.services.chunking_service import create_chunks
from app.services.vector_store import store_chunks
from app.services.auth_service import get_current_user

from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Document
from sqlalchemy import desc


import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="only PDF files are allowed")

    document_id = str(uuid4())
    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    size = 0
    header = b""

    try:
        with file_path.open("wb") as output:
            while chunk := await file.read(1024 * 1024):  # Read in 1 MB

                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail="File size exceeds the maximum limit of 10 MB",
                    )

                if len(header) < 5:
                    header += chunk[: 5 - len(header)]

                output.write(chunk)

        if header != b"%PDF-":
            raise HTTPException(status_code=400, detail="Invalid PDF file")

        pages = extract_pdf(str(file_path), document_id, file.filename)

        for page in pages:
            page.metadata["user_id"] = current_user["user_id"]

        chunks = create_chunks(pages)
        vector_store = store_chunks(chunks)

        document = Document(
            id=document_id,
            filename=file.filename,
            total_pages=len(pages),
            stored_chunks=len(chunks),
            user_id=current_user["user_id"],
        )

        db.add(document)
        db.commit()

        return {
            "message": "PDF uploaded successfully",
            "document_id": document_id,
            "filename": file.filename,
            "total_pages": len(pages),
            "stored_chunks": len(chunks),
            # "pages": [
            #     {
            #         "page_number": page.metadata["page_number"],
            #         "text_preview": page.page_content[:200],
            #     }
            #     for page in pages
            # ],
            "chunks": [
                {
                    "chunk_id": chunk.metadata["chunk_id"],
                    "page_number": chunk.metadata["page_number"],
                    "text_preview": chunk.page_content[:150],
                }
                for chunk in chunks
            ],
        }

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception as e:
        logger.exception("PDF processing failed")
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"PDF processing failed: {str(e)}")

    finally:
        await file.close()


@router.get("/")
def get_documents(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    documents = (
        db.query(Document)
        .filter(Document.user_id == current_user["user_id"])
        .order_by(desc(Document.created_at))
        .all()
    )

    return {
        "total_documents": len(documents),
        "documents": [
            {
                "id": doc.id,
                "filename": doc.filename,
                "total_pages": doc.total_pages,
                "stored_chunks": doc.stored_chunks,
                "created_at": doc.created_at,
            }
            for doc in documents
        ],
    }
