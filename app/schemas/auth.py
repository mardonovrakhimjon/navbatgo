from pydantic import BaseModel


class TokenResponse(BaseModel):
    """JWT access va refresh tokenlar javob sxemasi."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Access tokenni yangilash so'rovi sxemasi."""

    refresh_token: str
