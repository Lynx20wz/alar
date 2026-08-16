from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from exceptions import CommentNotFound, PostNotFound
from models import CommentModel
from repositories import CommentRepository

from .base import BaseService
from .post import PostService


class CommentService(BaseService[CommentRepository, CommentModel]):
    repo = CommentRepository

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.post_service: PostService = PostService(session)

    async def get_comment(self, comment_id: int) -> CommentModel | None:
        logger.debug(f"Fetching comment ID={comment_id}")
        return await self.repository.get(comment_id)

    async def add_comment(self, comment: CommentModel) -> CommentModel:
        logger.debug(f"Adding comment to post ID={comment.post_id} by author ID={comment.author_id}")
        post = await self.post_service.get_post(comment.post_id)  # check if post exists

        if not post:
            logger.warning(f"Cannot add comment - post not found: ID={comment.post_id}")
            raise PostNotFound(object_id=comment.post_id)

        result = await self.repository.add(comment)
        logger.success(f"Comment added successfully: ID={result.id} to post ID={comment.post_id}")
        return result
