import re
from typing import Iterable, List

from .models import PageDocument, TextChunk


ARABIC_DIACRITICS = re.compile(r"[\u0617-\u061A\u064B-\u0652]")
TOKEN_PATTERN = re.compile(r"[a-z0-9]+|[\u0621-\u064A]+", re.IGNORECASE)

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "was",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
    "عن",
    "على",
    "في",
    "من",
    "ما",
    "ماذا",
    "متى",
    "اين",
    "إلى",
    "الى",
    "هو",
    "هي",
    "هذا",
    "هذه",
    "و",
}

TOKEN_CORRECTIONS = {
    "facultiy": "faculty",
    "departemts": "departments",
    "departmets": "departments",
    "ifromation": "information",
    "iformation": "information",
}

TOKEN_EXPANSIONS = {
    "اقسام": ["departments"],
    "كليه": ["faculty"],
    "جامعه": ["university"],
    "حاسب": ["computer"],
    "حاسبات": ["computer"],
    "كمبيوتر": ["computer"],
    "علوم": ["science"],
    "معلومات": ["information"],
    "تكنولوجيا": ["technology"],
    "تقنيه": ["technology"],
    "برامج": ["programs"],
    "برنامج": ["program"],
    "شبكات": ["networks"],
    "امن": ["security"],
    "ذكاء": ["intelligence"],
    "اصطناعي": ["artificial"],
    "بيانات": ["data"],
}


def normalize_arabic(text: str) -> str:
    text = ARABIC_DIACRITICS.sub("", text)
    replacements = {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ى": "ي",
        "ؤ": "و",
        "ئ": "ي",
        "ة": "ه",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def clean_text(text: str) -> str:
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    text = normalize_arabic(text.lower())
    tokens = TOKEN_PATTERN.findall(text)
    normalized = [_normalize_token(token) for token in tokens]
    output: List[str] = []
    for token in normalized:
        token = TOKEN_CORRECTIONS.get(token, token)
        if token in STOPWORDS or len(token) <= 1:
            continue
        output.append(token)
        output.extend(TOKEN_EXPANSIONS.get(token, []))
        if token.startswith("و") and len(token) > 3:
            without_waw = token[1:]
            output.append(without_waw)
            output.extend(TOKEN_EXPANSIONS.get(without_waw, []))
    return output


def _normalize_token(token: str) -> str:
    if token.isascii():
        return _normalize_english_token(token)
    return _normalize_arabic_token(token)


def _normalize_english_token(token: str) -> str:
    if not token.isascii():
        return token
    if len(token) > 5 and token.endswith("ing"):
        return token[:-3]
    if len(token) > 4 and token.endswith("s"):
        return token[:-1]
    return token


def _normalize_arabic_token(token: str) -> str:
    for prefix in ("وال", "بال", "كال", "فال", "لل", "ال"):
        if token.startswith(prefix) and len(token) > len(prefix) + 2:
            token = token[len(prefix) :]
            break
    for suffix in ("هما", "كما", "كم", "كن", "نا", "ها", "هم", "هن", "ه", "ك", "ي"):
        if token.endswith(suffix) and len(token) > len(suffix) + 3:
            token = token[: -len(suffix)]
            break
    return token


def split_sentences(text: str) -> List[str]:
    text = clean_text(text)
    pieces = re.split(r"(?<=[.!?؟])\s+|\n+", text)
    return [piece.strip() for piece in pieces if len(piece.strip()) > 1]


def _word_count(text: str) -> int:
    return len(text.split())


def chunk_document(
    document: PageDocument,
    max_words: int = 120,
    overlap_words: int = 25,
) -> List[TextChunk]:
    sentences = split_sentences(document.text)
    chunks: List[TextChunk] = []
    current: List[str] = []
    current_words = 0

    def flush() -> None:
        if not current:
            return
        text = "\n".join(current).strip()
        chunks.append(
            TextChunk(
                chunk_id=f"{len(chunks) + 1}",
                text=text,
                source_url=document.url,
                title=document.title,
                word_count=_word_count(text),
            )
        )

    for sentence in sentences:
        sentence_words = _word_count(sentence)
        if current and current_words + sentence_words > max_words:
            flush()
            overlap: List[str] = []
            overlap_count = 0
            for previous in reversed(current):
                words = _word_count(previous)
                if overlap_count + words > overlap_words:
                    break
                overlap.insert(0, previous)
                overlap_count += words
            current = overlap
            current_words = overlap_count

        current.append(sentence)
        current_words += sentence_words

    flush()
    for index, chunk in enumerate(chunks, start=1):
        chunk.chunk_id = f"{safe_source_id(document.url)}-{index}"
    return chunks


def chunk_documents(documents: Iterable[PageDocument]) -> List[TextChunk]:
    chunks: List[TextChunk] = []
    for document in documents:
        chunks.extend(chunk_document(document))
    return chunks


def safe_source_id(source: str) -> str:
    source = re.sub(r"[^a-zA-Z0-9]+", "-", source).strip("-").lower()
    return source[:40] or "source"
