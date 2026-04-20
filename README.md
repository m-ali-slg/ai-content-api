# AI Content API

A production-ready FastAPI blog content management API with AI-powered writing assistance via Anthropic Claude.

## Features

- **JWT Auth** — register, login, access/refresh token flow
- **Blog Posts** — full CRUD with status workflow (`draft` → `published` → `archived`), search, and filters
- **Categories & Tags** — full CRUD with slug validation and many-to-many post relationships
- **AI Endpoints** — powered by Claude (`claude-sonnet-4-6`):
  - Generate title suggestions
  - Auto-generate excerpts
  - Suggest relevant tags
  - Improve content quality
  - Suggest best-fit category
- **UUID primary keys** — on all resources
- **Pagination** — generic paginated responses with total page count
- **Fully async** — SQLAlchemy 2.0 async + asyncpg + AsyncAnthropic client

## Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL 16 + asyncpg |
| Migrations | Alembic |
| Auth | python-jose (JWT) + passlib (bcrypt) |
| AI | Anthropic Python SDK (async) |
| Validation | Pydantic v2 |
| Runtime | Python 3.12 |

## Quick Start

### With Docker

```bash
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY and a strong SECRET_KEY
docker compose up -d
docker compose exec api alembic upgrade head
```

API available at `http://localhost:8000`
Docs at `http://localhost:8000/docs`

### Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your database URL and API key

alembic upgrade head
uvicorn app.main:app --reload
```

## API Endpoints

### Auth
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Get tokens (form data) |
| POST | `/api/v1/auth/refresh` | Refresh access token |

### Posts
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/posts/` | List posts (paginated, filterable by status/category/author/tag/search) |
| POST | `/api/v1/posts/` | Create post (auth required) |
| GET | `/api/v1/posts/slug/{slug}` | Get post by slug |
| GET | `/api/v1/posts/{id}` | Get post by UUID |
| PATCH | `/api/v1/posts/{id}` | Update post (auth required, owner or superuser) |
| DELETE | `/api/v1/posts/{id}` | Delete post (auth required, owner or superuser) |

### Categories
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/categories/` | List all categories |
| POST | `/api/v1/categories/` | Create category (superuser) |
| GET | `/api/v1/categories/{id}` | Get category |
| PATCH | `/api/v1/categories/{id}` | Update category (superuser) |
| DELETE | `/api/v1/categories/{id}` | Delete category (superuser) |

### Tags
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/tags/` | List all tags |
| POST | `/api/v1/tags/` | Create tag (superuser) |
| GET | `/api/v1/tags/{id}` | Get tag |
| PATCH | `/api/v1/tags/{id}` | Update tag (superuser) |
| DELETE | `/api/v1/tags/{id}` | Delete tag (superuser) |

### AI (auth required)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/ai/generate-titles` | Generate title suggestions |
| POST | `/api/v1/ai/generate-excerpt` | Generate excerpt |
| POST | `/api/v1/ai/generate-tags` | Suggest tags |
| POST | `/api/v1/ai/improve-content` | Improve writing quality |
| POST | `/api/v1/ai/suggest-category` | Suggest best category |

## Environment Variables

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/ai_content_db
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ANTHROPIC_API_KEY=sk-ant-...
APP_ENV=development
DEBUG=true
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]
```

## Project Structure

```
app/
├── main.py              # FastAPI app, middleware, lifespan
├── config.py            # Settings (pydantic-settings)
├── database.py          # Async engine, session, TimestampMixin
├── models/              # SQLAlchemy ORM models (UUID PKs)
│   ├── user.py
│   ├── post.py
│   ├── category.py
│   └── tag.py
├── schemas/             # Pydantic v2 request/response schemas
├── api/v1/              # Route handlers
│   ├── auth.py
│   ├── posts.py
│   ├── categories.py
│   ├── tags.py
│   ├── users.py
│   └── ai.py
├── services/            # Business logic layer
│   ├── auth_service.py
│   ├── post_service.py
│   └── ai_service.py
├── core/                # Security utilities, exception classes
└── utils/               # Generic pagination helpers
```
