import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(min_length=1, max_length=110)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("slug")
    @classmethod
    def slug_format(cls, v: str) -> str:
        if not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Slug must contain only letters, numbers, hyphens, and underscores")
        return v.lower()


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    slug: str | None = Field(default=None, min_length=1, max_length=110)
    description: str | None = Field(default=None, max_length=500)


class CategoryResponse(CategoryBase):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    created_at: datetime
