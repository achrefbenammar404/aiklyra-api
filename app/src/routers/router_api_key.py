import secrets
from fastapi import APIRouter, HTTPException , Header, Depends
from src.config.settings import get_settings
from src.services.api_security.utils import hash_api_key
settings = get_settings()
client = settings.get_mongo_client()
db = client.api_service
router = APIRouter()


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
        raise HTTPException(status_code=403, detail="Forbidden: Invalid secure key")


@router.post("/generate-api-key")
async def generate_api_key(user_id: str, authorization: str = Depends(validate_secure_key)):
    """
    Generates a new API key for a given user.

    Args:
        user_id (str): The user ID for which the API key is to be generated.
        authorization (str): The `Authorization` header containing the secure key.

    Returns:
        dict: The newly generated API key (plain-text).
    """
    # Generate a new API key
    new_key = secrets.token_hex(32)  # Generate a secure key
    hashed_key = hash_api_key(new_key)  # Hash the API key

    # Store the hashed key in the database
    db.api_keys.insert_one({"user_id": user_id, "api_key": hashed_key, "credits": int(settings.INIT_CREDIT)})

    # Return the plain-text API key to the user (not the hash)
    return {"api_key": new_key}



@router.post("/add-credits")
async def add_credits(
    credits: int,
    user_api_key: str = Header(..., alias="User-Api-Key"),
    authorization: str = Depends(validate_secure_key)
):
    """
    Adds credits to an existing API key.

    Args:
        credits (int): The number of credits to add.
        user_api_key (str): The user's API key extracted from the `User-Api-Key` header.
        admin_api_key (str): The admin's API key for secure authorization extracted from the `Authorization` header.
        authorization (str): The `Authorization` header containing the secure key.

    Returns:
        dict: A success message if credits were added successfully.
    """
    # Ensure user_api_key is provided and valid
    if not user_api_key:
        raise HTTPException(
            status_code=400, detail="User-Api-Key header is required."
        )

    # Add credits to the user's API key
    result = db.api_keys.update_one({"api_key": user_api_key}, {"$inc": {"credits": credits}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User API key not found")
    
    return {"message": "Credits added successfully"}

