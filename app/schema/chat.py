from pydantic import BaseModel, ConfigDict

class ChatOutput(BaseModel):
    """A chat output model."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    filename: str | None


