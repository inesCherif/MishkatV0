from pydantic import BaseModel
from typing import List, Optional

class HadithResult(BaseModel):
    id: str
    collection: str
    number: str
    arabic: str
    english: str
    score: Optional[float] = None

class SearchResponse(BaseModel):
    query: str
    total_results: int
    time_taken_ms: float
    results: List[HadithResult]
