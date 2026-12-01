from fastapi import FastAPI
from app.routers.documents import router as documents_router
from app.routers.search import router as search_router
from app.routers import chat
from app.routers import auth
from app.database.connection import Base, engine
from app.database import models
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    Base.metadata.create_all(bind=engine)

    yield

    # Application shutdown
    engine.dispose()


app = FastAPI(title="Intelligent Document Q&A Platform", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://intelligent-document-qa-ten.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(search_router)
app.include_router(chat.router)
app.include_router(auth.router)


@app.get("/")
def home():
    return {"message": "Document Q&A API is running"}
