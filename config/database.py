from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from loguru import logger
from config.settings import settings


class Database:
    client: AsyncIOMotorClient = None
    database = None
    collection = None


database = Database()


async def connect_to_mongo():
    """Create database connection"""
    try:
        database.client = AsyncIOMotorClient(settings.MONGODB_URL)
        database.database = database.client[settings.DATABASE_NAME]
        database.collection = database.database[settings.COLLECTION_NAME]

        # Test connection
        await database.client.admin.command('ping')
        logger.info("Connected to MongoDB successfully")

        # Create vector search index if it doesn't exist
        await create_vector_index()

    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close database connection"""
    if database.client:
        database.client.close()
        logger.info("MongoDB connection closed")


async def create_vector_index():
    """Create vector search index for embeddings"""
    try:
        # Check if index already exists
        indexes = await database.collection.list_indexes().to_list(length=None)
        index_names = [idx["name"] for idx in indexes]

        if settings.VECTOR_INDEX_NAME not in index_names:
            # Note: Vector search indexes need to be created via MongoDB Atlas UI or CLI
            # This is a placeholder for documentation
            logger.info(f"Vector index '{settings.VECTOR_INDEX_NAME}' should be created in MongoDB Atlas")
            logger.info(
                "Index configuration: {'fields': [{'type': 'vector', 'path': 'embedding', 'numDimensions': 1536, 'similarity': 'cosine'}]}")
    except Exception as e:
        logger.error(f"Error checking vector index: {e}")