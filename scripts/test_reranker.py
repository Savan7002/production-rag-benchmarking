import asyncio

from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.keyword_retriever import KeywordRetriever
from app.retrieval.reranker import CrossEncoderReranker


async def main():
    query = "What kinds of products can the Flutter plugin sell?"

    embedder = SentenceTransformerEmbeder()

    query_embeddings = embedder.embed_text(query)

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(dense_retriever=dense, keyword_retriever=keyword)

        candidates = await hybrid.search(query=query, query_embedding=query_embeddings, top_k=5)

    print("BEFORE RERANKING")
    print("-" * 40)

    for chunk, score in candidates:
        print(
            f"Chunk {chunk.chunk_index} | "
            f"RRF: {score:.6f}"
        )
        print(chunk.content)
        print()

    reranker = CrossEncoderReranker()

    reranked = reranker.rerank(query=query, candidates=candidates, top_K=3)

    print("\nAFTER RERANKING")
    print("-" * 40)

    for chunk, score in reranked:
        print(
            f"Chunk {chunk.chunk_index} | "
            f"Score: {score:.4f}"
        )
        print(chunk.content)
        print()


asyncio.run(main())
