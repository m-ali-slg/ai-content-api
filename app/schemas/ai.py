from pydantic import BaseModel, Field


class AIGenerateTitleRequest(BaseModel):
    content: str = Field(min_length=50, max_length=10000)
    count: int = Field(default=3, ge=1, le=10)


class AIGenerateTitleResponse(BaseModel):
    titles: list[str]


class AIGenerateExcerptRequest(BaseModel):
    content: str = Field(min_length=50, max_length=10000)
    max_length: int = Field(default=200, ge=50, le=500)


class AIGenerateExcerptResponse(BaseModel):
    excerpt: str


class AIGenerateTagsRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=50, max_length=10000)
    count: int = Field(default=5, ge=1, le=20)


class AIGenerateTagsResponse(BaseModel):
    tags: list[str]


class AIImproveContentRequest(BaseModel):
    content: str = Field(min_length=50, max_length=10000)
    instruction: str = Field(
        default="Improve clarity, grammar, and flow while preserving the original meaning.",
        max_length=500,
    )


class AIImproveContentResponse(BaseModel):
    improved_content: str
    changes_summary: str


class AISuggestCategoryRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=50, max_length=10000)
    available_categories: list[str] = Field(min_length=1)


class AISuggestCategoryResponse(BaseModel):
    suggested_category: str
    confidence: str
    reasoning: str
