import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

from .pipeline import WebsiteQASystem
from .response_format import answer_to_dict
from .web_ui import APP_HTML


qa_system = WebsiteQASystem()


class QARequestHandler(BaseHTTPRequestHandler):
    def _send_html(self, status: int, body: str) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _send_json(self, status: int, body: Dict[str, Any]) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw or "{}")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in {"/", "/index.html"}:
            self._send_html(200, APP_HTML)
            return
        if path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "documents": len(qa_system.documents),
                    "chunks": len(qa_system.chunks),
                },
            )
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_json()
            if path == "/reset":
                qa_system.reset()
                self._send_json(200, {"status": "reset"})
                return

            if path == "/ingest":
                documents = []
                for item in body.get("html_documents", []):
                    document = qa_system.ingest_html(
                        item.get("html", ""), item.get("source_url", "local")
                    )
                    documents.append(document.url)
                for url in body.get("urls", []):
                    document = qa_system.ingest_url(url)
                    documents.append(document.url)
                self._send_json(
                    200,
                    {
                        "ingested": documents,
                        "documents": len(qa_system.documents),
                        "chunks": len(qa_system.chunks),
                    },
                )
                return

            if path == "/ask":
                question = body.get("question", "")
                top_k = int(body.get("top_k", 5))
                if not question:
                    self._send_json(400, {"error": "question is required"})
                    return
                self._send_json(200, answer_to_dict(qa_system.ask(question, top_k=top_k)))
                return

            if path == "/ask-website":
                url = body.get("url", "")
                question = body.get("question", "")
                top_k = int(body.get("top_k", 6))
                max_pages = int(body.get("max_pages", 8))
                if not url:
                    self._send_json(400, {"error": "url is required"})
                    return
                if not question:
                    self._send_json(400, {"error": "question is required"})
                    return
                answer = qa_system.answer_website(
                    url=url,
                    question=question,
                    max_pages=max_pages,
                    top_k=top_k,
                )
                self._send_json(
                    200,
                    answer_to_dict(
                        answer,
                        indexed_documents=len(qa_system.documents),
                        indexed_chunks=len(qa_system.chunks),
                    ),
                )
                return

            self._send_json(404, {"error": "Not found"})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def main() -> None:
    parser = argparse.ArgumentParser(description="Dependency-free Website QA JSON API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = HTTPServer((args.host, args.port), QARequestHandler)
    print(f"Serving Website QA API at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
