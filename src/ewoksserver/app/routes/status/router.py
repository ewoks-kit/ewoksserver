from fastapi import APIRouter

from ...config import EwoksSettingsType
from . import models

router = APIRouter()


@router.get(
    "/status",
    summary="Get the server status",
    response_model=models.EwoksStatus,
    response_description="Server status",
    status_code=200,
)
def get_status(settings: EwoksSettingsType) -> models.EwoksStatus:
    return models.EwoksStatus(auth_enabled=settings.ewoks_auth.enabled)
