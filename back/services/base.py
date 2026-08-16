from abc import ABC
from typing import Any, Generic, TypeVar

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from db import Base
from exceptions import NotFoundError
from repositories import BaseRepository

RepositoryType = TypeVar('RepositoryType', bound=BaseRepository[Any])
ModelType = TypeVar('ModelType', bound=Base)


class BaseService(ABC, Generic[RepositoryType, ModelType]):
    repo: type[RepositoryType]

    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session
        self.repository: RepositoryType = self.repo(session)

    async def _get_or_raise(self, obj: ModelType | None) -> ModelType:
        if not obj:
            raise NotFoundError()
        return obj

    async def add(self, obj) -> ModelType:
        return await self.repository.add(obj)

    async def get(self, obj_id: int) -> ModelType | None:
        return await self.repository.get(obj_id)

    async def get_by(self, **kwargs) -> ModelType | None:
        return await self.repository.get_by(**kwargs)

    async def get_by_model(self, model: ModelType) -> ModelType | None:
        return await self.repository.get_by_model(model)

    async def get_all(self, offset: int = 0) -> list[ModelType | None]:
        return await self.repository.get_all(offset)

    async def update(self, obj_id: int, **fields: Any) -> None:
        logger.debug(f"Updating object ID={obj_id} with fields={list(fields.keys())}")
        obj = await self.get(obj_id)

        if not obj:
            logger.warning(f"Cannot update - object not found: ID={obj_id}")
            raise NotFoundError
        if not fields:
            logger.warning("Update failed - no fields provided")
            raise ValueError('No fields to update')

        await self.repository.update(obj, **fields)
        logger.success(f"Object updated successfully: ID={obj_id}")

    async def delete(self, obj: ModelType) -> None:
        logger.info(f"Deleting object: ID={obj.id}, type={type(obj).__name__}")
        await self.repository.delete(obj)
        logger.success(f"Object deleted successfully: ID={obj.id}")
