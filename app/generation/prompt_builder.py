def build_rag_prompt(
        question: str,
        contexts: list[str],
) -> str:
    context_text = "\n\n".join(contexts)

    return (
        f"Context:\n{context_text}\n\n"
        f"Question: {question}\n\n"
        "Answer using only the context."
    )
