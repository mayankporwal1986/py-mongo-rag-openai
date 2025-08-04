from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class SearchRequest(BaseModel):
    query: str
    documentIds: Optional[List[str]] = None
    fileTypes: Optional[List[str]] = None
    limit: Optional[int] = 5

class SearchSource(BaseModel):
    documentId: str
    fileName: str
    content: str
    chunkIndex: int
    relevanceScore: float
    metadata: Dict[str, Any]

class SearchResponse(BaseModel):
    query: str
    answer: str
    sources: List[SearchSource]
    processingTime: str
    tokensUsed: Dict[str, int]