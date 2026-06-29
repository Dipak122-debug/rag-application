class PromptService:

    @staticmethod
    def build_prompt(question, documents):

        context = "\n\n".join(documents)

        prompt = f"""Answer the question using ONLY the context.
If the answer is not explicitly present, say exactly:
I couldn't find this information in the uploaded documents.

Keep the answer short. Do not add outside knowledge.

Context:
{context}

Question:
{question}

Answer:"""

        return prompt
