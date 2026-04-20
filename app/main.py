from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router
from app.config import settings
from app.core.exceptions import AppException, app_exception_handler
from app.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(
    title="AI Content API",
    description=(
        "A production-ready blog content management API with AI-powered writing assistance "
        "via Anthropic Claude. Features JWT auth, full post CRUD, categories, tags, "
        "and five AI endpoints for title generation, excerpts, tags, content improvement, "
        "and category suggestion."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppException, app_exception_handler)

app.include_router(router)


@app.get("/health", tags=["health"])
async def health_check():
    return {
        "status": "ok",
        "version": app.version,
        "environment": settings.APP_ENV,
    }
