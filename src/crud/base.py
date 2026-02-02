from __future__ import annotations

from collections.abc import Sequence
from typing import (
    Any,
    Generic,
    TypeVar,
)

from pydantic import BaseModel
from tortoise.exceptions import DoesNotExist
from tortoise.models import Model
from tortoise.queryset import QuerySet

ModelType = TypeVar("ModelType", bound=Model)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Generic async CRUD helper for Tortoise ORM models.

    Notes:
    - Does not assume soft-delete, but can optionally support it
        via `soft_delete_field`.
    - `create`/`update` accept either dicts or Pydantic models.
    - Filtering is passed through to Tortoise `.filter(**filters)`.
    """

    def __init__(
        self,
        model: type[ModelType],
        *,
        soft_delete_field: str | None = None,
        soft_delete_value: Any = True,
    ) -> None:
        self.model = model
        self.soft_delete_field = soft_delete_field
        self.soft_delete_value = soft_delete_value

    # Basic QuerySet entrypoint
    def _qs(self) -> QuerySet[ModelType]:
        return self.model.all()

    @staticmethod
    def _to_dict(obj_in: BaseModel | dict[str, Any]) -> dict[str, Any]:
        if isinstance(obj_in, BaseModel):
            # Preserve unset handling and exclude None
            # to avoid overwriting with nulls unintentionally on update
            return obj_in.model_dump(exclude_unset=True)
        return dict(obj_in)

    async def get(self, id: Any) -> ModelType | None:
        try:
            return await self.model.get(id=id)
        except DoesNotExist:
            return None

    async def get_first(self, **filters: Any) -> ModelType | None:
        return await self._qs().filter(**filters).first()

    async def get_first_sorted_by(
        self, *, order_by: str, **filters: Any
    ) -> ModelType | None:
        not_null_filter_field = (
            order_by[1:] if order_by.startswith("-") else order_by
        )
        not_null_filter = {not_null_filter_field + "__isnull": False}
        return (
            await self._qs()
            .filter(**filters, **not_null_filter)
            .order_by(order_by)
            .first()
        )

    async def exists(self, **filters: Any) -> bool:
        return await self._qs().filter(**filters).exists()

    async def count(self, **filters: Any) -> int:
        return await self._qs().filter(**filters).count()

    async def list(
        self,
        *,
        filters: dict[str, Any] | None = None,
        order_by: str | Sequence[str] | None = None,
        offset: int | None = None,
        limit: int | None = None,
        prefetch_related: Sequence[str] | None = None,
        select_related: Sequence[str] | None = None,
    ) -> list[ModelType]:
        qs = self._qs()
        if filters:
            qs = qs.filter(**filters)
        if select_related:
            qs = qs.select_related(*select_related)
        if prefetch_related:
            qs = qs.prefetch_related(*prefetch_related)
        if order_by:
            if isinstance(order_by, str):
                qs = qs.order_by(order_by)
            else:
                qs = qs.order_by(*order_by)
        if offset:
            qs = qs.offset(offset)
        if limit:
            qs = qs.limit(limit)
        return await qs

    async def create(
        self,
        *,
        obj_in: CreateSchemaType | dict[str, Any],
        returning: bool = True,
    ) -> ModelType:
        data = self._to_dict(obj_in)
        instance = await self.model.create(**data)
        if returning:
            # Ensure we return a fully-loaded instance (e.g., for defaults)
            # Tortoise-ORM version compatibility:
            #   fetch_from_db vs refresh_from_db
            # if hasattr(instance, "fetch_from_db"):
            #     await instance.fetch_from_db()  # type: ignore[attr-defined]
            # elif hasattr(instance, "refresh_from_db"):
            #     await instance.refresh_from_db()  # type: ignore[attr-defined]
            return await self.refresh_from_db(instance)
        return instance

    async def update(
        self,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType | dict[str, Any],
        returning: bool = True,
    ) -> ModelType:
        data = self._to_dict(obj_in)
        for field, value in data.items():
            setattr(db_obj, field, value)
        await db_obj.save()
        if returning:
            # if hasattr(db_obj, "fetch_from_db"):
            #     await db_obj.fetch_from_db()  # type: ignore[attr-defined]
            # elif hasattr(db_obj, "refresh_from_db"):
            #     await db_obj.refresh_from_db()  # type: ignore[attr-defined]
            return await self.refresh_from_db(db_obj)
        return db_obj

    @staticmethod
    async def refresh_from_db(db_obj) -> ModelType:
        if hasattr(db_obj, "fetch_from_db"):
            await db_obj.fetch_from_db()  # type: ignore[attr-defined]
        elif hasattr(db_obj, "refresh_from_db"):
            await db_obj.refresh_from_db()  # type: ignore[attr-defined]
        return db_obj

    async def upsert(
        self,
        *,
        filters: dict[str, Any],
        create_data: CreateSchemaType | dict[str, Any],
        update_data: UpdateSchemaType | dict[str, Any] | None = None,
    ) -> tuple[ModelType, bool]:
        """Get or create; if exists, optionally update.
        Returns (obj, created)."""
        obj = await self._qs().filter(**filters).first()
        if obj:
            if update_data is not None:
                obj = await self.update(db_obj=obj, obj_in=update_data)
            return obj, False
        create_payload = {**filters, **self._to_dict(create_data)}
        created = await self.create(obj_in=create_payload)
        return created, True

    async def remove(self, *, id: Any) -> bool:
        """Remove by pk. If soft-delete configured, performs a soft delete.

        Returns True if a row was affected, False otherwise.
        """
        if self.soft_delete_field:
            obj = await self.get(id)
            if not obj:
                return False
            setattr(obj, self.soft_delete_field, self.soft_delete_value)
            await obj.save()
            return True
        # hard delete
        deleted = await self.model.filter(id=id).delete()
        return deleted > 0

    async def delete_where(self, **filters: Any) -> int:
        """Hard delete matching records. Returns number of rows deleted.
        Useful for cleanup tasks. For soft-delete, use list()+update per object.
        """
        return await self.model.filter(**filters).delete()
