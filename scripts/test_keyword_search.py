import asyncio
from app.db.database import AsyncSessionLocal
from app.retrieval.keyword_retriever import KeywordRetriever


async def main():
    query = "restore purchases"

    async with AsyncSessionLocal() as session:
        retriever = KeywordRetriever(session)

        results = await retriever.search(query, top_k=3)

    print(f"Query: {query}")

    for chunk, score in results:
        print("\n--------------------")
        print(f"Score: {score:.4f}")
        print(f"Chunk: {chunk.chunk_index}")
        print(chunk.content)


asyncio.run(main())
