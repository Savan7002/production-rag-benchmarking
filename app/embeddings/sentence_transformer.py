from sentence_transformers import SentenceTransformer

from app.embeddings.base import BaseEmbeder


class SentenceTransformerEmbeder(BaseEmbeder):
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_text(self, text: str) -> list[float]:
        embeddings = self.model.encode(text, normalize_embeddings=True)

        return embeddings.tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts, normalize_embeddings=True)

        return embeddings.tolist()
