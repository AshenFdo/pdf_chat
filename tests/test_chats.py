from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.db.database import get_db
from app.db.models import Chat, Message
from app.routes.chats import router


def test_get_chat_list_returns_chat_objects_as_api_response() -> None:
    chat = Chat(id=1, title="New chat")
    db = MagicMock()
    db.scalars.return_value.all.return_value = [chat]

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db

    response = TestClient(app).get("/chats")

    assert response.status_code == 200
    assert response.json() == [{"id": 1, "title": "New chat", "filename": None}]

    db.scalars.return_value.all.return_value = []
    empty_response = TestClient(app).get("/chats")

    assert empty_response.status_code == 200
    assert empty_response.json() == []


def test_get_chat_messages_returns_messages_for_existing_chat() -> None:
    chat = Chat(id=1, title="New chat")
    message = Message(id=1, chat_id=1, role="user", content="Hello")
    db = MagicMock()
    db.get.return_value = chat
    db.scalars.return_value.all.return_value = [message]

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db

    response = TestClient(app).get("/chats/1/messages")

    assert response.status_code == 200
    assert response.json() == [{"role": "user", "content": "Hello"}]


def test_get_chat_messages_returns_empty_list_when_chat_has_no_messages() -> None:
    db = MagicMock()
    db.get.return_value = Chat(id=1, title="New chat")
    db.scalars.return_value.all.return_value = []

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db

    response = TestClient(app).get("/chats/1/messages")

    assert response.status_code == 200
    assert response.json() == []


def test_ask_accepts_question_in_json_body() -> None:
    db = MagicMock()
    db.get.return_value = Chat(id=1, title="New chat")

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db

    response = TestClient(app).post("/chats/1/messages", json={"question": "Hello"})

    assert response.status_code == 201
    assert response.json() == {"role": "user", "content": "Hello"}
    db.add.assert_called_once()
    db.commit.assert_called_once()
