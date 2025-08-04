from fastapi import APIRouter, HTTPException
from loguru import logger
from app.models.search_models import SearchRequest, SearchResponse
from app.services.search_service import search_service

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_documents(search_request: SearchRequest):
    """Search documents and generate AI answer"""
    try:
        if not search_request.query.strip():
            raise HTTPException(status_code=400, detail="Search query cannot be empty")

        result = await search_service.search_and_answer(search_request)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in search endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/documents")
async def list_documents():
    """List all processed documents"""
    try:
        from config.database import database

        # Get unique documents
        pipeline = [
            {
                "$group": {
                    "_id": "$documentId",
                    "fileName": {"$first": "$fileName"},
                    "createdAt": {"$first": "$createdAt"},
                    "chunkCount": {"$sum": 1},
                    "totalContentLength": {"$sum": {"$strLenCP": "$content"}}
                }
            },
            {"$sort": {"createdAt": -1}}
        ]

        cursor = database.collection.aggregate(pipeline)
        documents = await cursor.to_list(length=None)

        return {
            "documents": [
                {
                    "documentId": doc["_id"],
                    "fileName": doc["fileName"],
                    "createdAt": doc["createdAt"],
                    "chunkCount": doc["chunkCount"],
                    "totalContentLength": doc["totalContentLength"]
                }
                for doc in documents
            ],
            "totalDocuments": len(documents)
        }

    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete document and all its chunks"""
    try:
        from config.database import database

        result = await database.collection.delete_many({"documentId": document_id})

        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")

        return {
            "message": f"Document deleted successfully",
            "documentId": document_id,
            "deletedChunks": result.deleted_count
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")