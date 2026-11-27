import asyncio
import json
from pathlib import Path

from app.db.database import AsyncSessionLocal
from app.embeddings.sentence_transformer import (
    SentenceTransformerEmbeder,
)
from app.evaluation.retrieval_benchmark import (
    RetrievalBenchmark,
)
from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.keyword_retriever import KeywordRetriever

DATASET_PATH = Path(
    "evaluation/datasets/retrieval_eval.json"
)


async def evaluate_dense(
        dataset: list[dict],
        embedder: SentenceTransformerEmbeder,
        retriever: DenseRetriever,
) -> list[dict]:
    examples = []

    for example in dataset:
        query_embedding = embedder.embed_text(
            example["question"]
        )

        results = await retriever.search(
            query_embedding=query_embedding,
            top_k=3,
        )

        examples.append(
            {
                "relevant_ids": example[
                    "relevant_chunk_indexes"
                ],
                "retrieved_ids": [
                    chunk.chunk_index
                    for chunk, _ in results
                ],
            }
        )

    return examples


async def evaluate_hybrid(
        dataset: list[dict],
        embedder: SentenceTransformerEmbeder,
        retriever: HybridRetriever,
) -> list[dict]:
    examples = []

    for example in dataset:
        question = example["question"]

        query_embedding = embedder.embed_text(
            question
        )

        results = await retriever.search(
            query=question,
            query_embedding=query_embedding,
            top_k=3,
        )

        examples.append(
            {
                "relevant_ids": example[
                    "relevant_chunk_indexes"
                ],
                "retrieved_ids": [
                    chunk.chunk_index
                    for chunk, _ in results
                ],
            }
        )

    return examples


def print_result(
        name: str,
        result,
):
    print(f"\n{name}")
    print("-" * 40)
    print(f"Recall@1: {result.recall_at_1:.2f}")
    print(f"Recall@3: {result.recall_at_3:.2f}")
    print(f"Precision@1: {result.precision_at_1:.2f}")
    print(f"Precision@3: {result.precision_at_3:.2f}")
    print(f"MRR: {result.mrr:.2f}")


async def main():
    dataset = json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )

    embedder = SentenceTransformerEmbeder()
    benchmark = RetrievalBenchmark()

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(
            dense_retriever=dense,
            keyword_retriever=keyword,
        )

        dense_examples = await evaluate_dense(
            dataset,
            embedder,
            dense,
        )

        hybrid_examples = await evaluate_hybrid(
            dataset,
            embedder,
            hybrid,
        )

    dense_result = benchmark.evaluate(
        dense_examples
    )

    hybrid_result = benchmark.evaluate(
        hybrid_examples
    )

    print_result(
        "DENSE RETRIEVAL",
        dense_result,
    )

    print_result(
        "HYBRID RETRIEVAL",
        hybrid_result,
    )


asyncio.run(main())
