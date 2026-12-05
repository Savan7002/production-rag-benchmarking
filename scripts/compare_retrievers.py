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
from app.retrieval.dense_retriever import (
    DenseRetriever,
)
from app.retrieval.hybrid_retriever import (
    HybridRetriever,
)
from app.retrieval.keyword_retriever import (
    KeywordRetriever,
)
from app.retrieval.reranker import CrossEncoderReranker
from app.evaluation.timing import measure_time, measure_async_time

DATASET_PATH = Path(
    "evaluation/datasets/retrieval_eval.json"
)

RESULT_PATH = Path(
    "evaluation/results/retrieval_benchmark.json"
)


async def evaluate_dense(
        dataset: list[dict],
        embedder: SentenceTransformerEmbeder,
        retriever: DenseRetriever,
):
    examples = []
    latencies = []

    for example in dataset:
        query_embedding = embedder.embed_text(
            example["question"]
        )

        results, latency_ms = await measure_async_time(
            retriever.search,
            query_embedding=query_embedding,
            top_k=3,
        )

        latencies.append(latency_ms)

        examples.append(
            {
                "relevant_ids": example[
                    "relevant_chunk_ids"
                ],
                "retrieved_ids": [
                    chunk.id
                    for chunk, _ in results
                ],
            }
        )

    return examples, latencies


async def evaluate_hybrid(
        dataset: list[dict],
        embedder: SentenceTransformerEmbeder,
        retriever: HybridRetriever,
):
    examples = []
    latencies = []

    for example in dataset:
        question = example["question"]

        query_embedding = embedder.embed_text(
            question
        )

        results, latency_ms = await measure_async_time(
            retriever.search,
            query=question,
            query_embedding=query_embedding,
            top_k=3,
        )

        latencies.append(latency_ms)

        examples.append(
            {
                "relevant_ids": example[
                    "relevant_chunk_ids"
                ],
                "retrieved_ids": [
                    chunk.id
                    for chunk, _ in results
                ],
            }
        )

    return examples, latencies


async def evaluate_hybrid_reranked(
        dataset: list[dict],
        embedder: SentenceTransformerEmbeder,
        retriever: HybridRetriever,
        reranker: CrossEncoderReranker,
):
    examples = []
    latencies = []

    for example in dataset:
        question = example["question"]

        query_embedding = embedder.embed_text(
            question
        )

        candidates, retrieval_ms = await measure_async_time(
            retriever.search,
            query=question,
            query_embedding=query_embedding,
            top_k=5,
        )

        results, rerank_ms = measure_time(
            reranker.rerank,
            query=question,
            candidates=candidates,
            top_K=3,
        )

        total_ms = retrieval_ms + rerank_ms

        latencies.append(
            {
                "retrieval_ms": retrieval_ms,
                "rerank_ms": rerank_ms,
                "total_ms": total_ms,
            }
        )

        examples.append(
            {
                "relevant_ids": example[
                    "relevant_chunk_ids"
                ],
                "retrieved_ids": [
                    chunk.id
                    for chunk, _ in results
                ],
            }
        )

    return examples, latencies


def mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def print_result(
        name: str,
        result,
        latency_ms: float | None = None,
):
    print(f"\n{name}")
    print("-" * 40)

    print(
        f"Recall@1: "
        f"{result.recall_at_1:.2f}"
    )

    print(
        f"Recall@3: "
        f"{result.recall_at_3:.2f}"
    )

    print(
        f"Precision@1: "
        f"{result.precision_at_1:.2f}"
    )

    print(
        f"Precision@3: "
        f"{result.precision_at_3:.2f}"
    )

    print(
        f"MRR: {result.mrr:.2f}"
    )

    if latency_ms is not None:
        print(
            f"Average latency: "
            f"{latency_ms:.2f} ms"
        )


async def main():
    dataset = json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )

    embedder = SentenceTransformerEmbeder()

    benchmark = RetrievalBenchmark()

    reranker = CrossEncoderReranker()

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)

        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(
            dense_retriever=dense,
            keyword_retriever=keyword,
        )

        dense_examples, dense_latencies = await evaluate_dense(
            dataset=dataset,
            embedder=embedder,
            retriever=dense,
        )

        hybrid_examples, hybrid_latencies = await evaluate_hybrid(
            dataset=dataset,
            embedder=embedder,
            retriever=hybrid,
        )

        reranked_examples, reranker_latencies = await evaluate_hybrid_reranked(
            dataset=dataset,
            embedder=embedder,
            retriever=hybrid,
            reranker=reranker,
        )

    dense_result = benchmark.evaluate(
        dense_examples
    )

    hybrid_result = benchmark.evaluate(
        hybrid_examples
    )

    dense_avg_latency = mean(dense_latencies)

    hybrid_avg_latency = mean(hybrid_latencies)

    reranker_retrieval_avg = mean(
        [
            item["retrieval_ms"]
            for item in reranker_latencies
        ]
    )

    reranker_avg = mean(
        [
            item["rerank_ms"]
            for item in reranker_latencies
        ]
    )

    reranker_total_avg = mean(
        [
            item["total_ms"]
            for item in reranker_latencies
        ]
    )

    print_result(
        "DENSE RETRIEVAL",
        dense_result,
        dense_avg_latency,
    )

    print_result(
        "HYBRID RETRIEVAL",
        hybrid_result,
        hybrid_avg_latency,
    )

    reranked_result = benchmark.evaluate(
        reranked_examples
    )

    print_result(
        "HYBRID + RERANKER",
        reranked_result,
    )

    print(
        f"Average retrieval latency: "
        f"{reranker_retrieval_avg:.2f} ms"
    )

    print(
        f"Average reranker latency: "
        f"{reranker_avg:.2f} ms"
    )

    print(
        f"Average total latency: "
        f"{reranker_total_avg:.2f} ms"
    )

    benchmark_output = {
        "dense": {
            "recall_at_1": dense_result.recall_at_1,
            "recall_at_3": dense_result.recall_at_3,
            "precision_at_1": dense_result.precision_at_1,
            "precision_at_3": dense_result.precision_at_3,
            "mrr": dense_result.mrr,
            "avg_latency_ms": dense_avg_latency,
        },
        "hybrid": {
            "recall_at_1": hybrid_result.recall_at_1,
            "recall_at_3": hybrid_result.recall_at_3,
            "precision_at_1": hybrid_result.precision_at_1,
            "precision_at_3": hybrid_result.precision_at_3,
            "mrr": hybrid_result.mrr,
            "avg_latency_ms": hybrid_avg_latency,
        },
        "hybrid_reranker": {
            "recall_at_1": reranked_result.recall_at_1,
            "recall_at_3": reranked_result.recall_at_3,
            "precision_at_1": reranked_result.precision_at_1,
            "precision_at_3": reranked_result.precision_at_3,
            "mrr": reranked_result.mrr,
            "avg_retrieval_latency_ms": reranker_retrieval_avg,
            "avg_reranker_latency_ms": reranker_avg,
            "avg_total_latency_ms": reranker_total_avg,
        }
    }

    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)

    RESULT_PATH.write_text(json.dumps(benchmark_output, indent=True), encoding="utf-8")

    print(
        f"\nBenchmark saved to: {RESULT_PATH}"
    )


asyncio.run(main())
