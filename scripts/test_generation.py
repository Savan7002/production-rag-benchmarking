import asyncio

from app.generation.ollama_generator import OllamaGenerator
from app.generation.prompt_builder import build_rag_prompt


async def main():
    contexts = [
        (
            "The plugin allows applications to sell "
            "consumable products, non-consumable "
            "products, and subscriptions."
        ),
        (
            "Flutter provides in-app purchase support "
            "through the in_app_purchase plugin."
        ),
    ]

    question = "What products can the Flutter plugin sell?"

    print("\nRAW CONTEXT:")
    print(repr(contexts[0]))

    prompt = build_rag_prompt(question, contexts)

    generator = OllamaGenerator()

    answer = await generator.generate(prompt=prompt)

    print("\nANSWER")
    print("-" * 40)
    print(answer)


asyncio.run(main())
