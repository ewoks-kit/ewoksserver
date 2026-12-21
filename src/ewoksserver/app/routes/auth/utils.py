import logging
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from ...config import EwoksSettingsType
from ...models import EwoksAuthSettings
from .. import BACKEND_PREFIX
from .models import UnauthorizedHTTPException
from .models import User

logger = logging.getLogger(__name__)

_password_hash = PasswordHash.recommended()

_DUMMY_HASH = _password_hash.hash("dummy")

ANONYMOUS = "anonymous"

# auto_error=False so that disabled authentication does not require a token.
# tokenUrl is the non-versioned path: it always points to the latest version.
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{BACKEND_PREFIX}/token", auto_error=False
)


def authenticate_user(auth: EwoksAuthSettings, username: str, password: str) -> bool:
    hashed = auth.users.get(username)
    if hashed is None:
        # Do a dummy check to protect against user enumeration through timing.
        _password_hash.verify(password, _DUMMY_HASH)
        return False
    return _password_hash.verify(password, hashed)


def create_access_token(auth: EwoksAuthSettings, username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=auth.token_expire_minutes)
    return jwt.encode(
        {"sub": username, "exp": expire}, auth.secret_key, algorithm=auth.algorithm
    )


def get_current_user(
    settings: EwoksSettingsType,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> User:
    auth = settings.ewoks_auth
    if not auth.enabled:
        return User(username=ANONYMOUS)

    if token is None:
        raise UnauthorizedHTTPException()
    try:
        payload = jwt.decode(token, auth.secret_key, algorithms=[auth.algorithm])
    except jwt.InvalidTokenError:
        raise UnauthorizedHTTPException()
    username = payload.get("sub")
    if username not in auth.users:
        raise UnauthorizedHTTPException()
    return User(username=username)
