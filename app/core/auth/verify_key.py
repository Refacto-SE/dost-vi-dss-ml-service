from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader
import secrets
import os

# Load .env file only when running locally (not in Docker)
# Docker uses --env-file which loads vars directly into container environment
if os.getenv("DOCKER_CONTAINER") != "true":
    from dotenv import load_dotenv

    load_dotenv()

AUTH_KEY = os.getenv("ML_SERVICE_AUTH_KEY", "itlog")
if not AUTH_KEY:
    raise ValueError("ML_SERVICE_AUTH_KEY environment variable is not set")

auth_key_header = APIKeyHeader(name="Authorization", auto_error=True)


async def verify_auth_key(auth_key: str = Security(auth_key_header)) -> str:
    """Verify key from Authorization header"""
    print(AUTH_KEY)
    if not auth_key or not secrets.compare_digest(auth_key, AUTH_KEY):
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid API Key")
    return auth_key
