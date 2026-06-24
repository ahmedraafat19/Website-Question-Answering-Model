from typing import Any, Dict

from .preprocessing import tokenize


def answer_to_dict(answer, indexed_documents=None, indexed_chunks=None) -> Dict[str, Any]:
    response = {
        "question": answer.question,
        "answer": answer.answer,
        "confidence": answer.confidence,
        "sources": [
            {
                "source_url": result.chunk.source_url,
                "title": result.chunk.title,
                "chunk_id": result.chunk.chunk_id,
                "score": round(result.score, 4),
                "preview": relevant_preview(result.chunk.text, answer.question),
            }
            for result in answer.sources
        ],
    }
    if indexed_documents is not None:
        response["indexed_documents"] = indexed_documents
    if indexed_chunks is not None:
        response["indexed_chunks"] = indexed_chunks
    return response


def relevant_preview(text: str, question: str, max_chars: int = 360) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return ""

    query_terms = set(tokenize(question))
    if {"department", "departments"} & query_terms:
        for index, line in enumerate(lines):
            line_terms = set(tokenize(line))
            if {"department", "departments"} & line_terms:
                preview = "\n".join(lines[index : index + 7])
                if len(preview) <= max_chars:
                    return preview
                return preview[: max_chars - 3].rstrip() + "..."

    best_index = 0
    best_score = -1.0
    for index in range(len(lines)):
        window = " ".join(lines[index : index + 6])
        terms = set(tokenize(window))
        score = len(query_terms & terms)
        if "department" in terms or "departments" in terms:
            score += 1.5
        if "program" in terms or "programs" in terms:
            score += 1.0
        if score > best_score:
            best_index = index
            best_score = score

    preview = "\n".join(lines[best_index : best_index + 6])
    if len(preview) <= max_chars:
        return preview
    return preview[: max_chars - 3].rstrip() + "..."
