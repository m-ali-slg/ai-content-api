import uuid

from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import CurrentSuperuser, DB
from app.core.exceptions import ConflictException, NotFoundException
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagResponse

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/", response_model=list[TagResponse])
async def list_tags(db: DB):
    result = await db.execute(select(Tag).order_by(Tag.name))
    return list(result.scalars().all())


@router.post("/", response_model=TagResponse, status_code=201)
async def create_tag(data: TagCreate, db: DB, _: CurrentSuperuser):
    existing = await db.execute(
        select(Tag).where((Tag.name == data.name) | (Tag.slug == data.slug))
    )
    if existing.scalar_one_or_none():
        raise ConflictException("Tag name or slug already exists")
    tag = Tag(**data.model_dump())
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag


@router.get("/{tag_id}", response_model=TagResponse)
async def get_tag(tag_id: uuid.UUID, db: DB):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise NotFoundException("Tag")
    return tag


@router.patch("/{tag_id}", response_model=TagResponse)
async def update_tag(tag_id: uuid.UUID, data: TagCreate, db: DB, _: CurrentSuperuser):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise NotFoundException("Tag")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(tag, field, value)
    await db.commit()
    await db.refresh(tag)
    return tag


@router.delete("/{tag_id}", status_code=204)
async def delete_tag(tag_id: uuid.UUID, db: DB, _: CurrentSuperuser):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise NotFoundException("Tag")
    await db.delete(tag)
    await db.commit()
