"""Lazy MongoDB access; importing API routes does not connect to MongoDB."""

import os

_client = None


def get_client():
    """Create the async client only when a Mongo-backed attribute is requested."""
    global _client
    if _client is None:
        from motor.motor_asyncio import AsyncIOMotorClient

        mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        _client = AsyncIOMotorClient(mongo_url)
    return _client


def get_database():
    return get_client().adaptive_quiz_db


def __getattr__(name):
    """Keep legacy collection imports lazy and backwards-compatible."""
    if name == "client":
        return get_client()
    if name == "db":
        return get_database()
    collections = {
        "questions_collection": "questions",
        "sessions_collection": "quiz_sessions",
        "chat_history_collection": "chat_history",
        "chat_collection": "chat_sessions",
    }
    if name in collections:
        return get_database().get_collection(collections[name])
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
