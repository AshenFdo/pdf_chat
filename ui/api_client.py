import time
import httpx

BASE_URL = "http://127.0.0.1:8000"


class ApiError(Exception):
    """An error message that is safe to show to the user."""


def _request(method: str, path: str, **kwargs):
    try:
        start = time.perf_counter()
        try:
            response = httpx.request(method, f"{BASE_URL}{path}", timeout=120, **kwargs)
        except httpx.HTTPError:
            raise ApiError("Cannot reach the backend, or it took too long.")
        finally:
            print(f"{method} {path}: {time.perf_counter() - start:.2f}s")

    except httpx.HTTPError:
        raise ApiError("Cannot reach the backend, or it took too long.")

    if response.is_error:
        try:
            detail = response.json()["detail"]
        except (ValueError, KeyError):
            detail = f"Server error ({response.status_code})"
        raise ApiError(str(detail))

    if response.status_code == 204:
        return None
    return response.json()


def list_chats() -> list[dict]:
    return _request("GET", "/chats")


def create_chat() -> dict:
    return _request("POST", "/chats")


def rename_chat(chat_id: int, title: str) -> dict:
    return _request("PATCH", f"/chats/{chat_id}", json={"title": title})


def delete_chat(chat_id: int) -> None:
    _request("DELETE", f"/chats/{chat_id}")


def upload_pdf(chat_id: int, filename: str, data: bytes) -> dict:
    files = {"file": (filename, data, "application/pdf")}
    return _request("POST", f"/chats/{chat_id}/document", files=files)


def get_messages(chat_id: int) -> list[dict]:
    return _request("GET", f"/messages/{chat_id}")


def ask(chat_id: int, question: str) -> dict:
    return _request("POST", f"/messages/{chat_id}", json={"question": question})

