from langchain_ollama import OllamaLLM
from config.settings import OLLAMA_MODEL, OLLAMA_NUM_PREDICT


class OllamaService:

    def __init__(self):

        self.llm = OllamaLLM(
            model=OLLAMA_MODEL,
            num_predict=OLLAMA_NUM_PREDICT,
            num_ctx=1024,
            temperature=0
        )

    def generate(self, prompt):

        return self.llm.invoke(prompt)
