import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.post import PostStatus
from app.schemas.category import CategoryResponse
from app.schemas.tag import TagResponse
from app.schemas.user import UserResponse


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=270)
    excerpt: str | None = Field(default=None, max_length=500)
    content: str = Field(min_length=1)
    status: PostStatus = PostStatus.draft
    category_id: uuid.UUID | None = None

    @field_validator("slug")
    @classmethod
    def slug_format(cls, v: str) -> str:
        if not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Slug must contain only letters, numbers, hyphens, and underscores")
        return v.lower()


class PostCreate(PostBase):
    tag_ids: list[uuid.UUID] = []


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=270)
    excerpt: str | None = Field(default=None, max_length=500)
    content: str | None = Field(default=None, min_length=1)
    status: PostStatus | None = None
    category_id: uuid.UUID | None = None
    tag_ids: list[uuid.UUID] | None = None


class PostResponse(PostBase):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    author_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    author: UserResponse
    category: CategoryResponse | None
    tags: list[TagResponse]


class PostSummary(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    title: str
    slug: str
    excerpt: str | None
    status: PostStatus
    author_id: uuid.UUID
    category_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
