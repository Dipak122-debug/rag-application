from langchain_text_splitters import RecursiveCharacterTextSplitter


class ChunkService:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def create_chunks(self, text: str) -> list[str]:
        if not text:
            return []

        return self.text_splitter.split_text(text)

    def split(self, text: str) -> list[str]:
        return self.create_chunks(text)
