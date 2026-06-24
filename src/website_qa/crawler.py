import heapq
from typing import Dict, Iterable, List, Optional, Set
from urllib.parse import urldefrag, urljoin, urlparse

from .html_parser import document_from_html, fetch_url
from .models import PageDocument
from .preprocessing import tokenize


SKIP_EXTENSIONS = (
    ".7z",
    ".avi",
    ".doc",
    ".docx",
    ".gif",
    ".jpeg",
    ".jpg",
    ".mp3",
    ".mp4",
    ".pdf",
    ".png",
    ".ppt",
    ".pptx",
    ".rar",
    ".svg",
    ".xls",
    ".xlsx",
    ".zip",
)

LINK_HINTS = {
    "academic",
    "academics",
    "college",
    "colleges",
    "department",
    "departments",
    "faculty",
    "faculties",
    "program",
    "programs",
    "school",
    "schools",
    "csit",
    "computer",
    "science",
    "information",
    "technology",
    "article",
    "articles",
    "fatwa",
    "fatwas",
    "question",
    "questions",
    "answer",
    "answers",
    "فتوى",
    "فتاوى",
    "سؤال",
    "جواب",
    "استشارة",
    "مقال",
}


class WebsiteCrawler:
    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout

    def crawl(
        self,
        start_url: str,
        question: str = "",
        max_pages: int = 8,
        extra_candidates: Optional[Iterable[str]] = None,
    ) -> List[PageDocument]:
        start_url = canonicalize_url(start_url)
        allowed_host = urlparse(start_url).netloc.lower()
        seen: Set[str] = set()
        queued: Set[str] = set()
        queue = []
        push_candidate(queue, queued, start_url, 100.0)
        documents: List[PageDocument] = []
        candidate_scores: Dict[str, float] = {}

        if extra_candidates:
            for candidate in extra_candidates:
                normalized = normalize_link(start_url, candidate, allowed_host)
                if normalized:
                    push_candidate(
                        queue,
                        queued,
                        normalized,
                        score_link(normalized, question),
                    )

        while queue and len(documents) < max_pages:
            _, _, url = heapq.heappop(queue)
            queued.discard(url)
            if url in seen:
                continue
            seen.add(url)

            try:
                html = fetch_url(url, timeout=self.timeout)
                document = document_from_html(html, url)
            except Exception:
                continue

            if document.text.strip():
                documents.append(document)

            links = []
            for link in document.links:
                normalized = normalize_link(url, link, allowed_host)
                if normalized and normalized not in seen:
                    links.append(
                        (
                            normalized,
                            document.link_context.get(link, "")
                            or document.link_context.get(normalized, ""),
                        )
                    )

            ranked_links = rank_links(links, question)
            for link, link_score in ranked_links:
                candidate_scores[link] = max(candidate_scores.get(link, 0.0), link_score)

            for link, link_score in ranked_links[:20]:
                if link not in seen:
                    push_candidate(
                        queue,
                        queued,
                        link,
                        candidate_scores.get(link, link_score),
                    )

            if not queue and candidate_scores:
                for link, _ in sorted(
                    candidate_scores.items(), key=lambda item: item[1], reverse=True
                ):
                    if link not in seen:
                        push_candidate(
                            queue,
                            queued,
                            link,
                            candidate_scores.get(link, score_link(link, question)),
                        )
                        break

        return documents


def canonicalize_url(url: str) -> str:
    url = url.strip()
    if not url:
        return url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    url, _ = urldefrag(url)
    return url.rstrip("/")


def normalize_link(base_url: str, link: str, allowed_host: str) -> Optional[str]:
    if not link:
        return None
    absolute = urljoin(base_url, link)
    absolute, _ = urldefrag(absolute)
    parsed = urlparse(absolute)
    if parsed.scheme not in {"http", "https"}:
        return None
    if parsed.netloc.lower() != allowed_host:
        return None
    if parsed.path.lower().endswith(SKIP_EXTENSIONS):
        return None
    return parsed._replace(query="").geturl().rstrip("/") or absolute


def rank_links(links: Iterable[str], question: str) -> List[tuple]:
    scored: Dict[str, float] = {}
    for item in links:
        if isinstance(item, tuple):
            link, context = item
        else:
            link, context = item, ""
        scored[link] = max(scored.get(link, 0.0), score_link(link, question, context))
    return sorted(scored.items(), key=lambda item: item[1], reverse=True)


def score_link(link: str, question: str, context: str = "") -> float:
    parsed = urlparse(link)
    path_text = parsed.path.replace("-", " ").replace("_", " ")
    path_terms = set(tokenize(f"{path_text} {context}"))
    query_terms = set(tokenize(question))

    score = 0.0
    score += 5.0 * len(path_terms & query_terms)
    score += 1.5 * len(path_terms & LINK_HINTS)
    if context:
        score += min(len(set(tokenize(context)) & query_terms), 5) * 3.0
    path = parsed.path.lower()
    if any(hint in path for hint in ("department", "faculty", "facult", "program")):
        score += 3.0
    if any(hint in path for hint in ("csit", "computer", "information-technology")):
        score += 3.0
    return score


def push_candidate(queue: list, queued: Set[str], url: str, score: float) -> None:
    if url in queued:
        return
    queued.add(url)
    heapq.heappush(queue, (-score, len(queued), url))
