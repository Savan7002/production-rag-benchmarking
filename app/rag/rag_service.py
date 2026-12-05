from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.generation.ollama_generator import OllamaGenerator
from app.generation.prompt_builder import build_rag_prompt
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.reranker import CrossEncoderReranker
import time

from pathlib import Path


def make_relative_source(
        source: str,
) -> str:
    path = Path(source)

    try:
        data_index = path.parts.index("data")

        return str(
            Path(*path.parts[data_index:])
        )
    except ValueError:
        return path.name


class RAGService:
    def __init__(self, embedder: SentenceTransformerEmbeder, retriever: HybridRetriever, reranker: CrossEncoderReranker, generator: OllamaGenerator):
        self.embedder = embedder
        self.retriever = retriever
        self.reranker = reranker
        self.generator = generator

    async def answer(self, question: str, candidate_k: int = 5, final_k: int = 2, abstention_threshold: float = 0.0) -> str:
        total_start = time.perf_counter()

        # 1. Embedding
        embedding_start = time.perf_counter()

        query_embedding = self.embedder.embed_text(question)

        embedding_ms = (time.perf_counter() - embedding_start) * 1000

        # 2. Retrieval start
        retrival_start = time.perf_counter()

        candidates = await self.retriever.search(query=question, query_embedding=query_embedding, top_k=candidate_k)

        retrieval_ms = (time.perf_counter() - retrival_start) * 1000

        # 3. Reranking
        rerank_start = time.perf_counter()

        reranked = self.reranker.rerank(query=question, candidates=candidates, top_K=final_k)

        rerank_ms = (time.perf_counter() - rerank_start) * 1000

        top_score = (
            float(reranked[0][1])
            if reranked
            else None
        )

        trace = {
            "question": question,
            "candidate_count": len(candidates),
            "final_context_count": len(reranked),
            "top_reranker_score": top_score,
        }

        if not reranked:
            total_ms = (time.perf_counter() - total_start) * 1000
            return {
                "answer": "I do not have enough information.",
                "sources": [],
                "abstained": True,
                "timing": {
                    "embedding_ms": embedding_ms,
                    "retrieval_ms": retrieval_ms,
                    "rerank_ms": rerank_ms,
                    "generation_ms": 0.0,
                    "total_ms": total_ms,
                },
                "trace": trace,
            }

        top_score = float(reranked[0][1])

        if top_score < abstention_threshold:
            total_ms = (time.perf_counter() - total_start) * 1000
            return {
                "answer": "I do not have enough information.",
                "sources": [],
                "abstained": True,
                "timing": {
                    "embedding_ms": embedding_ms,
                    "retrieval_ms": retrieval_ms,
                    "rerank_ms": rerank_ms,
                    "generation_ms": 0.0,
                    "total_ms": total_ms,
                },
                "trace": trace,
            }

        print("\nRERANKED CONTEXT")
        print("-" * 40)

        for chunk, score in reranked:
            print(f"Score: {score:.4f}")
            print(chunk.content)
            print()

        contexts = [
            chunk.content
            for chunk, _ in reranked
        ]

        prompt = build_rag_prompt(question=question, contexts=contexts)

        generation_start = time.perf_counter()

        answer = await self.generator.generate(prompt=prompt)

        generation_ms = (time.perf_counter() - generation_start) * 1000

        sources = [
            {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "title": chunk.document.title,
                "source": make_relative_source(
                    chunk.document.source
                ),
                "content": chunk.content,
                "score": float(score),
            }
            for chunk, score in reranked
        ]

        total_ms = (time.perf_counter() - total_start) * 1000

        return {
            "answer": answer,
            "sources": sources,
            "abstained": False,
            "timing": {
                "embedding_ms": embedding_ms,
                "retrieval_ms": retrieval_ms,
                "rerank_ms": rerank_ms,
                "generation_ms": generation_ms,
                "total_ms": total_ms,
            },
            "trace": trace,
        }
