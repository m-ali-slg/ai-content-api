from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.schemas.ai import (
    AIGenerateExcerptRequest,
    AIGenerateExcerptResponse,
    AIGenerateTagsRequest,
    AIGenerateTagsResponse,
    AIGenerateTitleRequest,
    AIGenerateTitleResponse,
    AIImproveContentRequest,
    AIImproveContentResponse,
    AISuggestCategoryRequest,
    AISuggestCategoryResponse,
)
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["ai"])


def get_ai_service() -> AIService:
    return AIService()


@router.post("/generate-titles", response_model=AIGenerateTitleResponse)
async def generate_titles(request: AIGenerateTitleRequest, _: CurrentUser):
    return await get_ai_service().generate_titles(request)


@router.post("/generate-excerpt", response_model=AIGenerateExcerptResponse)
async def generate_excerpt(request: AIGenerateExcerptRequest, _: CurrentUser):
    return await get_ai_service().generate_excerpt(request)


@router.post("/generate-tags", response_model=AIGenerateTagsResponse)
async def generate_tags(request: AIGenerateTagsRequest, _: CurrentUser):
    return await get_ai_service().generate_tags(request)


@router.post("/improve-content", response_model=AIImproveContentResponse)
async def improve_content(request: AIImproveContentRequest, _: CurrentUser):
    return await get_ai_service().improve_content(request)


@router.post("/suggest-category", response_model=AISuggestCategoryResponse)
async def suggest_category(request: AISuggestCategoryRequest, _: CurrentUser):
    return await get_ai_service().suggest_category(request)
