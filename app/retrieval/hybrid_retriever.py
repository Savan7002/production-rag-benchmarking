from app.db.models import ChunkDB
from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.keyword_retriever import KeywordRetriever


class HybridRetriever:
    def __init__(self, dense_retriever: DenseRetriever, keyword_retriever: KeywordRetriever, rrf_k: int = 60):
        self.dense_retriever = dense_retriever
        self.keyword_retriever = keyword_retriever
        self.rrf_k = rrf_k

    async def search(self, query: str, query_embedding: list[float], top_k: int = 5) -> list[tuple[ChunkDB, float]]:
        dense_results = await self.dense_retriever.search(query_embedding, top_k)
        keyword_results = await self.keyword_retriever.search(query, top_k)

        scores: dict[str, float] = {}
        chunks: dict[str, ChunkDB] = {}

        for rank, (chunk, _) in enumerate(
                dense_results,
                start=1,
        ):
            scores[chunk.id] = scores.get(chunk.id, 0.0) + (
                    1.0 / (self.rrf_k + rank)
            )
            chunks[chunk.id] = chunk

        for rank, (chunk, _) in enumerate(keyword_results, start=1):
            scores[chunk.id] = scores.get(chunk.id, 0.0) + (1.0 / (self.rrf_k + rank))
            chunks[chunk.id] = chunk

        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)

        return [
            (
                chunks[chunk_id],
                score,
            )
            for chunk_id, score in ranked[:top_k]
        ]
