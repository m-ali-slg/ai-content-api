import uuid
from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DB
from app.models.post import PostStatus
from app.schemas.post import PostCreate, PostResponse, PostSummary, PostUpdate
from app.services.post_service import PostService
from app.utils.pagination import PaginatedResponse, PaginationParams

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/", response_model=PaginatedResponse[PostSummary])
async def list_posts(
    db: DB,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    status: PostStatus | None = None,
    category_id: uuid.UUID | None = None,
    author_id: uuid.UUID | None = None,
    tag_id: uuid.UUID | None = None,
    search: Annotated[str | None, Query(max_length=100)] = None,
):
    service = PostService(db)
    params = PaginationParams(page=page, page_size=page_size)
    posts, total = await service.list_posts(
        params,
        status=status,
        category_id=category_id,
        author_id=author_id,
        tag_id=tag_id,
        search=search,
    )
    return PaginatedResponse.create(items=posts, total=total, params=params)


@router.post("/", response_model=PostResponse, status_code=201)
async def create_post(data: PostCreate, db: DB, current_user: CurrentUser):
    service = PostService(db)
    return await service.create(data, current_user)


@router.get("/slug/{slug}", response_model=PostResponse)
async def get_post_by_slug(slug: str, db: DB):
    service = PostService(db)
    return await service.get_by_slug(slug)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: uuid.UUID, db: DB):
    service = PostService(db)
    return await service.get_by_id(post_id)


@router.patch("/{post_id}", response_model=PostResponse)
async def update_post(post_id: uuid.UUID, data: PostUpdate, db: DB, current_user: CurrentUser):
    service = PostService(db)
    return await service.update(post_id, data, current_user)


@router.delete("/{post_id}", status_code=204)
async def delete_post(post_id: uuid.UUID, db: DB, current_user: CurrentUser):
    service = PostService(db)
    await service.delete(post_id, current_user)
