import re


class VectorRepository:
    _chunks = []
    _stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "by", "did", "do", "does",
        "for", "from", "how", "in", "is", "it", "of", "on", "or", "the",
        "this", "to", "was", "what", "when", "where", "which", "who", "why",
    }

    def save_chunks(self, chunks: list[str], file_name: str) -> None:
        for index, chunk in enumerate(chunks):
            self.__class__._chunks.append(
                {
                    "file_name": file_name,
                    "chunk_index": index,
                    "text": chunk,
                }
            )

    def count(self) -> int:
        return len(self.__class__._chunks)

    def search(self, question: str, limit: int = 2) -> dict:
        query_terms = self._important_terms(question)

        if not query_terms:
            return {"documents": [], "metadata": []}

        scored_chunks = []

        for chunk in self.__class__._chunks:
            text_terms = set(self._important_terms(chunk["text"]))
            score = sum(1 for term in query_terms if term in text_terms)

            if score > 0:
                scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda item: item[0], reverse=True)
        matches = [chunk for _, chunk in scored_chunks[:limit]]

        return {
            "documents": [match["text"][:500] for match in matches],
            "metadata": [
                {
                    "file_name": match["file_name"],
                    "chunk_index": match["chunk_index"],
                }
                for match in matches
            ],
        }

    def _important_terms(self, text: str) -> list[str]:
        terms = re.findall(r"[a-zA-Z0-9]+", text.lower())
        return [
            term
            for term in terms
            if len(term) > 2 and term not in self._stop_words
        ]
