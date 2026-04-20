import uuid

from pydantic import BaseModel, Field, field_validator


class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    slug: str = Field(min_length=1, max_length=60)

    @field_validator("slug")
    @classmethod
    def slug_format(cls, v: str) -> str:
        if not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Slug must contain only letters, numbers, hyphens, and underscores")
        return v.lower()

    @field_validator("name")
    @classmethod
    def name_lowercase(cls, v: str) -> str:
        return v.lower()


class TagCreate(TagBase):
    pass


class TagResponse(TagBase):
    model_config = {"from_attributes": True}

    id: uuid.UUID
