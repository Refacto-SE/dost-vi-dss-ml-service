"""
Authentication Guard
Similar to NestJS @UseGuards(AuthGuard)
"""

from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import secrets
from app.core.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


async def verify_auth_key(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
) -> str:
    """
    Guard to verify Bearer token authentication

    Args:
        credentials: Bearer token credentials from Authorization header

    Returns:
        str: Validated auth token

    Raises:
        HTTPException: If Bearer token is invalid or missing
    """
    # Check if Authorization header is present
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Authorization header is missing. Please provide Bearer token.",
        )

    # Check if scheme is Bearer
    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail=f"Invalid authentication scheme: '{credentials.scheme}'. Expected 'Bearer'.",
        )

    # Get the token from credentials
    token = credentials.credentials

    # Check if token is empty or whitespace
    if not token or not token.strip():
        raise HTTPException(
            status_code=401,
            detail="Bearer token is empty. Please provide a valid token.",
        )

    # Get the expected auth key from settings
    expected_key = getattr(settings, "ML_SERVICE_AUTH_KEY", None)

    # Check if server has auth key configured
    if not expected_key:
        raise HTTPException(
            status_code=500,
            detail="Server configuration error: ML_SERVICE_AUTH_KEY not configured",
        )

    # Use constant-time comparison to prevent timing attacks
    if not secrets.compare_digest(token, expected_key):
        raise HTTPException(
            status_code=403, detail="Invalid authentication credentials"
        )

    return token
