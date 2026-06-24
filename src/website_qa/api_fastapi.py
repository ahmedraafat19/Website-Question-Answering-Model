from typing import List, Optional

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import HTMLResponse
    from pydantic import BaseModel
except ImportError as exc:  # pragma: no cover
    raise RuntimeError(
        "FastAPI dependencies are missing. Install them with: "
        "python3 -m pip install -r requirements.txt"
    ) from exc

from .pipeline import WebsiteQASystem
from .response_format import answer_to_dict
from .web_ui import APP_HTML


app = FastAPI(
    title="Website QA Model API",
    description="Scrape website content, retrieve relevant chunks, and answer questions.",
    version="1.0.0",
)
qa_system = WebsiteQASystem()


class HtmlDocument(BaseModel):
    html: str
    source_url: str = "local"


class IngestRequest(BaseModel):
    urls: List[str] = []
    html_documents: List[HtmlDocument] = []


class AskRequest(BaseModel):
    question: str
    top_k: Optional[int] = 5


class AskWebsiteRequest(BaseModel):
    url: str
    question: str
    max_pages: Optional[int] = 8
    top_k: Optional[int] = 6


@app.get("/", response_class=HTMLResponse)
def home():
    return APP_HTML


@app.get("/health")
def health():
    return {
        "status": "ok",
        "documents": len(qa_system.documents),
        "chunks": len(qa_system.chunks),
    }


@app.post("/reset")
def reset():
    qa_system.reset()
    return {"status": "reset"}


@app.post("/ingest")
def ingest(request: IngestRequest):
    if not request.urls and not request.html_documents:
        raise HTTPException(status_code=400, detail="Provide urls or html_documents.")

    ingested = []
    for html_document in request.html_documents:
        document = qa_system.ingest_html(
            html_document.html, source_url=html_document.source_url
        )
        ingested.append(document.url)
    for url in request.urls:
        document = qa_system.ingest_url(url)
        ingested.append(document.url)

    return {
        "ingested": ingested,
        "documents": len(qa_system.documents),
        "chunks": len(qa_system.chunks),
    }


@app.post("/ask")
def ask(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question is required")

    answer = qa_system.ask(request.question, top_k=request.top_k or 5)
    return answer_to_dict(answer)


@app.post("/ask-website")
def ask_website(request: AskWebsiteRequest):
    if not request.url.strip():
        raise HTTPException(status_code=400, detail="url is required")
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="question is required")

    answer = qa_system.answer_website(
        url=request.url,
        question=request.question,
        max_pages=request.max_pages or 8,
        top_k=request.top_k or 6,
    )
    return answer_to_dict(
        answer,
        indexed_documents=len(qa_system.documents),
        indexed_chunks=len(qa_system.chunks),
    )
