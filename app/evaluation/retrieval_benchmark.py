from dataclasses import dataclass

from app.evaluation.retrieval_metrics import precision_at_k, recall_at_k, reciprocal_rank


@dataclass
class RetrievalBenchmarkResult:
    recall_at_1: float
    recall_at_3: float
    precision_at_1: float
    precision_at_3: float
    mrr: float


class RetrievalBenchmark:
    def evaluate(self, examples: list[Dict]) -> RetrievalBenchmarkResult:
        recall_1_scores = []
        recall_3_scores = []
        precision_1_scores = []
        precision_3_scores = []
        reciprocal_ranks = []

        for example in examples:
            relevant_ids = example["relevant_ids"]
            retrieved_ids = example["retrieved_ids"]

            recall_1_scores.append(
                recall_at_k(
                    relevant_ids,
                    retrieved_ids,
                    k=1,
                )
            )

            recall_3_scores.append(
                recall_at_k(
                    relevant_ids,
                    retrieved_ids,
                    k=3,
                )
            )

            precision_1_scores.append(
                precision_at_k(
                    relevant_ids,
                    retrieved_ids,
                    k=1,
                )
            )

            precision_3_scores.append(
                precision_at_k(
                    relevant_ids,
                    retrieved_ids,
                    k=3,
                )
            )

            reciprocal_ranks.append(
                reciprocal_rank(
                    relevant_ids,
                    retrieved_ids,
                )
            )

        return RetrievalBenchmarkResult(
            recall_at_1=self._mean(recall_1_scores),
            recall_at_3=self._mean(recall_3_scores),
            precision_at_1=self._mean(precision_1_scores),
            precision_at_3=self._mean(precision_3_scores),
            mrr=self._mean(reciprocal_ranks),
        )

    def _mean(self, values: list[float]) -> float:
        if not values:
            return 0.0
        return sum(values) / len(values)
