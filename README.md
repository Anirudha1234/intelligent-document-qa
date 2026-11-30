# Intelligent Document Q&A Platform

A production-style **Retrieval-Augmented Generation (RAG)** application
that lets users upload PDF documents, search their content, and ask
questions with AI-generated answers grounded in retrieved document
passages.

The platform combines hybrid retrieval, metadata-based filtering,
cross-encoder reranking, context expansion, and Google Gemini to provide
relevant answers with source references.

## Features

-   **User authentication** --- registration, login, and JWT-based
    protected APIs.
-   **PDF upload and processing** --- validate and extract text from
    uploaded PDF files.
-   **Chunking** --- split document text into overlapping chunks while
    preserving document and page metadata.
-   **Hybrid retrieval** --- combine dense semantic embeddings with
    sparse BM25 retrieval.
-   **User-level isolation** --- filter retrieval results using the
    authenticated user's metadata.
-   **Reranking** --- use a CrossEncoder to improve the relevance of
    retrieved passages.
-   **Context expansion** --- retrieve neighboring chunks to provide the
    LLM with additional context.
-   **AI question answering** --- generate grounded responses using
    Google Gemini.
-   **Source references** --- return relevant document and page
    information with answers.
-   **Conversation history** --- persist conversations and messages in
    PostgreSQL.
-   **Document management** --- list uploaded documents and their
    processing details.
-   **Docker support** --- run the backend in a container.

## Screenshots

Add your screenshots to `docs/screenshots/` using the filenames shown
below.

### Login

![Login](docs/screenshots/login.png)

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### PDF upload

![File upload](docs/screenshots/file_upload.png)

### AI chat --- example 1

![Chat example 1](docs/screenshots/chat1.png)

### AI chat --- example 2

![Chat example 2](docs/screenshots/chat2.png)

### Document search --- example 1

![Document search example 1](docs/screenshots/search_document1.png)

### Document search --- example 2

![Document search example 2](docs/screenshots/search_document2.png)

## Architecture

``` text
                         ┌──────────────────────────┐
                         │     React + Vite UI      │
                         │  Login / Upload / Chat   │
                         └────────────┬─────────────┘
                                      │ HTTP + JWT
                                      ▼
                         ┌──────────────────────────┐
                         │       FastAPI API        │
                         │ Auth / Documents / Chat  │
                         │       / Search           │
                         └───────┬─────────┬────────┘
                                 │         │
                    ┌────────────┘         └──────────────┐
                    ▼                                     ▼
        ┌────────────────────────┐           ┌──────────────────────┐
        │    PostgreSQL          │           │      Qdrant          │
        │ Users, documents,      │           │ Dense + sparse       │
        │ conversations,         │           │ vectors and metadata │
        │ messages               │           └──────────┬───────────┘
        └────────────────────────┘                      │
                                                       ▼
                                            ┌──────────────────────┐
                                            │ Hybrid retrieval +   │
                                            │ CrossEncoder rerank  │
                                            │ + context expansion  │
                                            └──────────┬───────────┘
                                                       │
                                                       ▼
                                            ┌──────────────────────┐
                                            │    Google Gemini     │
                                            │ Grounded answer      │
                                            └──────────────────────┘
```

## RAG workflow

1.  A user signs in and uploads a PDF.
2.  The API validates the file and extracts its text and page metadata.
3.  The text is split into overlapping chunks.
4.  Dense embeddings and sparse BM25 vectors are generated and stored in
    Qdrant.
5.  When a user asks a question, the API applies user-level metadata
    filtering and performs hybrid retrieval.
6.  A CrossEncoder reranks the retrieved passages.
7.  Context expansion fetches neighboring chunks where applicable.
8.  The retrieved context is sent to Google Gemini with instructions to
    answer using the supplied document context.
9.  The API returns the answer and source references, while conversation
    messages are persisted in PostgreSQL.

## Technology stack

  ------------------------------------------------------------------------------
  Layer                               Technologies
  ----------------------------------- ------------------------------------------
  Frontend                            React, Vite, Axios, React Router, Lucide
                                      React

  Backend                             Python, FastAPI, Uvicorn

  Authentication                      JWT, password hashing

  Document processing                 PyPDF / LangChain document loaders,
                                      RecursiveCharacterTextSplitter

  Dense embeddings                    Hugging Face Sentence Transformers
                                      (`all-MiniLM-L6-v2`)

  Sparse retrieval                    FastEmbed BM25 (`Qdrant/bm25`)

  Vector database                     Qdrant

  Reranking                           Sentence Transformers CrossEncoder
                                      (`cross-encoder/ms-marco-MiniLM-L-6-v2`)

  LLM                                 Google Gemini

  Relational database                 PostgreSQL, SQLAlchemy

  Containerization                    Docker
  ------------------------------------------------------------------------------

## Project structure

``` text
intelligent-document-qa/
├── app/
│   ├── routers/
│   ├── services/
│   ├── models/
│   └── ...
├── frontend/
│   ├── src/
│   └── ...
├── docs/
│   └── screenshots/
├── uploads/
├── Dockerfile
├── requirements-docker.txt
├── .dockerignore
├── .env.example
└── README.md
```

The exact backend subfolders may differ as the project evolves.

## Run locally

### Prerequisites

-   Python 3.11
-   Node.js and npm
-   Docker Desktop (if running the backend in Docker)
-   A PostgreSQL database
-   A Qdrant instance (local or Qdrant Cloud)
-   A Google Gemini API key

### 1. Clone the repository

``` bash
git clone https://github.com/<your-username>/intelligent-document-qa.git
cd intelligent-document-qa
```

### 2. Configure environment variables

Create a `.env` file in the project root. Use `.env.example` as a
template and provide your own credentials.

The backend configuration includes values such as:

``` env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=your_postgresql_connection_string

QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION=documents_hybrid

JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never commit `.env` or expose API keys, database passwords, JWT secrets,
or other credentials.

### 3. Start the backend

Create and activate a virtual environment, then install the project's
backend dependencies:

``` bash
python -m venv venv
```

Windows CMD:

``` cmd
venv\Scripts\activate
pip install -r requirements.txt
```

Start the API (from the project root):

``` bash
uvicorn app.main:app --reload --port 8001
```

API documentation:

``` text
http://localhost:8001/docs
```

Use the dependency file and startup command configured in your current
checkout if they differ.

### 4. Start the frontend

Open another terminal:

``` bash
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (commonly
`http://localhost:5173`).

### 5. Run with Docker

Build the backend image from the project root:

``` bash
docker build -t intelligent-document-qa .
```

Run the container with your environment file:

``` bash
docker run -d \
  --name intelligent-document-qa-api \
  -p 8001:8000 \
  --env-file .env \
  intelligent-document-qa
```

If your Qdrant instance is a separate local container, ensure both
containers can reach each other on the same Docker network and configure
`QDRANT_URL` accordingly. For Qdrant Cloud, use the cluster URL and API
key.

## API overview

The backend exposes endpoints for the main application workflows. The
interactive Swagger documentation at `/docs` is the source of truth for
the current endpoint definitions.

  --------------------------------------------------------------------------
  Area                    Endpoint                   Purpose
  ----------------------- -------------------------- -----------------------
  Authentication          `POST /auth/register`      Register a user

  Authentication          `POST /auth/login`         Authenticate and
                                                     receive a JWT

  Documents               `POST /documents/upload`   Upload and process a
                                                     PDF

  Documents               `GET /documents/`          List the authenticated
                                                     user's documents

  Search                  `POST /search/`            Search document content

  Chat                    `POST /chat/`              Ask a question about
                                                     uploaded documents
  --------------------------------------------------------------------------

Protected endpoints require the access token in the HTTP
`Authorization: Bearer <token>` header.

## Security and data handling

-   Keep secrets in environment variables; do not commit `.env`.
-   Use authenticated user metadata to scope document retrieval.
-   Validate uploaded files before processing.
-   Restrict database and vector-store access to the application
    services.
-   Use HTTPS and secure secret management when deploying.
-   Configure persistent storage for uploaded files in production.
    Container-local filesystems may be ephemeral on hosted platforms.

## Production application

<badge>Live application</badge>

- **Frontend URL:** [Add your production frontend URL](https://your-frontend-domain.example)
- **Backend API URL:** [Add your production backend URL](https://your-backend-domain.example)
- **API documentation:** [Open production API docs](https://your-backend-domain.example/docs)

> Replace the example URLs above with your actual deployed URLs after deployment. If the application is not deployed yet, leave these as placeholders until the production services are live.

## Current deployment architecture

The application is designed to use the following services:

-   **Frontend:** Vercel
-   **Backend:** Render (Docker)
-   **Relational database:** Neon PostgreSQL
-   **Vector database:** Qdrant Cloud
-   **LLM:** Google Gemini API

Deployment status and live URLs should be added here once the services
are deployed.

## Future improvements

-   Automated RAG evaluation and regression tests.
-   More robust ingestion status tracking and background processing.
-   Object storage for uploaded PDFs in production.
-   Observability, structured logging, and usage monitoring.
-   Rate limiting and additional API hardening.

## License

Choose and add a license before making the repository public. Until a
license is added, do not assume others have permission to reuse the
code.
