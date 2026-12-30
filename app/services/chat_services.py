from sqlalchemy import func,    select
from sqlalchemy.orm import Session
from app.db.models import Message, Chat

from app.schema.message import MessageInput
from app.logger import logger


# Mock Agent resoponse
def mock_agent_response(question: str) -> str:
    """Mock function to simulate an agent's response."""
    return f"Mock response to: {question}"

# chat function
def ask_question_and_answer(chat_id:int, message_input:MessageInput, db:Session):
    try:
        # Ask a question
        chat = db.get(Chat, chat_id)
        if chat is None:
            raise ValueError("Chat not found.")

        message = Message(chat_id=chat_id, role="user", content=message_input.question)
        db.add(message)
        logger.info(f"User asked a question in chat {chat_id}: {message_input.question}")

        # Get the agent's response
        agent_response = mock_agent_response(message_input.question)
        logger.info(f"Agent responded to chat {chat_id}: {agent_response}")

        # Save the agent's response
        response_message = Message(chat_id=chat_id, role="system", content=agent_response)
        db.add(response_message)
        db.commit()
        db.refresh(response_message)

        return response_message
    except Exception as e:
        logger.error(f"Error occurred while asking question in chat {chat_id}: {e}")
        raise e