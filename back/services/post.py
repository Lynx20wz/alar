from loguru import logger

from exceptions import PostNotFound
from models import PostModel
from models.LikeModels import LikePostModel
from repositories import PostRepository

from .base import BaseService


class PostService(BaseService[PostRepository, PostModel]):
    repo = PostRepository

    async def get_post(self, post_id: int, user_id: int | None = None) -> PostModel | None:
        logger.debug(f"Fetching post ID={post_id} for user ID={user_id}")
        return await self.repository.get(post_id, user_id)

    async def get_posts(self, offset: int = 0, user_id: int | None = None) -> list[PostModel]:
        logger.debug(f"Fetching posts with offset={offset} for user ID={user_id}")
        return await self.repository.get_all(offset, user_id)

    async def change_like_status(self, post_id: int, user_id: int) -> bool:
        """Adds or removes a like from this user, depending on the current status.

        Args:
            post_id (int): id of the post whose status needs to be changed
            user_id (int): id of the user who is changing the status

        Returns:
            bool: the new status
        """
        logger.debug(f"Changing like status for post ID={post_id} by user ID={user_id}")
        post = await self.get_post(post_id)

        if not post:
            logger.warning(f"Cannot change like - post not found: ID={post_id}")
            raise PostNotFound(object_id=post_id)

        like = LikePostModel(post_id=post_id, user_id=user_id)

        if post.is_liked:
            await self.repository.delete_like(like)
            logger.info(f"User ID={user_id} unliked post ID={post_id}")
        else:
            await self.repository.add_like(like)
            logger.info(f"User ID={user_id} liked post ID={post_id}")

        post.is_liked = not post.is_liked
        return post.is_liked
