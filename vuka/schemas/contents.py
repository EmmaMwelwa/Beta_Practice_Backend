from datetime import datetime as datetime_type
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, HttpUrl



class ContentBase(BaseModel):
    external_media_url: HttpUrl
    source_platform: str
    media_description: str = Field(..., min_length=1, max_length=2000)
    datetime: datetime_type


class ContentCreate(ContentBase):
    pass


class ContentUpdate(BaseModel):
    external_media_url: Optional[HttpUrl] = None
    source_platform: Optional[str] = None
    media_description: Optional[str] = Field(None, min_length=1, max_length=2000)
    datetime: Optional[datetime_type] = None


class ContentResponse(ContentBase):
    content_id: int

    model_config = ConfigDict(from_attributes=True)


















