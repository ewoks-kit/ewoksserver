from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi.security import OAuth2PasswordRequestForm

from ...config import EwoksSettingsType
from .models import Token
from .models import UnauthorizedHTTPException
from .utils import authenticate_user
from .utils import create_access_token

ANONYMOUS = "anonymous"


router = APIRouter(tags=["authentication"])


@router.post("/token", summary="Get an access token", response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    settings: EwoksSettingsType,
) -> Token:
    auth = settings.ewoks_auth
    if not auth.enabled:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Authentication is not enabled",
        )
    if not authenticate_user(auth, form_data.username, form_data.password):
        raise UnauthorizedHTTPException()
    return Token(
        access_token=create_access_token(auth, form_data.username),
        token_type="bearer",  # noqa: S106 - Ruff thinks this is a password while it is not.
    )
