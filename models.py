from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Query(BaseModel):
    question: str

class ChunkData(BaseModel):
    text: str
    source: str
    notion_url: str

class PageObject(BaseModel):
    id: str
    text: str = ""
    blocks: List[Dict[str, Any]] = []
    databases: List[Dict[str, Any]] = []

class DatabaseObject(BaseModel):
    id: str
    rows: List[Dict[str, Any]] = []

class RowData(BaseModel):
    id: str
    properties: Dict[str, Any] = {}

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, str]] = []