from fastapi import APIRouter

from app.api.v1 import ai, auth, categories, posts, tags, users

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router)
router.include_router(users.router)
router.include_router(posts.router)
router.include_router(categories.router)
router.include_router(tags.router)
router.include_router(ai.router)
