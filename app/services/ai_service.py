import json

import anthropic

from app.config import settings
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

MODEL = "claude-sonnet-4-6"


class AIService:
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def _call(self, system: str, prompt: str, max_tokens: int = 1024) -> str:
        message = await self.client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text.strip()

    async def generate_titles(self, request: AIGenerateTitleRequest) -> AIGenerateTitleResponse:
        system = (
            "You are a professional blog editor. Generate compelling, SEO-friendly blog post titles. "
            "Respond ONLY with a valid JSON array of strings, no other text."
        )
        prompt = (
            f"Generate {request.count} title suggestions for a blog post with this content:\n\n"
            f"{request.content[:3000]}\n\n"
            f"Return exactly {request.count} titles as a JSON array."
        )
        raw = await self._call(system, prompt)
        titles = json.loads(raw)
        return AIGenerateTitleResponse(titles=titles[: request.count])

    async def generate_excerpt(self, request: AIGenerateExcerptRequest) -> AIGenerateExcerptResponse:
        system = (
            "You are a professional blog editor. Write concise, engaging excerpts that hook readers. "
            "Respond ONLY with the excerpt text, no other commentary."
        )
        prompt = (
            f"Write a compelling excerpt (max {request.max_length} characters) for this blog post:\n\n"
            f"{request.content[:3000]}"
        )
        excerpt = await self._call(system, prompt, max_tokens=256)
        return AIGenerateExcerptResponse(excerpt=excerpt[: request.max_length])

    async def generate_tags(self, request: AIGenerateTagsRequest) -> AIGenerateTagsResponse:
        system = (
            "You are an SEO expert. Generate relevant, lowercase tags for blog posts. "
            "Respond ONLY with a valid JSON array of strings, no other text."
        )
        prompt = (
            f"Generate {request.count} relevant tags for this blog post.\n\n"
            f"Title: {request.title}\n\n"
            f"Content: {request.content[:2000]}\n\n"
            f"Return exactly {request.count} tags as a JSON array of lowercase strings."
        )
        raw = await self._call(system, prompt)
        tags = json.loads(raw)
        return AIGenerateTagsResponse(tags=tags[: request.count])

    async def improve_content(self, request: AIImproveContentRequest) -> AIImproveContentResponse:
        system = (
            "You are a professional editor. Improve blog content based on instructions. "
            'Respond with valid JSON: {"improved_content": "...", "changes_summary": "..."}'
        )
        prompt = (
            f"Instruction: {request.instruction}\n\n"
            f"Content to improve:\n{request.content[:4000]}\n\n"
            "Return a JSON object with 'improved_content' and 'changes_summary' fields."
        )
        raw = await self._call(system, prompt, max_tokens=2048)
        data = json.loads(raw)
        return AIImproveContentResponse(
            improved_content=data["improved_content"],
            changes_summary=data["changes_summary"],
        )

    async def suggest_category(self, request: AISuggestCategoryRequest) -> AISuggestCategoryResponse:
        system = (
            "You are a content classifier. Suggest the most appropriate category for blog posts. "
            'Respond with valid JSON: {"suggested_category": "...", "confidence": "high|medium|low", "reasoning": "..."}'
        )
        categories_str = ", ".join(request.available_categories)
        prompt = (
            f"Available categories: {categories_str}\n\n"
            f"Blog post title: {request.title}\n\n"
            f"Content preview: {request.content[:1500]}\n\n"
            "Suggest the best category from the available list. "
            "Return a JSON object with 'suggested_category', 'confidence', and 'reasoning' fields."
        )
        raw = await self._call(system, prompt, max_tokens=512)
        data = json.loads(raw)
        return AISuggestCategoryResponse(
            suggested_category=data["suggested_category"],
            confidence=data["confidence"],
            reasoning=data["reasoning"],
        )
