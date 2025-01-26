import bcrypt
def hash_api_key(api_key: str) -> str:
    """
    Hashes an API key using bcrypt.

    Args:
        api_key (str): The plain-text API key.

    Returns:
        str: The hashed API key.
    """
    return bcrypt.hashpw(api_key.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_hashed_key(api_key: str, hashed_key: str) -> bool:
    """
    Verifies if a plain-text API key matches the hashed key.

    Args:
        api_key (str): The plain-text API key.
        hashed_key (str): The hashed API key.

    Returns:
        bool: True if the API key matches the hash, False otherwise.
    """
    return bcrypt.checkpw(api_key.encode('utf-8'), hashed_key.encode('utf-8'))
