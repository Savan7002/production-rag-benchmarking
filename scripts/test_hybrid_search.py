import asyncio

from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import (
    SentenceTransformerEmbeder,
)
from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.keyword_retriever import KeywordRetriever


async def main():
    query = "How should restored purchases be handled?"

    embeder = SentenceTransformerEmbeder()

    query_embedding = embeder.embed_text(query)

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(dense_retriever=dense, keyword_retriever=keyword)

        results = await hybrid.search(query=query, query_embedding=query_embedding, top_k=3)

    print(f"Query: {query}")

    for chunk, score in results:
        print("\n--------------------")
        print(f"RRF Score: {score:.6f}")
        print(f"Chunk: {chunk.chunk_index}")
        print(chunk.content)

asyncio.run(main())