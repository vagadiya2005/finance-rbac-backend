from typing import List, Type, Generic, TypeVar, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Iterable, Dict, Any
from app.utils.timezone import utc_now
# from app.utils.query_builder import (
#     apply_filters,
#     apply_ordering,
#     apply_soft_delete_filter,
# )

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


    # def list_items(self, filters):
    #     query = self.query()

    #     # query = apply_soft_delete_filter(
    #     #     query=query,
    #     #     model=self.model,
    #     #     with_deleted=filters.with_deleted,
    #     # )

    #     query = apply_filters(query, self.model, filters.filters())
    #     query = apply_ordering(
    #         query,
    #         self.model,
    #         filters.order_by,
    #         filters.order_dir,
    #     )

    #     return query.offset(filters.offset).limit(filters.limit).all()

    # def soft_delete_many(
    #     self,
    #     values: Iterable[Any],
    #     *,
    #     column: str = "id",
    #     user_id: str | None
    # ) -> Dict[str, List[Any]]:
    #     """
    #     Generic soft delete by any unique column.

    #     Args:
    #         values: list of values to delete
    #         column: column name to match (default: id)

    #     Returns:
    #         {
    #             "deleted": [...],
    #             "already_deleted": [...]
    #         }
    #     """

    #     if not hasattr(self.model, column):
    #         raise HTTPException(
    #             status_code=400,
    #             detail=f"Invalid column '{column}' for soft delete",
    #         )

    #     if not hasattr(self.model, "deleted_at"):
    #         raise HTTPException(
    #             status_code=400,
    #             detail=f"Model {self.model.__name__} does not support soft delete",
    #         )

    #     column_attr = getattr(self.model, column)
    #     now = utc_now()
    #     # Fetch active rows
    #     active_rows = (
    #         self.db.query(column_attr)
    #         .filter(
    #             column_attr.in_(values),
    #             self.model.deleted_at.is_(None),
    #         )
    #         .all()
    #     )

    #     active_values = [row[0] for row in active_rows]
    #     already_deleted = list(set(values) - set(active_values))

    #     # Soft delete active rows
    #     if active_values:
    #         update_payload: Dict[str, Any] = {"deleted_at": now}

    #         # Populate deleted_by when the model supports it and user_id is known
    #         if user_id and hasattr(self.model, "deleted_by"):
    #             update_payload["deleted_by"] = user_id

    #         (
    #             self.db.query(self.model)
    #             .filter(column_attr.in_(active_values))
    #             .update(update_payload, synchronize_session=False)
    #         )
    #         self.db.commit()

    #     return {
    #         "deleted": active_values,
    #         "already_deleted": already_deleted,
    #     }
