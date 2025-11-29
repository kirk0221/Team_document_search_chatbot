from dataclasses import dataclass
from typing import List, Tuple, Optional
import html

@dataclass
class ChatMessage:
    question: str
    answer: str
    sources: List[str]
    timestamp: Optional[str] = None
    
    def __post_init__(self):
        # HTML escape 처리
        self.question = html.escape(str(self.question))
        self.answer = html.escape(str(self.answer))
        self.sources = [html.escape(str(source)) for source in self.sources]
    
    @property
    def sources_text(self) -> str:
        return ", ".join(self.sources) if self.sources else "출처 없음"

@dataclass
class APIResponse:
    answer: str
    sources: List[str]
    
    @classmethod
    def from_dict(cls, data: dict) -> 'APIResponse':
        return cls(
            answer=data.get("answer", ""),
            sources=data.get("sources", [])
        )