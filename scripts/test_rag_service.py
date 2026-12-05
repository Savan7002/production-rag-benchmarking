import asyncio

from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import (
    SentenceTransformerEmbeder,
)
from app.generation.ollama_generator import (
    OllamaGenerator,
)
from app.rag.rag_service import RAGService
from app.retrieval.dense_retriever import (
    DenseRetriever,
)
from app.retrieval.hybrid_retriever import (
    HybridRetriever,
)
from app.retrieval.keyword_retriever import (
    KeywordRetriever,
)
from app.retrieval.reranker import (
    CrossEncoderReranker,
)


async def main():
    embedder = SentenceTransformerEmbeder()
    reranker = CrossEncoderReranker()
    generator = OllamaGenerator()

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(dense_retriever=dense, keyword_retriever=keyword)

        rag_service = RAGService(embedder=embedder, reranker=reranker, generator=generator, retriever=hybrid)

        questions = [
            "What products can the Flutter plugin sell?",
            "Who is the president of France?",
        ]

        for question in questions:
            result = await rag_service.answer(
                question=question,
            )

            print("\nQUESTION")
            print("-" * 40)
            print(question)

            print("\nANSWER")
            print("-" * 40)
            print(result["answer"])

            print(
                f"\nAbstained: {result['abstained']}"
            )

            if result["sources"]:
                print("\nSOURCES")
                print("-" * 40)

                for source in result["sources"]:
                    print(
                        f"Score: {source['score']:.4f}"
                    )
                    print(source["content"])
                    print()


asyncio.run(main())
