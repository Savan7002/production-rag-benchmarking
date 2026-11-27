from app.embeddings.sentence_transformer import (
    SentenceTransformerEmbeder
)

embedder = SentenceTransformerEmbeder()

text = "Flutter supports in-app purchases."

embedding = embedder.embed_text(text)

print(f"Embedding dimensions: {len(embedding)}")

print("\nFirst 10 values:")
print(embedding[:10])
