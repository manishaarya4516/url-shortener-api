from pydantic import BaseModel, HttpUrl, field_validator
from datetime import datetime
from typing import Optional


class URLCreate(BaseModel):
    original_url: str
    custom_code: Optional[str] = None

    @field_validator("original_url")
    @classmethod
    def validate_url(cls, v):
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v

    @field_validator("custom_code")
    @classmethod
    def validate_custom_code(cls, v):
        if v is None:
            return v
        if len(v) < 3 or len(v) > 20:
            raise ValueError("Custom code must be between 3 and 20 characters")
        if not v.isalnum() and "-" not in v and "_" not in v:
            raise ValueError("Custom code can only contain letters, numbers, - and _")
        return v


class URLOut(BaseModel):
    id: int
    original_url: str
    short_code: str
    custom_code: Optional[str]
    short_url: str
    clicks: int
    created_at: datetime
    last_accessed_at: Optional[datetime]

    class Config:
        from_attributes = True
