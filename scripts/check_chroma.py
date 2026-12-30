import sys

from app.db.vectorstore import get_vector_store

chat_id = int(sys.argv[1])
question = sys.argv[2]

store = get_vector_store()
result = store.get(
    where={"chat_id": chat_id},
    include=["documents", "metadatas", "embeddings"],
)

count = len(result["ids"])
print(f"Chunks: {count}")
if count == 0:
    sys.exit("Nothing stored for this chat.")

print(f"Embedding size: {len(result['embeddings'][0])}")
print(f"Longest chunk: {max(len(text) for text in result['documents'])} characters")
print(f"Pages: {sorted({meta['page'] for meta in result['metadatas']})}")
print(f"\nSample metadata: {result['metadatas'][0]}")
print(f"Sample text:\n{result['documents'][0][:300]}")

print(f"\nTop matches for: {question}")
for doc in store.similarity_search(question, k=3, filter={"chat_id": chat_id}):
    print(f"\n[page {doc.metadata['page']}] {doc.page_content[:200]}")