from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class PageDocument:
    url: str
    title: str
    text: str
    links: List[str] = field(default_factory=list)
    link_context: Dict[str, str] = field(default_factory=dict)


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    source_url: str
    title: str = ""
    heading: str = ""
    word_count: int = 0


@dataclass
class RetrievalResult:
    chunk: TextChunk
    score: float


@dataclass
class QuestionAnswer:
    question: str
    answer: str
    confidence: float
    sources: List[RetrievalResult]
