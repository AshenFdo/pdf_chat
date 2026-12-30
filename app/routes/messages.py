from fastapi import APIRouter, FastAPI, HTTPException, Depends, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.logger import logger
from app.schema.message import MessageOutput, MessageInput
from app.db.database import get_db
from app.db.models import Message, Chat
from app.services.chat_services import ask_question_and_answer

router = APIRouter(prefix="/messages", tags=["messages"])


# ----------------------------------
# Route to get messages for a specific chat
# ----------------------------------
@router.get("/{chat_id}", response_model=list[MessageOutput])
def get_chat_messages(chat_id: int, db: Session = Depends(get_db)):
    try:
        chat = db.get(Chat, chat_id)
        if chat is None:
            raise HTTPException(404, "Chat not found.")
        
        return db.scalars(
            select(Message).where(Message.chat_id == chat_id).order_by(Message.id)
            ).all()

    except Exception as e:
        logger.exception("Failed to get messages for chat %s: %s", chat_id, e)
        raise HTTPException(500, "Internal server error")
    


# ----------------------------------
# Route to ask a question in a specific chat
# ----------------------------------
@router.post("/{chat_id}", response_model=MessageOutput, status_code=201)
def ask(chat_id: int, message_input: MessageInput, db: Session = Depends(get_db)):
    try:
        response_message = ask_question_and_answer(chat_id, message_input, db)
        return response_message
    except Exception as e:
        logger.exception(f"Failed to ask question in chat {chat_id}: {e}")
        raise HTTPException(500, "Internal server error")