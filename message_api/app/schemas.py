from datetime import datetime

from pydantic import BaseModel, Field


class MessageUpdate(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class MessageOut(BaseModel):
    id: int
    message: str
    updated_at: datetime


class HistoryItem(BaseModel):
    id: int
    message: str
    updated_at: datetime


class HistoryOut(BaseModel):
    items: list[HistoryItem]
