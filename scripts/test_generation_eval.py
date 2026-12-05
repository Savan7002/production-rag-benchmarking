import asyncio
import json
from pathlib import Path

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

DATASET_PATH = Path(
    "evaluation/datasets/generation_eval.json"
)

RESULT_PATH = Path(
    "evaluation/results/generation_benchmark.json"
)


async def main():
    dataset = json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )

    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)

    embedder = SentenceTransformerEmbeder()
    reranker = CrossEncoderReranker()
    generator = OllamaGenerator()

    async with AsyncSessionLocal() as session:
        dense = DenseRetriever(session)
        keyword = KeywordRetriever(session)

        hybrid = HybridRetriever(
            dense_retriever=dense,
            keyword_retriever=keyword,
        )

        rag_service = RAGService(
            embedder=embedder,
            retriever=hybrid,
            reranker=reranker,
            generator=generator,
        )

        abstention_results = []
        fact_coverage_results = []
        citation_support_results = []

        for example in dataset:
            result = await rag_service.answer(
                question=example["question"]
            )

            model_refused = is_model_refusal(
                result["answer"]
            )

            actual_abstain = (
                    result["abstained"]
                    or model_refused
            )

            coverage = fact_coverage(result["answer"], example["required_facts"])

            support = citation_support(example["required_facts"], result["sources"])

            if not example["should_abstain"]:
                fact_coverage_results.append(coverage)

            if not example["should_abstain"]:
                citation_support_results.append(support)

            print("\n" + "=" * 60)
            print(f"ID: {example['id']}")
            print(f"Question: {example['question']}")

            print("\nExpected:")
            print(example["expected_answer"])

            print("\nActual:")
            print(result["answer"])

            print(
                f"\nExpected abstain: "
                f"{example['should_abstain']}"
            )

            print(
                f"Model refused: "
                f"{model_refused}"
            )

            print(
                f"Service abstained: "
                f"{result['abstained']}"
            )

            print(
                f"Actual abstain: "
                f"{actual_abstain}"
            )

            abstention_results.append(
                actual_abstain
                == example["should_abstain"]
            )

            print(
                f"Fact coverage: "
                f"{coverage:.2%}"
            )

            print(
                f"Citation support: "
                f"{support:.2%}"
            )

            print("\nTIMING")
            print("-" * 40)

            for key, value in result["timing"].items():
                print(f"{key}: {value:.2f} ms")

            print("\nTRACE")
            print("-" * 40)

            for key, value in result["trace"].items():
                print(f"{key}: {value}")

        abstention_accuracy = (
                sum(abstention_results)
                / len(abstention_results)
        )

        print("\n" + "=" * 60)
        print(
            f"Abstention Accuracy: "
            f"{abstention_accuracy:.2%}"
        )

        average_fact_coverage = (
                sum(fact_coverage_results)
                / len(fact_coverage_results)
        )

        print(
            f"Average Fact Coverage: "
            f"{average_fact_coverage:.2%}"
        )

        average_citation_support = (
                sum(citation_support_results)
                / len(citation_support_results)
        )

        print(
            f"Average Citation Support: "
            f"{average_citation_support:.2%}"
        )

        generation_metrics = {
            "abstention_accuracy": abstention_accuracy,
            "average_fact_coverage": average_fact_coverage,
            "average_citation_support": average_citation_support,
        }

        RESULT_PATH.write_text(json.dumps(generation_metrics, indent=2), encoding="utf-8")

        print(
            f"\nGeneration benchmark saved to: "
            f"{RESULT_PATH}"
        )


def is_model_refusal(answer: str) -> bool:
    normalized = answer.lower().strip()

    refusal_phases = [
        "i do not have enough information",
        "i don't have enough information",
        "i can't answer",
        "i cannot answer",
    ]

    return any(
        refusal_phase in normalized
        for refusal_phase in refusal_phases
    )


def fact_coverage(answer: str, required_facts: list[str]) -> float:
    if not required_facts:
        return 1.0

    normalized_answer = answer.lower().strip()

    matched = sum(
        1
        for fact in required_facts
        if fact.lower() in normalized_answer
    )

    return matched / len(required_facts)


def citation_support(required_facts: list[str], sources: list[dict]) -> float:
    if not required_facts:
        return 1.0

    source_text = " ".join(source["content"] for source in sources).lower()

    supported = sum(
        1
        for fact in required_facts
        if fact.lower() in source_text
    )

    return supported / len(required_facts)


asyncio.run(main())
