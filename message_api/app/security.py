import hashlib
import hmac
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

try:
    from app.config import Settings, get_settings
except ModuleNotFoundError:
    from config import Settings, get_settings


def _token_matches(token: str, digest: str) -> bool:
    # Backward compatibility:
    # - preferred: plaintext token in header, hashed then compared
    # - supported: already-digested token in header (exact digest compare)
    if hmac.compare_digest(token, digest):
        return True
    computed = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return hmac.compare_digest(computed, digest)


def require_token(
    x_api_token: Annotated[str | None, Header(alias="X-API-Token")] = None,
    settings: Settings = Depends(get_settings),
) -> str:
    if not x_api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Token header",
        )

    if not _token_matches(x_api_token, settings.token_digest):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    return x_api_token
