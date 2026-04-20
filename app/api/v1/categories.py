import uuid

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentSuperuser, DB
from app.core.exceptions import ConflictException, NotFoundException
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=list[CategoryResponse])
async def list_categories(db: DB):
    result = await db.execute(select(Category).order_by(Category.name))
    return list(result.scalars().all())


@router.post("/", response_model=CategoryResponse, status_code=201)
async def create_category(data: CategoryCreate, db: DB, _: CurrentSuperuser):
    existing = await db.execute(
        select(Category).where(
            (Category.name == data.name) | (Category.slug == data.slug)
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictException("Category name or slug already exists")
    category = Category(**data.model_dump())
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: uuid.UUID, db: DB):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise NotFoundException("Category")
    return category


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(category_id: uuid.UUID, data: CategoryUpdate, db: DB, _: CurrentSuperuser):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise NotFoundException("Category")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(category, field, value)
    await db.commit()
    await db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=204)
async def delete_category(category_id: uuid.UUID, db: DB, _: CurrentSuperuser):
    result = await db.execute(select(Category).where(Category.id == category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise NotFoundException("Category")
    await db.delete(category)
    await db.commit()
