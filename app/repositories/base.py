from typing import List, Type, Generic, TypeVar, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Iterable, Dict, Any
from app.utils.timezone import utc_now

ModelType = TypeVar("ModelType")
class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db

    def query(self):
        return self.db.query(self.model)

    def add(self, obj: ModelType):
        self.db.add(obj)
        return obj

    def commit(self):
        self.db.commit()

    def refresh(self, obj: ModelType):
        self.db.refresh(obj)
        return obj