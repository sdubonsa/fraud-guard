"""
MongoDB database connection and client management.
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ServerSelectionTimeoutError
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection manager."""
    
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None


# Global MongoDB instance
mongodb = MongoDB()


async def connect_to_mongodb():
    """
    Connect to MongoDB on application startup.
    """
    try:
        logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}")
        mongodb.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000,
            maxPoolSize=10,
            minPoolSize=1
        )
        
        # Verify connection
        await mongodb.client.admin.command('ping')
        
        mongodb.db = mongodb.client[settings.MONGODB_DB_NAME]
        
        logger.info(f"Successfully connected to MongoDB database: {settings.MONGODB_DB_NAME}")
        
        # Create indexes
        await create_indexes()
        
    except ServerSelectionTimeoutError as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error connecting to MongoDB: {e}")
        raise


async def close_mongodb_connection():
    """
    Close MongoDB connection on application shutdown.
    """
    if mongodb.client:
        logger.info("Closing MongoDB connection")
        mongodb.client.close()
        logger.info("MongoDB connection closed")


async def create_indexes():
    """
    Create database indexes for optimal query performance.
    """
    try:
        # Transactions collection indexes
        transactions = mongodb.db.transactions
        await transactions.create_index("transaction_id", unique=True)
        await transactions.create_index([("timestamp", -1)])
        await transactions.create_index([("risk_score", -1)])
        await transactions.create_index("status")
        await transactions.create_index("user_id")
        
        # Decisions collection indexes
        decisions = mongodb.db.decisions
        await decisions.create_index("transaction_id")
        await decisions.create_index("analyst_id")
        await decisions.create_index([("timestamp", -1)])
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.warning(f"Error creating indexes: {e}")


async def get_database() -> AsyncIOMotorDatabase:
    """
    Dependency injection for database access.
    
    Returns:
        AsyncIOMotorDatabase: MongoDB database instance
    """
    return mongodb.db


async def check_mongodb_connection() -> bool:
    """
    Check if MongoDB connection is healthy.
    
    Returns:
        bool: True if connected, False otherwise
    """
    try:
        if mongodb.client is None:
            return False
        await mongodb.client.admin.command('ping')
        return True
    except Exception as e:
        logger.error(f"MongoDB health check failed: {e}")
        return False
