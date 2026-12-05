from sentence_transformers import CrossEncoder

from app.db.models import ChunkDB


class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model = CrossEncoder(model_name)

    def rerank(self, query: str, candidates: list[tuple[ChunkDB, float]], top_K: int = 3) -> list[tuple[ChunkDB, float]]:
        if not candidates:
            return []

        pairs = [
            (query, chunk.content)
            for chunk, _ in candidates
        ]

        scores = self.model.predict(pairs)

        reranked = [
            (chunk, float(score))
            for (chunk, _), score in zip(candidates, scores)
        ]

        reranked.sort(key=lambda item: item[1], reverse=True)

        return reranked[:top_K]
