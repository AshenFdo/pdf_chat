from api_client import ApiError

MAX_CHATS = 5
_chats: list[dict] = []
_messages: dict[int, list[dict]] = {}
_next_chat_id = 1


def list_chats() -> list[dict]:
    return _chats


def create_chat() -> dict:
    global _next_chat_id
    if len(_chats) >= MAX_CHATS:
        raise ApiError("Chat limit reached.")
    chat = {"id": _next_chat_id, "title": f"Chat {_next_chat_id}", "filename": None}
    _next_chat_id += 1
    _chats.append(chat)
    _messages[chat["id"]] = []
    return chat


def rename_chat(chat_id: int, title: str) -> dict:
    normalized_title = title.strip()
    if not normalized_title:
        raise ApiError("Chat name cannot be empty.")
    if len(normalized_title) > 200:
        raise ApiError("Chat name cannot be longer than 200 characters.")

    chat = next((chat for chat in _chats if chat["id"] == chat_id), None)
    if chat is None:
        raise ApiError("Chat not found.")
    chat["title"] = normalized_title
    return chat


def delete_chat(chat_id: int) -> None:
    chat_index = next(
        (index for index, chat in enumerate(_chats) if chat["id"] == chat_id),
        None,
    )
    if chat_index is None:
        raise ApiError("Chat not found.")
    del _chats[chat_index]
    del _messages[chat_id]


def upload_pdf(chat_id: int, filename: str, data: bytes) -> dict:
    chat = next(c for c in _chats if c["id"] == chat_id)
    chat["filename"] = filename
    if chat["title"] == f"Chat {chat_id}":
        chat["title"] = filename
    return chat


def get_messages(chat_id: int) -> list[dict]:
    return _messages[chat_id]


def ask(chat_id: int, question: str) -> dict:
    answer = {"role": "assistant", "content": f"(mock answer to: {question})"}
    _messages[chat_id] += [{"role": "user", "content": question}, answer]
    return answer