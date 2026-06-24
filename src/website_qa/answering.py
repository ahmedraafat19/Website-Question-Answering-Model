from typing import List

from .models import QuestionAnswer, RetrievalResult
from .preprocessing import split_sentences, tokenize


class ExtractiveAnswerer:
    """Selects the most relevant sentence from retrieved website chunks."""

    def answer(
        self,
        question: str,
        results: List[RetrievalResult],
        max_sentences: int = 2,
    ) -> QuestionAnswer:
        if not results:
            return QuestionAnswer(
                question=question,
                answer="I could not find an answer in the indexed website content.",
                confidence=0.0,
                sources=[],
            )

        query_terms = set(tokenize(question))
        list_answer = self._answer_list_question(question, results, query_terms)
        if list_answer:
            return QuestionAnswer(
                question=question,
                answer=list_answer,
                confidence=0.72,
                sources=results,
            )

        candidates = []
        for result in results:
            answer_text = self._preferred_answer_text(result.chunk.text)
            if not answer_text:
                continue
            for sentence in split_sentences(answer_text):
                sentence_terms = set(tokenize(sentence))
                if len(sentence_terms) < 4:
                    continue
                overlap = len(query_terms & sentence_terms)
                if overlap == 0:
                    continue
                if self._looks_like_repeated_question(sentence, sentence_terms, query_terms):
                    continue
                candidates.append((sentence, sentence_terms, result))

        if not candidates:
            top = results[0]
            return QuestionAnswer(
                question=question,
                answer=top.chunk.text,
                confidence=round(min(top.score / 8, 0.45), 2),
                sources=results,
            )

        term_document_frequency = {}
        for _, sentence_terms, _ in candidates:
            for term in query_terms & sentence_terms:
                term_document_frequency[term] = term_document_frequency.get(term, 0) + 1

        scored_candidates = []
        for sentence, sentence_terms, result in candidates:
            matched_terms = query_terms & sentence_terms
            rare_term_score = sum(
                1 / term_document_frequency.get(term, 1) for term in matched_terms
            )
            density = len(matched_terms) / max(len(sentence_terms), 1)
            score = rare_term_score + density + (0.08 * result.score)
            scored_candidates.append((score, sentence, result))

        scored_candidates.sort(key=lambda item: item[0], reverse=True)
        selected = []
        used_sentences = set()
        for _, sentence, _ in scored_candidates:
            normalized = sentence.lower()
            if normalized in used_sentences:
                continue
            selected.append(sentence)
            used_sentences.add(normalized)
            if len(selected) == max_sentences:
                break

        top_score = scored_candidates[0][0]
        confidence = min(0.95, top_score / (top_score + 3.5))
        return QuestionAnswer(
            question=question,
            answer=" ".join(selected),
            confidence=round(confidence, 2),
            sources=results,
        )

    def _preferred_answer_text(self, text: str) -> str:
        for marker in ("الإجابــة", "الإجابة"):
            index = text.find(marker)
            if index >= 0:
                return text[index + len(marker) :]
        if "السؤال" in text:
            return ""
        return text

    def _answer_list_question(
        self,
        question: str,
        results: List[RetrievalResult],
        query_terms: set,
    ) -> str:
        list_cues = {
            "department",
            "departments",
            "faculty",
            "faculties",
            "program",
            "programs",
            "course",
            "courses",
            "major",
            "majors",
            "اقسام",
            "كليه",
            "برامج",
            "تخصصات",
        }
        if not (query_terms & list_cues):
            return ""

        for result in results[:8]:
            lines = [line.strip(" -*\t") for line in result.chunk.text.splitlines()]
            lines = [line for line in lines if line]
            start_indexes = [
                index
                for index, line in enumerate(lines)
                if set(tokenize(line)) & (query_terms | list_cues)
            ]
            for start in start_indexes:
                items: List[str] = []
                for line in lines[start + 1 : start + 12]:
                    if self._is_navigation_line(line):
                        if items:
                            break
                        continue
                    terms = set(tokenize(line))
                    if not terms:
                        continue
                    if self._looks_like_list_item(line, terms, query_terms):
                        if line not in items:
                            items.append(line)
                    elif items and len(line.split()) <= 3:
                        break

                if len(items) >= 2:
                    return "\n".join(f"- {item}" for item in items[:8])

        return ""

    def _looks_like_list_item(self, line: str, terms: set, query_terms: set) -> bool:
        lower = line.lower()
        if any(keyword in lower for keyword in ("program", "department", "faculty")):
            return True
        if "(" in line and ")" in line and len(line.split()) <= 10:
            return True
        if len(terms & query_terms) >= 2 and len(line.split()) <= 14:
            return True
        return False

    def _is_navigation_line(self, line: str) -> bool:
        normalized = line.strip().lower()
        navigation = {
            "about school",
            "departments",
            "members",
            "research labs",
            "bylaws",
            "student activites",
            "student activities",
            "read more",
            "home",
            "contact us",
            "academics",
            "admissions",
        }
        return normalized in navigation

    def _looks_like_repeated_question(
        self, sentence: str, sentence_terms: set, query_terms: set
    ) -> bool:
        stripped = sentence.strip()
        if stripped.endswith(("?", "؟")):
            return True
        if stripped.startswith(("هل ", "وهل ", "فهل ")):
            return True
        return False
