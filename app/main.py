from app.logger import logger
from app.core.config import settings


from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.routes import chats
from app.routes import messages

# from app.db import models  # noqa: F401  (registers the tables on Base)
from app.db.database import SessionLocal, engine, Base, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title="pdf_chat", lifespan=lifespan)


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    logger.info("Database connection is healthy")
    return {"database": "ok"}

app.include_router(chats.router)
app.include_router(messages.router)



