import pytest

from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_chroma import Chroma

from app.db.vectorstore import get_vector_store, make_vectorstore

@pytest.fixture
def store(tmp_path):
    return make_vectorstore(
        embeddings=DeterministicFakeEmbedding(size=32),
        directory=str(tmp_path)
    )


def test_search_only_returns_given_chat(store: Chroma):
    store.add_texts(
        ["Cats sleep a lot.", "Python is a language."],
        metadatas=[{"chat_id": 1}, {"chat_id": 2}],
        ids=["1-0", "2-0"],
    )

    results = store.similarity_search(
        "cats",
        k=1,
        filter={"chat_id": 1}
    )

    assert [doc.page_content for doc in results] == ["Cats sleep a lot."]


def test_delete_chunck_0f_one_chunk(store: Chroma):
    store.add_texts(
        ["a", "b"],
        metadatas=[{"chat_id": 1}, {"chat_id": 2}],
        ids=["1-0", "2-0"],
    )

    store.delete(ids=store.get(where={"chat_id": 1})["ids"])

    assert store.get()["ids"] == ["2-0"]


