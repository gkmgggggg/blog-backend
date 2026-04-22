from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session
from app.deps.auth import get_current_user
from app.models.post import PostStatus
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate, PostResponse
from app.schemas.common import ApiResponse, Meta
from app import services
import math

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/archives")
async def get_archives(session: AsyncSession = Depends(get_session)):
    data = await services.post_service.get_archives(session)
    return ApiResponse(data=data)


@router.get("/slug/{slug}", response_model=ApiResponse[PostResponse])
async def get_post_by_slug(slug: str, session: AsyncSession = Depends(get_session)):
    post = await services.post_service.get_post_by_slug(slug, session)
    if not post:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data=post)


@router.get("", response_model=ApiResponse)
async def get_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[PostStatus] = None,
    tag: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
):
    include_drafts = status == PostStatus.DRAFT
    posts, total = await services.post_service.get_posts(
        session, page, page_size, status, tag, category, search, include_drafts
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    return ApiResponse(
        data=[PostResponse.model_validate(p) for p in posts],
        meta=Meta(page=page, page_size=page_size, total=total, total_pages=total_pages),
    )


@router.get("/{post_id}", response_model=ApiResponse[PostResponse])
async def get_post(post_id: str, session: AsyncSession = Depends(get_session)):
    post = await services.post_service.get_post_by_id(post_id, session)
    if not post:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data=post)


@router.post("", response_model=ApiResponse[PostResponse], status_code=201)
async def create_post(
    data: PostCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    # Use admin author id (first author in DB) or create from user
    from sqlmodel import select
    from app.models.author import Author
    result = await session.exec(select(Author).limit(1))
    author = result.first()
    if not author:
        raise HTTPException(500, detail={"code": "NO_AUTHOR", "message": "请先初始化作者数据"})
    post = await services.post_service.create_post(data, author.id, session)
    return ApiResponse(data=post)


@router.put("/{post_id}", response_model=ApiResponse[PostResponse])
async def update_post(
    post_id: str,
    data: PostUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    post = await services.post_service.update_post(post_id, data, session)
    if not post:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data=post)


@router.delete("/{post_id}")
async def delete_post(
    post_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    ok = await services.post_service.delete_post(post_id, session)
    if not ok:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data={"deleted": True})


@router.patch("/{post_id}/publish", response_model=ApiResponse[PostResponse])
async def publish_post(
    post_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    post = await services.post_service.publish_post(post_id, session)
    if not post:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data=post)


@router.patch("/{post_id}/unpublish", response_model=ApiResponse[PostResponse])
async def unpublish_post(
    post_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    post = await services.post_service.unpublish_post(post_id, session)
    if not post:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data=post)


@router.patch("/{post_id}/views")
async def increment_views(post_id: str, session: AsyncSession = Depends(get_session)):
    views = await services.post_service.increment_views(post_id, session)
    if views is None:
        raise HTTPException(404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return ApiResponse(data={"views": views})
