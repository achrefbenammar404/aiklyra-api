import secrets
from fastapi import APIRouter, HTTPException
from pymongo import MongoClient
from src.config.settings import get_settings

settings = get_settings()
client = MongoClient(settings.MONGODB_CONNECTION_STRING)
db = client.api_service
router = APIRouter()

@router.post("/generate-api-key")
async def generate_api_key(user_id: str):
    new_key = secrets.token_hex(32)  # Generate a secure key
    db.api_keys.insert_one({"user_id": user_id, "api_key": new_key, "credits": settings.INIT_CREDIT})
    return {"api_key": new_key}

@router.post("/add-credits")
async def add_credits(api_key: str, credits: int):
    result = db.api_keys.update_one({"api_key": api_key}, {"$inc": {"credits": credits}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="API key not found")
    return {"message": "Credits added successfully"}
