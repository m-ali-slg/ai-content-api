import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.post import Post, PostStatus
from app.models.tag import Tag, post_tags
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate
from app.utils.pagination import PaginationParams


class PostService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_tags(self, tag_ids: list[uuid.UUID]) -> list[Tag]:
        if not tag_ids:
            return []
        result = await self.db.execute(select(Tag).where(Tag.id.in_(tag_ids)))
        return list(result.scalars().all())

    async def _load_post(self, post_id: uuid.UUID) -> Post:
        result = await self.db.execute(
            select(Post)
            .options(
                selectinload(Post.author),
                selectinload(Post.category),
                selectinload(Post.tags),
            )
            .where(Post.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            raise NotFoundException("Post")
        return post

    async def create(self, data: PostCreate, author: User) -> Post:
        tags = await self._get_tags(data.tag_ids)
        post = Post(
            title=data.title,
            slug=data.slug,
            excerpt=data.excerpt,
            content=data.content,
            status=data.status,
            category_id=data.category_id,
            author_id=author.id,
            tags=tags,
        )
        self.db.add(post)
        await self.db.commit()
        return await self._load_post(post.id)

    async def get_by_id(self, post_id: uuid.UUID) -> Post:
        return await self._load_post(post_id)

    async def get_by_slug(self, slug: str) -> Post:
        result = await self.db.execute(
            select(Post)
            .options(
                selectinload(Post.author),
                selectinload(Post.category),
                selectinload(Post.tags),
            )
            .where(Post.slug == slug)
        )
        post = result.scalar_one_or_none()
        if not post:
            raise NotFoundException("Post")
        return post

    async def list_posts(
        self,
        params: PaginationParams,
        status: PostStatus | None = None,
        category_id: uuid.UUID | None = None,
        author_id: uuid.UUID | None = None,
        tag_id: uuid.UUID | None = None,
        search: str | None = None,
    ) -> tuple[list[Post], int]:
        query = select(Post)
        count_query = select(func.count(Post.id))

        if status:
            query = query.where(Post.status == status)
            count_query = count_query.where(Post.status == status)
        if category_id:
            query = query.where(Post.category_id == category_id)
            count_query = count_query.where(Post.category_id == category_id)
        if author_id:
            query = query.where(Post.author_id == author_id)
            count_query = count_query.where(Post.author_id == author_id)
        if tag_id:
            tag_filter = Post.id.in_(
                select(post_tags.c.post_id).where(post_tags.c.tag_id == tag_id)
            )
            query = query.where(tag_filter)
            count_query = count_query.where(tag_filter)
        if search:
            search_filter = or_(
                Post.title.ilike(f"%{search}%"),
                Post.excerpt.ilike(f"%{search}%"),
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = (
            query.order_by(Post.created_at.desc())
            .offset(params.offset)
            .limit(params.limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def update(self, post_id: uuid.UUID, data: PostUpdate, current_user: User) -> Post:
        post = await self._load_post(post_id)
        if post.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException()

        update_data = data.model_dump(exclude_unset=True)
        tag_ids = update_data.pop("tag_ids", None)

        for field, value in update_data.items():
            setattr(post, field, value)

        if tag_ids is not None:
            post.tags = await self._get_tags(tag_ids)

        await self.db.commit()
        return await self._load_post(post_id)

    async def delete(self, post_id: uuid.UUID, current_user: User) -> None:
        post = await self._load_post(post_id)
        if post.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException()
        await self.db.delete(post)
        await self.db.commit()
