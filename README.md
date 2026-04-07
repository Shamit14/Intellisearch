
# 🔍 IntelliSearch

**A semantic search engine that goes beyond keywords.** IntelliSearch crawls websites, generates vector embeddings from their content, and lets users perform natural-language searches powered by AI-generated insights — all through a polished React frontend.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Semantic Search** | Query by meaning, not just keywords — powered by `all-MiniLM-L6-v2` sentence embeddings and ChromaDB |
| **AI Insights** | Every search result includes a concise AI-generated summary via LM Studio (Mistral 7B) |
| **Web Crawling** | Crawl any website with Firecrawl — content is cleaned, chunked, embedded, and stored automatically |
| **JWT Authentication** | Secure register / login flow with bcrypt password hashing and bearer token auth |
| **Admin Dashboard** | Admin-only panel for system stats, user counts, and on-demand re-crawling of websites |
| **Source Filtering** | Filter search results by source domain |
| **Relevance Scoring** | Cosine-similarity scores with configurable minimum thresholds |

---

## 🏗️ Architecture

```
IntelliSearch/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── main.py             # App entrypoint, CORS, lifespan
│   │   ├── config.py           # Pydantic settings from .env
│   │   ├── database.py         # SQLAlchemy engine & session (SQLite)
│   │   ├── models.py           # User ORM model
│   │   ├── schemas.py          # Pydantic request/response schemas
│   │   ├── security.py         # Password hashing & JWT encode/decode
│   │   ├── dependencies.py     # FastAPI dependency injection
│   │   ├── prompts.json        # AI insight prompt templates
│   │   ├── routes/
│   │   │   ├── auth.py         # POST /auth/register, /auth/login, GET /auth/me
│   │   │   ├── search.py       # POST /search/
│   │   │   └── admin.py        # GET /admin/stats, POST /admin/recrawl
│   │   └── services/
│   │       ├── models.py       # Lazy-loaded SentenceTransformer singleton
│   │       ├── semantic_search.py  # Query embedding, ChromaDB search, result parsing
│   │       └── insights.py     # Async LM Studio integration for AI summaries
│   └── ingestion/
│       ├── crawl.py            # Firecrawl website crawler & markdown cleaner
│       ├── embed.py            # Text chunking, embedding generation, ChromaDB storage
│       └── pipeline.py         # End-to-end crawl → embed pipeline (CLI & importable)
│
├── frontend/                   # React + Vite SPA
│   └── src/
│       ├── App.jsx             # React Router setup
│       ├── main.jsx            # App mount
│       ├── index.css           # Global styles & design system
│       ├── api/axios.js        # Axios instance with auth interceptor
│       ├── context/AuthContext.jsx  # Auth state management
│       ├── components/
│       │   ├── ProtectedRoute.jsx   # Auth guard
│       │   └── AdminRoute.jsx       # Admin guard
│       └── pages/
│           ├── LoginPage.jsx        # Login form
│           ├── RegisterPage.jsx     # Registration form
│           ├── SearchPage.jsx       # Core search interface with insights
│           └── AdminPage.jsx        # Admin dashboard & recrawl controls
│
├── .env                        # Environment variables (NOT committed)
├── pyproject.toml              # Python dependencies (uv/pip)
└── .gitignore
```

---

## 🛠️ Tech Stack

### Backend
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) with async support
- **Database:** SQLite via [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (mapped columns)
- **Vector Store:** [ChromaDB](https://www.trychroma.com/) with persistent storage & cosine similarity
- **Embeddings:** [SentenceTransformers](https://www.sbert.net/) — `all-MiniLM-L6-v2`
- **AI Insights:** [LM Studio](https://lmstudio.ai/) (local Mistral 7B) via OpenAI-compatible API
- **Web Crawling:** [Firecrawl](https://firecrawl.dev/) for structured web scraping
- **Auth:** [python-jose](https://github.com/mpdavis/python-jose) (JWT) + [passlib](https://passlib.readthedocs.io/) (bcrypt)
- **Package Manager:** [uv](https://github.com/astral-sh/uv)

### Frontend
- **Framework:** [React 19](https://react.dev/) with [Vite 8](https://vitejs.dev/)
- **Routing:** [React Router v7](https://reactrouter.com/)
- **HTTP Client:** [Axios](https://axios-http.com/) with JWT interceptor
- **Styling:** Vanilla CSS with custom design system

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+**
- **Node.js 18+** & npm
- **[uv](https://github.com/astral-sh/uv)** (Python package manager)
- **[LM Studio](https://lmstudio.ai/)** running locally with a loaded model (e.g. Mistral 7B Instruct)
- **[Firecrawl](https://firecrawl.dev/) API key**

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/IntelliSearch.git
cd IntelliSearch
```

### 2. Set up environment variables

Create a `.env` file in the project root:

```env
# ─── App
APP_NAME=IntelliSearch
DEBUG=False

# ─── JWT
SECRET_KEY=<your-secret-key>          # Generate: openssl rand -hex 32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ─── Firecrawl
FIRECRAWL_API_KEY=<your-firecrawl-api-key>

# ─── LM Studio
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=mistral-7b-instruct-v0.3

# ─── ChromaDB
CHROMA_COLLECTION_NAME=intellisearch
CHROMA_PERSIST_DIR=./backend/ingestion/chroma_store
```

### 3. Install backend dependencies

```bash
uv sync
```

### 4. Run the ingestion pipeline

Crawl a website and build the vector index:

```bash
uv run python -m ingestion.pipeline https://example.com 10
```

### 5. Start the backend

```bash
uv run uvicorn backend.app.main:app --reload --port 8000
```

The API docs are available at **http://localhost:8000** (Swagger UI) and **http://localhost:8000/redoc**.

### 6. Install frontend dependencies

```bash
cd frontend
npm install
```

### 7. Start the frontend

```bash
npm run dev
```

The app is available at **http://localhost:5173**.

---

## 📡 API Reference

### Authentication
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/auth/register` | Register a new user | ✗ |
| `POST` | `/auth/login` | Login & receive JWT | ✗ |
| `GET` | `/auth/me` | Get current user profile | ✓ |

### Search
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/search/` | Semantic search with optional filters | ✓ |

**Request body:**
```json
{
  "query": "your search query",
  "top_k": 10,
  "min_score": 0.0,
  "source_filter": null
}
```

### Admin
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/admin/stats` | System statistics | Admin |
| `POST` | `/admin/recrawl` | Re-crawl a website | Admin |

### Health
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/health` | Health check | ✗ |

---

## 🔐 Security Notes

- **JWT tokens** expire after 30 minutes (configurable)
- **Passwords** are hashed with bcrypt (72-char limit enforced)
- **API keys & secrets** are loaded from `.env` and marked as `SecretStr` in Pydantic — never logged or serialized
- The `.env` file is **excluded from version control** — see [`.env.example`](#2-set-up-environment-variables) for the required variables

---

## 📸 Screenshots

### 🔍 Search Interface

![Search](./docs/search.png)

### 🤖 Results with AI Insights

![Results](./docs/results.png)

### 🛠️ Admin Dashboard

![Admin](./docs/admin.png)

---


## 📝 License

This project is for educational and personal use.
