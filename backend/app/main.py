from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from contextlib import asynccontextmanager
from app.config import settings
from app.database import engine, Base
from app.routes import auth, search, admin


# ─── Lifespan ─────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(_: FastAPI):
    print(f"Starting {settings.APP_NAME}...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    yield
    print(f" Shutting down {settings.APP_NAME}...")


# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description="Semantic search engine powered by ChromaDB and sentence-transformers",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/",
    redoc_url="/redoc",
)


# ─── CORS Middleware ──────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Routes ───────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(search.router)
app.include_router(admin.router)


# ─── Health Check ─────────────────────────────────────────────────────────────

@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    return {
        "status":  "healthy",
        "app":     settings.APP_NAME,
        "version": "0.1.0",
    }


# ─── Custom OpenAPI ───────────────────────────────────────────────────────────

UNPROTECTED_ROUTES = ["/auth/register", "/auth/login", "/health"]

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=settings.APP_NAME,
        version="0.1.0",
        description="Semantic search engine powered by ChromaDB and sentence-transformers",
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
        }
    }

    for path, path_item in openapi_schema["paths"].items():
        if path not in UNPROTECTED_ROUTES:
            for method in path_item.values():
                method["security"] = [{"HTTPBearer": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi