from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
from config.database import connect_to_mongo, close_mongo_connection
from app.api import upload, search

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Document Processing Service")
    await connect_to_mongo()
    yield
    # Shutdown
    logger.info("Shutting down Document Processing Service")
    await close_mongo_connection()

app = FastAPI(
    title="Document Processing & Vector Search API",
    description="Upload documents, extract content, generate embeddings, and perform semantic search",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api/v1", tags=["upload"])
app.include_router(search.router, prefix="/api/v1", tags=["search"])

@app.get("/")
async def root():
    return {
        "message": "Document Processing & Vector Search API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/v1/upload",
            "search": "/api/v1/search",
            "documents": "/api/v1/documents"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )