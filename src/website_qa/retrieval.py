import math
from collections import Counter
from typing import Dict, List

from .models import RetrievalResult, TextChunk
from .preprocessing import tokenize


class BM25Retriever:
    """BM25 keyword retriever used before answer extraction."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.chunks: List[TextChunk] = []
        self.doc_tokens: List[List[str]] = []
        self.term_frequencies: List[Counter] = []
        self.document_frequencies: Counter = Counter()
        self.idf: Dict[str, float] = {}
        self.avg_doc_length = 0.0

    def fit(self, chunks: List[TextChunk]) -> None:
        self.chunks = chunks
        self.doc_tokens = [
            tokenize(f"{chunk.title} {chunk.heading} {chunk.text}") for chunk in chunks
        ]
        self.term_frequencies = [Counter(tokens) for tokens in self.doc_tokens]
        self.document_frequencies = Counter()
        for tokens in self.doc_tokens:
            self.document_frequencies.update(set(tokens))

        doc_count = len(self.doc_tokens)
        total_length = sum(len(tokens) for tokens in self.doc_tokens)
        self.avg_doc_length = total_length / doc_count if doc_count else 0.0

        self.idf = {}
        for term, freq in self.document_frequencies.items():
            self.idf[term] = math.log(1 + (doc_count - freq + 0.5) / (freq + 0.5))

    def search(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        if not self.chunks:
            return []

        query_terms = tokenize(query)
        if not query_terms:
            return []

        scored = []
        for index, tokens in enumerate(self.doc_tokens):
            score = self._score_document(query_terms, index, len(tokens))
            if score > 0:
                scored.append(RetrievalResult(chunk=self.chunks[index], score=score))

        scored.sort(key=lambda result: result.score, reverse=True)
        return scored[:top_k]

    def _score_document(self, query_terms: List[str], index: int, doc_length: int) -> float:
        if self.avg_doc_length == 0:
            return 0.0

        score = 0.0
        frequencies = self.term_frequencies[index]
        for term in query_terms:
            if term not in frequencies:
                continue
            term_frequency = frequencies[term]
            numerator = term_frequency * (self.k1 + 1)
            denominator = term_frequency + self.k1 * (
                1 - self.b + self.b * doc_length / self.avg_doc_length
            )
            score += self.idf.get(term, 0.0) * numerator / denominator
        return score

