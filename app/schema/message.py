from pydantic import BaseModel, ConfigDict

class MessageOutput(BaseModel):
    """A message returned by the chat API."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    chat_id: int
    role: str
    content: str


class MessageInput(BaseModel):
    """A message submitted to the chat API."""

    question: str