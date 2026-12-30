#import mock_api as api  # later: import api_client as api
import api_client as api
import streamlit as st
from api_client import ApiError

MAX_MB = 10

st.set_page_config(page_title="PDF Chat", page_icon="📄")


def chat_title(chat: dict) -> str:
    return chat.get("title") or chat.get("filename") or "New chat"


@st.dialog("Delete chat?")
def confirm_delete_dialog(chat_id: int) -> None:
    st.write("This will permanently delete this chat and its messages.")
    confirm_col, cancel_col = st.columns(2)
    with confirm_col:
        if st.button("Delete", type="primary", width="stretch"):
            try:
                api.delete_chat(chat_id)
            except ApiError as e:
                st.error(str(e))
            else:
                st.session_state.pop("confirm_delete_chat_id", None)
                if st.session_state.get("chat_id") == chat_id:
                    remaining_chats = api.list_chats()
                    if remaining_chats:
                        st.session_state.chat_id = remaining_chats[0]["id"]
                    else:
                        st.session_state.pop("chat_id", None)
                st.rerun()
    with cancel_col:
        if st.button("Cancel", width="stretch"):
            st.session_state.pop("confirm_delete_chat_id", None)
            st.rerun()


def sidebar(chats: list[dict]) -> None:
    with st.sidebar:
        st.title("PDF Chat")
        if st.button("➕ New chat", width="stretch"):
            try:
                st.session_state.chat_id = api.create_chat()["id"]
                st.rerun()
            except ApiError as e:
                st.error(str(e))

        for chat in chats:
            selected = chat["id"] == st.session_state.get("chat_id")
            chat_col, menu_col = st.columns([0.82, 0.18])
            with chat_col:
                if st.button(
                    chat_title(chat),
                    key=f"chat_{chat['id']}",
                    type="primary" if selected else "secondary",
                    width="stretch",
                ):
                    st.session_state.chat_id = chat["id"]
                    st.rerun()
            with menu_col, st.popover("⋮", help="Chat options", use_container_width=True):
                with st.form(f"rename_chat_{chat['id']}"):
                    title = st.text_input(
                        "Chat name",
                        value=chat_title(chat),
                        max_chars=200,
                        key=f"chat_title_{chat['id']}",
                    )
                    rename = st.form_submit_button("Rename", width="stretch")
                if rename:
                    try:
                        api.rename_chat(chat["id"], title)
                        st.rerun()
                    except ApiError as e:
                        st.error(str(e))

                if st.button(
                    "Delete chat",
                    key=f"delete_chat_{chat['id']}",
                    width="stretch",
                ):
                    st.session_state.confirm_delete_chat_id = chat["id"]
                    st.rerun()

    pending_delete_id = st.session_state.get("confirm_delete_chat_id")
    if pending_delete_id is not None:
        confirm_delete_dialog(pending_delete_id)


def upload_view(chat_id: int) -> None:
    st.subheader("Upload a PDF")
    file = st.file_uploader(f"Max {MAX_MB} MB", type=["pdf"], key=f"pdf_{chat_id}")
    if file is None:
        return
    if file.size > MAX_MB * 1024 * 1024:
        st.error("This file is too large.")
        return
    if st.button("Process PDF"):
        try:
            with st.spinner("Processing..."):
                api.upload_pdf(chat_id, file.name, file.getvalue())
            st.rerun()
        except ApiError as e:
            st.error(str(e))


CHAT_ENABLED = True  # set to True in module 2


def chat_view(chat: dict) -> None:
    st.subheader(chat_title(chat))
    if chat.get("filename"):
        st.caption(f"📄 {chat['filename']}")

    if not CHAT_ENABLED:
        st.success("PDF processed. Chat comes in module 2.")
        st.chat_input("Ask about this PDF", disabled=True)
        return

    for message in api.get_messages(chat["id"]):
        role = "user" if message["role"] == "user" else "assistant"
        left_col, right_col = st.columns([0.35, 0.65] if role == "user" else [0.65, 0.35])
        message_col = right_col if role == "user" else left_col
        with message_col, st.chat_message(role):
            st.markdown(message["content"])

    question = st.chat_input("Ask about this PDF")
    if question:
        _, user_col = st.columns([0.35, 0.65])
        with user_col, st.chat_message("user"):
            st.markdown(question)
        with st.spinner("Thinking..."):
            api.ask(chat["id"], question)
        st.rerun()


def main() -> None:
    try:
        chats = api.list_chats()
        sidebar(chats)
        chat = next((c for c in chats if c["id"] == st.session_state.get("chat_id")), None)

        if chat is None:
            if chats:
                st.info("Create or select a chat to start.")
            else:
                st.info("No chats yet. Click **New chat** to create one, then upload a PDF.")
        elif chat["filename"] is None:
            upload_view(chat["id"])
        else:
            chat_view(chat)
    except ApiError as e:
        st.error(str(e))


main()