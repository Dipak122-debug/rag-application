from chromadb.utils import embedding_functions


class EmbeddingService:

    def __init__(self):

        self.embedding_function = (
            embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )

    def get_embedding_function(self):
        return self.embedding_function