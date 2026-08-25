from pymongo import MongoClient
import logging
from app.config import settings

logger = logging.getLogger("dims.mongodb")

_mongo_client: MongoClient = None
_mongo_db = None

def get_mongo_client() -> MongoClient:
    global _mongo_client
    if _mongo_client is None:
        try:
            _mongo_client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
            logger.info("MongoDB client connected successfully.")
        except Exception as e:
            logger.error(f"Error connecting to MongoDB: {e}")
            raise e
    return _mongo_client

def get_mongo_db():
    global _mongo_db
    if _mongo_db is None:
        client = get_mongo_client()
        _mongo_db = client[settings.MONGODB_DB_NAME]
    return _mongo_db

def ping_mongo() -> bool:
    try:
        client = get_mongo_client()
        client.admin.command('ping')
        return True
    except Exception as e:
        logger.warning(f"MongoDB ping failed: {e}")
        return False
