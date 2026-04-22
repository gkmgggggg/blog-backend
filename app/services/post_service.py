from typing import Optional, Tuple, List
from datetime import datetime
from sqlmodel import select, func, or_
from sqlmodel.ext.asyncio.session import AsyncSession
from nanoid import generate as nanoid
from app.models.post import Post, PostStatus
from app.models.author import Author
from app.schemas.post import PostCreate, PostUpdate
from app.utils.slugify import slugify
from app.utils.reading_time import calc_reading_time


async def ensure_unique_slug(slug: str, session: AsyncSession, exclude_id: Optional[str] = None) -> str:
    candidate, suffix = slug, 0
    while True:
        result = await session.exec(select(Post).where(Post.slug == candidate))
        existing = result.first()
        if not existing or existing.id == exclude_id:
            return candidate
        suffix += 1
        candidate = f"{slug}-{suffix}"


async def get_posts(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    status: Optional[PostStatus] = None,
    tag: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    include_drafts: bool = False,
) -> Tuple[List[Post], int]:
    query = select(Post)

    if not include_drafts:
        query = query.where(Post.status == PostStatus.PUBLISHED)
    elif status:
        query = query.where(Post.status == status)

    if category:
        query = query.where(Post.category == category)

    if search:
        q = f"%{search}%"
        query = query.where(or_(Post.title.ilike(q), Post.excerpt.ilike(q)))

    count_query = select(func.count()).select_from(query.subquery())
    total = await session.scalar(count_query) or 0

    query = query.order_by(Post.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await session.exec(query)
    posts = result.all()

    # Filter by tag in Python (JSON array compatibility for SQLite)
    if tag:
        posts = [p for p in posts if tag in (p.tags or [])]
        total = len(posts)

    # Eagerly load authors
    for post in posts:
        if post.author_id:
            author_result = await session.exec(select(Author).where(Author.id == post.author_id))
            post.author = author_result.first()

    return posts, total


async def get_post_by_id(post_id: str, session: AsyncSession) -> Optional[Post]:
    result = await session.exec(select(Post).where(Post.id == post_id))
    post = result.first()
    if post:
        author_result = await session.exec(select(Author).where(Author.id == post.author_id))
        post.author = author_result.first()
    return post


async def get_post_by_slug(slug: str, session: AsyncSession) -> Optional[Post]:
    result = await session.exec(select(Post).where(Post.slug == slug))
    post = result.first()
    if post:
        author_result = await session.exec(select(Author).where(Author.id == post.author_id))
        post.author = author_result.first()
    return post


async def create_post(data: PostCreate, author_id: str, session: AsyncSession) -> Post:
    slug = await ensure_unique_slug(
        data.slug or slugify(data.title), session
    )
    now = datetime.utcnow()
    post = Post(
        id=nanoid(),
        title=data.title,
        slug=slug,
        excerpt=data.excerpt,
        content=data.content,
        cover_image=data.cover_image,
        author_id=author_id,
        tags=data.tags,
        category=data.category,
        status=data.status,
        reading_time=calc_reading_time(data.content),
        views=0,
        created_at=now,
        updated_at=now,
        published_at=now if data.status == PostStatus.PUBLISHED else None,
    )
    session.add(post)
    await session.commit()
    await session.refresh(post)
    return await get_post_by_id(post.id, session)


async def update_post(post_id: str, data: PostUpdate, session: AsyncSession) -> Optional[Post]:
    post = await get_post_by_id(post_id, session)
    if not post:
        return None

    update_data = data.model_dump(exclude_unset=True)
    now = datetime.utcnow()

    if "title" in update_data and "slug" not in update_data:
        update_data["slug"] = await ensure_unique_slug(slugify(update_data["title"]), session, post_id)
    elif "slug" in update_data:
        update_data["slug"] = await ensure_unique_slug(update_data["slug"], session, post_id)

    if "content" in update_data:
        update_data["reading_time"] = calc_reading_time(update_data["content"])

    if update_data.get("status") == PostStatus.PUBLISHED and post.status != PostStatus.PUBLISHED:
        update_data["published_at"] = now
    elif update_data.get("status") == PostStatus.DRAFT:
        update_data["published_at"] = None

    for key, value in update_data.items():
        setattr(post, key, value)
    post.updated_at = now

    session.add(post)
    await session.commit()
    await session.refresh(post)
    return await get_post_by_id(post.id, session)


async def delete_post(post_id: str, session: AsyncSession) -> bool:
    post = await get_post_by_id(post_id, session)
    if not post:
        return False
    await session.delete(post)
    await session.commit()
    return True


async def publish_post(post_id: str, session: AsyncSession) -> Optional[Post]:
    post = await get_post_by_id(post_id, session)
    if not post:
        return None
    now = datetime.utcnow()
    post.status = PostStatus.PUBLISHED
    post.published_at = now
    post.updated_at = now
    session.add(post)
    await session.commit()
    return await get_post_by_id(post_id, session)


async def unpublish_post(post_id: str, session: AsyncSession) -> Optional[Post]:
    post = await get_post_by_id(post_id, session)
    if not post:
        return None
    post.status = PostStatus.DRAFT
    post.published_at = None
    post.updated_at = datetime.utcnow()
    session.add(post)
    await session.commit()
    return await get_post_by_id(post_id, session)


async def increment_views(post_id: str, session: AsyncSession) -> Optional[int]:
    post = await get_post_by_id(post_id, session)
    if not post:
        return None
    post.views += 1
    session.add(post)
    await session.commit()
    return post.views


async def get_all_tags(session: AsyncSession) -> List[dict]:
    result = await session.exec(
        select(Post.tags).where(Post.status == PostStatus.PUBLISHED)
    )
    counter: dict = {}
    for tags in result.all():
        for tag in (tags or []):
            counter[tag] = counter.get(tag, 0) + 1
    return [{"tag": k, "count": v} for k, v in sorted(counter.items(), key=lambda x: -x[1])]


async def get_stats(session: AsyncSession) -> dict:
    total = await session.scalar(select(func.count(Post.id))) or 0
    published = await session.scalar(
        select(func.count(Post.id)).where(Post.status == PostStatus.PUBLISHED)
    ) or 0
    draft = await session.scalar(
        select(func.count(Post.id)).where(Post.status == PostStatus.DRAFT)
    ) or 0
    total_views = await session.scalar(select(func.sum(Post.views))) or 0
    return {
        "total_posts": total,
        "published_count": published,
        "draft_count": draft,
        "total_views": int(total_views),
    }


async def get_archives(session: AsyncSession) -> List[dict]:
    result = await session.exec(
        select(Post).where(Post.status == PostStatus.PUBLISHED, Post.published_at.isnot(None))
        .order_by(Post.published_at.desc())
    )
    posts = result.all()

    grouped: dict = {}
    for post in posts:
        year = post.published_at.year
        if year not in grouped:
            grouped[year] = []
        if post.author_id:
            author_result = await session.exec(select(Author).where(Author.id == post.author_id))
            post.author = author_result.first()
        grouped[year].append(post)

    return [{"year": year, "posts": ps} for year, ps in sorted(grouped.items(), reverse=True)]
