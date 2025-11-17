"""
Application FastAPI principale
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.endpoints import health, ingestion, search, chat
from app.services.vector_db.factory import get_current_vector_db_adapter


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestionnaire de cycle de vie de l'application
    """
    # Startup: Initialiser le vector DB
    print("🚀 Démarrage de l'application...")
    print(f"📊 LLM Provider: {settings.LLM_PROVIDER}")
    print(f"🗄️  Vector DB: {settings.VECTOR_DB_TYPE}")

    try:
        vector_db = await get_current_vector_db_adapter()
        print("✅ Vector DB initialisé avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation du Vector DB: {e}")

    yield

    # Shutdown
    print("👋 Arrêt de l'application...")


# Créer l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API pour l'application de méditation biblique avec RAG",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Gestionnaire d'erreurs global
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Gestionnaire d'erreurs global"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "type": type(exc).__name__
        }
    )


# Enregistrer les routers
app.include_router(health.router)
app.include_router(ingestion.router)
app.include_router(search.router)
app.include_router(chat.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
