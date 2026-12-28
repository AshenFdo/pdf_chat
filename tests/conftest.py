import pytest
from sqlalchemy.orm import Session

from app.db import models
from app.db.database import SessionLocal, engine, Base, get_db, make_engine


@pytest.fixture
def db_session(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()