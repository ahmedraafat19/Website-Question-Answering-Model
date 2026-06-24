import re
from html.parser import HTMLParser
from typing import Dict, List, Optional
from urllib.parse import quote, urljoin, urlparse, urlunparse
from urllib.request import Request, urlopen

from .models import PageDocument


class WebsiteTextParser(HTMLParser):
    """Small dependency-free HTML parser for extracting meaningful page text."""

    BLOCK_TAGS = {
        "address",
        "article",
        "br",
        "dd",
        "div",
        "dt",
        "figcaption",
        "footer",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "header",
        "li",
        "main",
        "p",
        "section",
        "td",
        "th",
        "tr",
    }
    TEXT_TAGS = {"title", "h1", "h2", "h3", "h4", "h5", "h6", "p", "li"}
    HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
    SKIP_TAGS = {
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "canvas",
        "select",
        "option",
    }
    TEXT_SKIP_TAGS = {"aside", "footer", "header", "nav"}

    def __init__(self, base_url: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.title = ""
        self.links: List[str] = []
        self.link_context: Dict[str, str] = {}
        self.parts: List[str] = []
        self._active_tag: Optional[str] = None
        self._buffer: List[str] = []
        self._active_link: Optional[str] = None
        self._link_buffer: List[str] = []
        self._skip_depth = 0
        self._text_skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
            return

        if tag in self.TEXT_SKIP_TAGS:
            self._text_skip_depth += 1

        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                absolute = urljoin(self.base_url, href)
                self.links.append(absolute)
                self._active_link = absolute
                self._link_buffer = []

        if (
            self._skip_depth == 0
            and self._text_skip_depth == 0
            and tag == "title"
            and self._active_tag is None
        ):
            self._active_tag = tag
            self._buffer = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
            return

        if tag in self.TEXT_SKIP_TAGS and self._text_skip_depth:
            self._text_skip_depth -= 1
            return

        if tag == "a" and self._active_link:
            text = clean_whitespace(" ".join(self._link_buffer))
            if text:
                existing = self.link_context.get(self._active_link, "")
                self.link_context[self._active_link] = clean_whitespace(
                    f"{existing} {text}"
                )
            self._active_link = None
            self._link_buffer = []
            return

        if tag == self._active_tag:
            text = clean_whitespace(" ".join(self._buffer))
            if text:
                self.title = text
            self._active_tag = None
            self._buffer = []
            return

        if self._skip_depth == 0 and self._text_skip_depth == 0 and tag in self.BLOCK_TAGS:
            self._append_break()

    def handle_data(self, data: str) -> None:
        if self._skip_depth or self._text_skip_depth:
            return

        if self._active_link:
            self._link_buffer.append(data)

        if self._active_tag:
            self._buffer.append(data)
            return

        text = clean_whitespace(data)
        if text:
            self.parts.append(text)

    def _append_break(self) -> None:
        if self.parts and self.parts[-1] != "\n":
            self.parts.append("\n")


def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def document_from_html(html: str, url: str = "local") -> PageDocument:
    parser = WebsiteTextParser(base_url=url)
    parser.feed(html)
    text = clean_extracted_text(parser.parts)
    return PageDocument(
        url=url,
        title=parser.title or url,
        text=text,
        links=parser.links,
        link_context=parser.link_context,
    )


def fetch_url(url: str, timeout: int = 15) -> str:
    request_url = iri_to_uri(url)
    request = Request(
        request_url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (compatible; WebsiteQAStudentProject/1.0; "
                "+https://example.edu/student-project)"
            )
        },
    )
    with urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(content_type, errors="replace")


def iri_to_uri(url: str) -> str:
    parsed = urlparse(url)
    path = quote(parsed.path, safe="/:%")
    query = quote(parsed.query, safe="=&?/:+,%")
    return urlunparse(
        (
            parsed.scheme,
            parsed.netloc.encode("idna").decode("ascii"),
            path,
            parsed.params,
            query,
            parsed.fragment,
        )
    )


def clean_extracted_text(parts: List[str]) -> str:
    lines: List[str] = []
    current: List[str] = []
    for part in parts:
        if part == "\n":
            if current:
                lines.append(clean_whitespace(" ".join(current)))
                current = []
            continue
        current.append(part)
    if current:
        lines.append(clean_whitespace(" ".join(current)))

    cleaned: List[str] = []
    previous = ""
    for line in lines:
        if not line or line == previous:
            continue
        cleaned.append(line)
        previous = line
    return "\n".join(cleaned)
