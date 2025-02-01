import secrets
from fastapi import APIRouter, HTTPException , Header, Depends
from src.config.settings import get_settings
from src.services.api_security.utils import hash_api_key
from src.services.api_security.api_key import validate_secure_key


settings = get_settings()
client = settings.get_mongo_client()
db = client.api_service
router = APIRouter()





@router.post("/generate-api-key")
async def generate_api_key(user_id: str, api_key_alias : str ,authorization: str = Depends(validate_secure_key)):
    """
    Generates a new API key for a given user.

    Args:
        api_key_alias (str): The alias for the API key.
        user_id (str): The user ID for which the API key is to be generated.
        authorization (str): The `Authorization` header containing the secure key.

    Returns:
        dict: The newly generated API key (plain-text).
    """
    new_key = secrets.token_hex(32)  
    hashed_key = hash_api_key(new_key)  

    db.api_keys.insert_one(
        {
            "user_id": user_id, 
            "api_key_alias" : api_key_alias ,
            "hashed_api_key": hashed_key, 
            "credits": int(settings.INIT_CREDIT)
        }
    )
    return {"api_key": new_key}


from fastapi import APIRouter, HTTPException, Header, Depends
from some_module import hash_api_key  # Import your hash function
# Ensure that `db` is imported or available in this module
# Also ensure that `validate_secure_key` is imported from your security module

router = APIRouter()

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
        authorization (str): The `Authorization` header containing the secure key.

    Returns:
        dict: A success message if credits were added successfully.
    """
    if not user_api_key:
        raise HTTPException(
            status_code=400, detail="User-Api-Key header is required."
        )

    if credits <= 0:
        raise HTTPException(
            status_code=400, detail="Credits must be a positive integer."
        )

    try:
        hashed_key = hash_api_key(user_api_key)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail="Failed to process API key hashing."
        ) from e

    try:
        result = db.api_keys.update_one(
            {"hashed_api_key": hashed_key},
            {"$inc": {"credits": credits}}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail="Database update operation failed."
        ) from e

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User API key not found")
    if result.modified_count == 0:
        raise HTTPException(
            status_code=500, detail="Credits could not be updated. Please try again later."
        )

    return {"message": "Credits added successfully"}

