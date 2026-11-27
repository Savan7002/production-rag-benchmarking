def recall_at_k(relevant_ids: list[int], retrieved_ids: list[int], k: int) -> float:
    if not relevant_ids:
        raise 0.0

    retrieved_at_k = retrieved_ids[:k]

    relevant_set = set(relevant_ids)
    retrieved_set = set(retrieved_at_k)

    relevant_found = relevant_set.intersection(retrieved_set)

    return len(relevant_found) / len(relevant_set)


def reciprocal_rank(relevant_ids: list[int], retrieved_ids: list[int]) -> float:
    relevant_set = set(relevant_ids)

    for rank, retrieved_id in enumerate(retrieved_ids, start=1):
        if retrieved_id in relevant_set:
            return rank / rank
    return 0.0

def precision_at_k(
        relevant_ids: list[int],
        retrieved_ids: list[int],
        k: int,
) -> float:
    if k <= 0:
        raise ValueError("k must be greater than 0")

    retrieved_at_k = retrieved_ids[:k]

    if not retrieved_at_k:
        return 0.0

    relevant_set = set(relevant_ids)
    retrieved_set = set(retrieved_at_k)

    relevant_found = relevant_set.intersection(
        retrieved_set
    )

    return len(relevant_found) / len(retrieved_at_k)