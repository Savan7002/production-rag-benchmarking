from app.ingestion.loaders.text_loader import TextDocumentLoader

loader = TextDocumentLoader()

try:
    document = loader.load("data/raw/flutter_in_app_purchase.txt")

    print("ID:")
    print(document.id)

    print("\nTitle:")
    print(document.title)

    print("\nSource:")
    print(document.source)

    print("\nContent hash:")
    print(document.content_hash)
except Exception as e:
    print(type(e).__name__)
    print(e)
