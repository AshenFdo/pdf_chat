from app.db.vectorstore import get_vector_store
from langchain_chroma import Chroma

store: Chroma = get_vector_store()

store.add_texts(
    ["The office opens at 9 am.", "Lunch is served at noon."],
    metadatas=[{"chat_id": 0}, {"chat_id": 0}],  # 0 = demo, not a real chat
    ids=["demo-0", "demo-1"],
)

for doc in store.similarity_search("When can I eat?", k=1, filter={"chat_id": 0}):
    print(doc.page_content)

store.delete(ids=["demo-0", "demo-1"])