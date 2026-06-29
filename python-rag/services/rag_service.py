import re

from repository.vector_repository import VectorRepository
from services.prompt_service import PromptService
from services.ollama_service import OllamaService


class RagService:

    def __init__(self):

        self.repository = VectorRepository()

        self.prompt_service = PromptService()

        self.ollama = OllamaService()

    def ask(self, question):

        result = self.repository.search(question)

        if not result["documents"]:
            return {
                "answer": "I couldn't find this information in the uploaded documents.",
                "sources": []
            }

        direct_answer = self._extract_answer(question, result["documents"])

        if direct_answer:
            return {
                "answer": direct_answer,
                "sources": result["metadata"]
            }

        prompt = self.prompt_service.build_prompt(
            question,
            result["documents"]
        )

        answer = self.ollama.generate(prompt)

        return {
            "answer": answer,
            "sources": result["metadata"]
        }

    def _extract_answer(self, question, documents):
        question_terms = set(self.repository._important_terms(question))
        best_sentence = ""
        best_score = 0

        for document in documents:
            sentences = re.split(r"(?<=[.!?])\s+", document)

            for sentence in sentences:
                sentence = sentence.strip()

                if not sentence:
                    continue

                sentence_terms = set(self.repository._important_terms(sentence))
                score = len(question_terms.intersection(sentence_terms))

                if score > best_score:
                    best_sentence = sentence
                    best_score = score

        required_score = 1 if len(question_terms) <= 2 else 2

        if best_score >= required_score:
            return best_sentence

        return None
