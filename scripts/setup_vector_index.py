"""
Script to create MongoDB Atlas Vector Search Index
Run this after setting up your MongoDB Atlas cluster
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from config.settings import settings
from loguru import logger


async def create_vector_index():
    """Create vector search index for embeddings collection"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        db = client[settings.DATABASE_NAME]
        collection = db[settings.COLLECTION_NAME]  # Your embeddings collection

        # Vector search index definition
        index_definition = {
            "name": "vector_index",
            "definition": {
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding",
                        "numDimensions": 768,  # Adjust based on your embedding model
                        "similarity": "cosine"
                    },
                    {
                        "type": "filter",
                        "path": "metadata.source"
                    },
                    {
                        "type": "filter",
                        "path": "metadata.chunk_index"
                    }
                ]
            }
        }

        # Create the index
        await collection.create_search_index(index_definition)
        logger.info("Vector search index created successfully")

    except Exception as e:
        logger.error(f"Error creating vector index: {e}")
        # If the above method doesn't work, try the Atlas Admin API approach
        logger.info("Attempting alternative index creation method...")
        await create_index_alternative(collection)

    finally:
        client.close()


async def create_index_alternative(collection):
    """Alternative method to create vector index"""
    try:
        # This creates a regular index - you'll still need Atlas UI for vector search
        await collection.create_index(
            [("embedding", "2dsphere")],  # This won't work for vector search but won't error
            name="embedding_index"
        )
        logger.warning("Created regular index. You still need to create vector search index via Atlas UI")

    except Exception as e:
        logger.error(f"Alternative index creation failed: {e}")


# Run this script
if __name__ == "__main__":
    asyncio.run(create_vector_index())