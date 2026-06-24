from pathlib import Path
from typing import Iterable, List

from .answering import ExtractiveAnswerer
from .crawler import WebsiteCrawler
from .html_parser import document_from_html, fetch_url
from .models import PageDocument, QuestionAnswer, TextChunk
from .preprocessing import chunk_documents
from .retrieval import BM25Retriever


class WebsiteQASystem:
    def __init__(self) -> None:
        self.documents: List[PageDocument] = []
        self.chunks: List[TextChunk] = []
        self.retriever = BM25Retriever()
        self.answerer = ExtractiveAnswerer()
        self.crawler = WebsiteCrawler()

    def reset(self) -> None:
        self.documents = []
        self.chunks = []
        self.retriever.fit([])

    def ingest_html(self, html: str, source_url: str = "local") -> PageDocument:
        document = document_from_html(html, source_url)
        self.documents.append(document)
        self._rebuild_index()
        return document

    def ingest_file(self, path: str) -> PageDocument:
        file_path = Path(path)
        html = file_path.read_text(encoding="utf-8")
        return self.ingest_html(html, source_url=str(file_path))

    def ingest_url(self, url: str) -> PageDocument:
        html = fetch_url(url)
        return self.ingest_html(html, source_url=url)

    def ingest_urls(self, urls: Iterable[str]) -> List[PageDocument]:
        return [self.ingest_url(url) for url in urls]

    def crawl_website(
        self, url: str, question: str = "", max_pages: int = 8
    ) -> List[PageDocument]:
        documents = self.crawler.crawl(url, question=question, max_pages=max_pages)
        self.documents.extend(documents)
        self._rebuild_index()
        return documents

    def answer_website(
        self, url: str, question: str, max_pages: int = 8, top_k: int = 6
    ) -> QuestionAnswer:
        self.reset()
        self.crawl_website(url, question=question, max_pages=max_pages)
        return self.ask(question, top_k=top_k)

    def ask(self, question: str, top_k: int = 5) -> QuestionAnswer:
        results = self.retriever.search(question, top_k=top_k)
        return self.answerer.answer(question, results)

    def _rebuild_index(self) -> None:
        self.chunks = chunk_documents(self.documents)
        self.retriever.fit(self.chunks)
