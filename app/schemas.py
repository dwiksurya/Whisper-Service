from pydantic import BaseModel
from typing import List, Optional


class Segment(BaseModel):
    t0: Optional[int] = None
    t1: Optional[int] = None
    text: str


class TranscribeResponse(BaseModel):
    text: str
    language: Optional[str] = None
    duration_ms: Optional[float] = None
    segments: List[Segment] = []


class TranscribeUrlRequest(BaseModel):
    url: str
