from pydantic import BaseModel
from pydantic import Field


class EwoksStatus(BaseModel):
    auth_enabled: bool = Field(title="Whether authentication is enabled")
