from typing import override

from loguru import logger
from passlib.hash import sha256_crypt

from exceptions import NotCorrectPassword, UserAlreadyExists, UserNotFound
from models import UserModel
from repositories import UserRepository
from schemas import UserRegisterSchema

from .base import BaseService


class UserService(BaseService[UserRepository, UserModel]):
    repo = UserRepository

    @override
    async def add(self, obj: UserRegisterSchema) -> UserModel:
        logger.debug(f"Attempting to register user: {obj.username}")
        user = await self.get_user_by_username(obj.username)

        if user:
            logger.warning(f"Registration failed - user already exists: {obj.username}")
            raise UserAlreadyExists(object_id=user.id)

        password_hash = await self.generate_password_hash(obj.password)

        user_model = UserModel(
            username=obj.username,
            email=obj.email,
            password_hash=password_hash,
            banner=await obj.banner.read() if obj.banner else None,
            avatar=await obj.avatar.read() if obj.avatar else None,
        )

        result = await self.repository.add(user_model)
        logger.success(f"User registered successfully: {obj.username} (id={result.id})")
        return result

    async def get_user_by_id(self, user_id: int) -> UserModel | None:
        logger.debug(f"Fetching user by ID: {user_id}")
        return await self.repository.get(user_id)

    async def get_user_by_username(self, username: str) -> UserModel | None:
        logger.debug(f"Fetching user by username: {username}")
        return await self.repository.get_by_username(username)

    async def login(self, username: str, password: str) -> UserModel:
        logger.debug(f"Login attempt for user: {username}")
        user = await self.get_user_by_username(username)

        if user is None:
            logger.warning(f"Login failed - user not found: {username}")
            raise UserNotFound(username=username)

        if not await self.check_password(user, password):
            logger.warning(f"Login failed - incorrect password for user: {username}")
            raise NotCorrectPassword()

        logger.success(f"User logged in successfully: {username}")
        return user

    async def generate_password_hash(self, password: str) -> str:
        return sha256_crypt.hash(password)

    async def check_password(self, user: UserModel, password: str) -> bool:
        if sha256_crypt.verify(password, user.password_hash):
            return True

        return False

    async def get_follows(self, user_id: int) -> LikesInfo:
        logger.debug(f"Fetching follows for user ID: {user_id}")
        user = await self.get_user_by_id(user_id)

        if user is None:
            logger.warning(f"Cannot fetch follows - user not found: {user_id}")
            raise UserNotFound(object_id=user_id)

        return LikesInfo(
            type=LikesType.users,
            total=len(user.like_users_relations),
            objects=[relation.liked_user for relation in user.like_users_relations],
        )

    async def get_followers(self, user_id: int) -> LikesInfo:
        logger.debug(f"Fetching followers for user ID: {user_id}")
        user = await self.get_user_by_id(user_id)

        if user is None:
            logger.warning(f"Cannot fetch followers - user not found: {user_id}")
            raise UserNotFound(object_id=user_id)

        return LikesInfo(
            type=LikesType.users,
            total=len(user.like_by_users_relations),
            objects=[relation.user for relation in user.like_by_users_relations],
        )

    async def get_liked_posts(self, user_id: int) -> LikesInfo:
        logger.debug(f"Fetching liked posts for user ID: {user_id}")
        user = await self.get_user_by_id(user_id)

        if user is None:
            logger.warning(f"Cannot fetch liked posts - user not found: {user_id}")
            raise UserNotFound(object_id=user_id)

        return LikesInfo(
            type=LikesType.posts,
            total=len(user.like_posts_relations),
            objects=[relation.post for relation in user.like_posts_relations],
        )

    async def check_exists(self, username: str) -> bool:
        logger.debug(f"Checking if user exists: {username}")
        return await self.get_user_by_username(username) is not None
