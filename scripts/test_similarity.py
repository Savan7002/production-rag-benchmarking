import math

from app.embeddings.sentence_transformer import SentenceTransformerEmbeder
from app.ingestion.chunkers.sentence import SentenceChunker
from app.ingestion.cleaners.basic import BasicTextCleaner
from app.ingestion.loaders.text_loader import TextDocumentLoader
from app.ingestion.processor import DocumentProcessor


def cosine_similarity(vector_a: list[float], vector_b: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    return dot_product / (magnitude_a * magnitude_b)


processor = DocumentProcessor(
    loader=TextDocumentLoader(),
    cleaner=BasicTextCleaner(),
    chunker=SentenceChunker(chunk_size=100),
)

document, chunks = processor.process("data/raw/flutter_in_app_purchase.txt")

embedder = SentenceTransformerEmbeder()

chunk_texts = [
    chunk.content
    for chunk in chunks
]

chunk_embeddings = embedder.embed_batch(chunk_texts)

query = "How should restored purchases be handled?"

query_embedding = embedder.embed_text(query)

results = []

for chunk, chunk_embedding in zip(chunks, chunk_embeddings):
    score = cosine_similarity(chunk_embedding, query_embedding)

    results.append((score, chunk))

results.sort(key=lambda item: item[0], reverse=True)

print(f"Query: {query}")

for score, chunk in results:
    print("\n--------------------")
    print(f"Score: {score:.4f}")
    print(f"Chunk: {chunk.chunk_index}")
    print(chunk.content)
