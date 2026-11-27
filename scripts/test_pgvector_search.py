import asyncio

from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.retrieval.dense_retriever import DenseRetriever


async def main():
    query = "How should restored purchases be handled?"

    embedder = SentenceTransformerEmbeder()

    query_embedding = embedder.embed_text(query)

    async with AsyncSessionLocal() as session:
        retriever = DenseRetriever(session)

        results = await retriever.search(query_embedding, top_k=3)

    print(f"Query: {query}")

    for chunk, score in results:
        print("\n--------------------")
        print(f"Score: {score:.4f}")
        print(f"Chunk: {chunk.chunk_index}")
        print(chunk.content)


asyncio.run(main())
