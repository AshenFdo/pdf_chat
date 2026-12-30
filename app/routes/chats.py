from uuid import uuid4


from app.logger import logger
from app.schema.chat import ChatOutput
from app.services.ingestion import splite_page, load_pages, MAX_BYTES
from app.db.database import get_db
from app.db.vectorstore import get_vector_store
from app.db.models import Document , Chat 


from fastapi import APIRouter, FastAPI, HTTPException, Depends, UploadFile
from sqlalchemy import func,    select
from sqlalchemy.orm import Session

MAX_CHATS = 5
router = APIRouter(prefix="/chats", tags=["chats"])

# ----------------------------------
# Route to get the list of chats
# ----------------------------------
@router.get("", response_model=list[ChatOutput])
def get_chat_list(db: Session = Depends(get_db)):
    """Get a list of chats."""
    try:
        chats = db.scalars(select(Chat).order_by(Chat.id)).all()
        logger.info("Retrieved %d chats", len(chats))
        return chats
    except Exception as e:
        logger.exception("Failed to get chat list: %s", e)
        raise HTTPException(500, "Internal server error")




# ----------------------------------
# Route to create a new chat
# ----------------------------------
@router.post("", response_model=ChatOutput, status_code=201)
def create_chat(db: Session = Depends(get_db)):
    try:
        if db.scalar(select(func.count(Chat.id))) >= MAX_CHATS:
                raise HTTPException(409, "Chat limit reached.")
        
        chat = Chat()
        db.add(chat)
        db.commit()
        db.refresh(chat)
        logger.info(f"Created new chat with ID {chat.id}")
        return chat
    except Exception as e:
        logger.exception(f"Failed to create chat: {e}")
        raise HTTPException(500, "Internal server error")

# ----------------------------------
# Route to upload a PDF document to a chat
# ----------------------------------
@router.post("/{chat_id}/document", response_model=ChatOutput, status_code=201)
def upload_pdf(chat_id: int, file: UploadFile, db: Session = Depends(get_db)):
    chat = db.get(Chat,chat_id)

    if chat is None:
        raise HTTPException(404, "Chat not found.")
    if chat.document:
        raise HTTPException(409, "This chat already has a PDF.")
    if file is None:
        raise HTTPException(400, "No file uploaded.")

    data = file.file.read(MAX_BYTES + 1) 


    try:
        # Load the PDF pages and split them into chunks
        pages = load_pages(data)
        chunks =  splite_page(pages)
    except ValueError as e:
        raise HTTPException(400, str(e))

    # Add chat_id metadata to each chunk and generate unique IDs for them
    for chunk in chunks:
        chunk.metadata["chat_id"] = chat_id

    # Generate unique IDs for each chunk and store them in the vector store
    ids = [str(uuid4()) for _ in chunks]
    store = get_vector_store()

    try:
        # Store the chunks in the vector store and update the chat document metadata
        store.add_documents(chunks, ids =ids)
        chat.document = Document(
            filename=file.filename,
            size_bytes=len(data),
            page_count=len(pages),
            content=data,
        )
        
        db.commit()
        db.refresh(chat)

    except Exception:
        logger.exception("Upload failed for chat %s", chat_id)
        db.rollback()
        store.delete(ids=ids)  # don't leave orphan chunks behind
        raise HTTPException(502, "Could not process the PDF. Please try again.")

    return chat







