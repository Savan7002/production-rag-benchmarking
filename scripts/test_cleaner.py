from app.ingestion.cleaners.basic import BasicTextCleaner

raw_text = """
Flutter    provides     in-app purchase support.


The plugin\tallows applications to sell products.




Applications should verify purchases.
"""

cleaner = BasicTextCleaner()

cleaned_text = cleaner.clean(raw_text)

print("RAW:")
print(repr(raw_text))

print("\nCLEANED:")
print(repr(cleaned_text))

print("\nDISPLAY:")
print(cleaned_text)
