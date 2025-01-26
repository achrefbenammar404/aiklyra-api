from fastapi import HTTPException, Depends
from fastapi.security import APIKeyHeader
from src.config.settings import get_settings
from fastapi import APIRouter, HTTPException, Depends, Header
from src.schemas import BaseConversationFlowAnalysisRequest
from src.services.api_security.utils import verify_hashed_key
from typing import Annotated

settings = get_settings()
client = settings.get_mongo_client()
db = client.api_service

api_key_header = APIKeyHeader(name="X-API-Key")



def determine_cost(request: BaseConversationFlowAnalysisRequest) -> int:
    """
    Determines the cost of the operation based on the number of words in the conversations.

    Args:
        request (BaseConversationFlowAnalysisRequest): The request body.

    Returns:
        int: The calculated cost of the operation.
    """
    total_words = sum(
        len(utterance.content.split())
        for conv_id, utterances in request.conversation_data.items()
        for utterance in utterances
    )
    cost = int( (total_words * settings.charge_rate / 1_000_000) * 10 )
    return cost

# Dependency to verify API key and deduct credits
async def verify_and_deduct_credits(
    authorization: Annotated[str, Header()],
    cost: int,
) -> dict:
    """
    Verifies the API key sent in the Authorization header and deducts credits.

    Args:
        authorization (str): The Authorization header containing the API key.
        cost (int): The cost to deduct.

    Returns:
        dict: API key data from the database.

    Raises:
        HTTPException: If the API key is invalid or deduction fails.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid Authorization header format. Expected 'Bearer <API_KEY>'."
        )

    api_key = authorization.split(" ")[1]  # Extract the API key

    # Fetch all API keys for comparison
    api_keys = list(db.api_keys.find({}))
    for key_data in api_keys:
        if verify_hashed_key(api_key, key_data["api_key"]):
            # Deduct credits
            result = db.api_keys.update_one(
                {"_id": key_data["_id"]},
                {"$inc": {"credits": -cost}}
            )
            if result.matched_count == 0:
                raise HTTPException(status_code=500, detail="Error deducting credits")
            return key_data

    raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")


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


def validate_secure_key(authorization: str = Header(...)):
    """
    Validates the secure key provided in the `Authorization` header.

    Args:
        authorization (str): The `Authorization` header containing the secure key.

    Raises:
        HTTPException: If the secure key is missing or invalid.
    """

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization header format. Expected 'Bearer <SECURE_KEY>'.")

    secure_key = authorization.split("Bearer ")[1]  # Extract the key
    if secure_key != settings.AETHRA_SECURE_KEY:
        raise HTTPException(status_code=403, detail=f"Forbidden: Invalid secure key")