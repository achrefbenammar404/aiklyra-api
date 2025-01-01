from fastapi import HTTPException, Depends
from fastapi.security import APIKeyHeader
from pymongo import MongoClient
from src.config.settings import get_settings

settings = get_settings()

# MongoDB setup
client = MongoClient(settings.MONGODB_CONNECTION_STRING)
db = client.api_service

# Security scheme
api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Depends(api_key_header)):
    api_key_data = db.api_keys.find_one({"api_key": api_key})
    if not api_key_data:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    if api_key_data["credits"] <= 0:
        raise HTTPException(status_code=403, detail="Insufficient credits")
    return api_key_data

async def deduct_credits(api_key: str, cost: int):
    result = db.api_keys.update_one(
        {"api_key": api_key},
        {"$inc": {"credits": -cost}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=500, detail="Error deducting credits")
