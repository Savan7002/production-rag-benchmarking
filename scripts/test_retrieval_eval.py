import asyncio
import json
from pathlib import Path
from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.db.database import AsyncSessionLocal
from app.retrieval.dense_retriever import DenseRetriever
from app.evaluation.retrieval_metrics import recall_at_k, reciprocal_rank, precision_at_k
from app.evaluation.retrieval_benchmark import RetrievalBenchmark

DATASET_PATH = Path(
    "evaluation/datasets/retrieval_eval.json"
)



async def main():
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))

    embedder = SentenceTransformerEmbeder()

    benchmark = RetrievalBenchmark()

    async with AsyncSessionLocal() as session:
        retriever = DenseRetriever(session)
        reciprocal_ranks = []
        benchmark_examples = []

        for example in dataset:
            question = example["question"]

            query_embedding = embedder.embed_text(question)

            results = await retriever.search(query_embedding, top_k=3)

            retrieved_indexes = [chunk.chunk_index for chunk, score in results]

            benchmark_examples.append({
                "relevant_ids": example["relevant_chunk_indexes"],
                "retrieved_ids": retrieved_indexes
            })

            recall_1 = recall_at_k(
                relevant_ids=example["relevant_chunk_indexes"],
                retrieved_ids=retrieved_indexes,
                k=1,
            )

            recall_3 = recall_at_k(
                relevant_ids=example["relevant_chunk_indexes"],
                retrieved_ids=retrieved_indexes,
                k=3,
            )

            rr = reciprocal_rank(
                relevant_ids=example["relevant_chunk_indexes"], retrieved_ids=retrieved_indexes)

            reciprocal_ranks.append(rr)

            precision_1 = precision_at_k(
                relevant_ids=example["relevant_chunk_indexes"],
                retrieved_ids=retrieved_indexes,
                k=1,
            )

            precision_3 = precision_at_k(
                relevant_ids=example["relevant_chunk_indexes"],
                retrieved_ids=retrieved_indexes,
                k=3,
            )

            print("\n--------------------")
            print(f"Question: {question}")
            print(
                f"Expected: "
                f"{example['relevant_chunk_indexes']}"
            )
            print(
                f"Retrieved: {retrieved_indexes}"
            )
            print(f"Recall@1: {recall_1:.2f}")
            print(f"Recall@3: {recall_3:.2f}")
            print(f"Reciprocal Rank: {rr:.2f}")
            print(f"Precision@1: {precision_1:.2f}")
            print(f"Precision@3: {precision_3:.2f}")

        mrr = sum(reciprocal_ranks) / len(reciprocal_ranks)

        print("\n====================")
        print(f"MRR: {mrr:.2f}")

        result = benchmark.evaluate(benchmark_examples)

        print("\n====================")
        print("BENCHMARK RESULTS")
        print("====================")

        print(
            f"Recall@1: {result.recall_at_1:.2f}"
        )

        print(
            f"Recall@3: {result.recall_at_3:.2f}"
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


asyncio.run(main())
