from backend.document_processor import process_documents
from backend.retrieval import (
    create_vector_store,
    create_retriever,
)


print("\n========== DOCUMENT PROCESSING ==========\n")

chunks = process_documents()

print("\n========== VECTOR STORE CREATION ==========\n")

vector_store = create_vector_store()

print("\n========== RETRIEVER CREATION ==========\n")

retriever = create_retriever(vector_store)

print("\n========== RETRIEVAL TEST ==========\n")

query = "Can I get my money back if I cancel?"

results = retriever.invoke(query)

print("Retrieved documents:", len(results))

for i, doc in enumerate(results, 1):

    print(f"\nDocument {i}")
    print("Source:", doc.metadata.get("source"))
    print("Page:", doc.metadata.get("page"))
    print("Content:", doc.page_content[:300])

print("\nBackend test completed.")