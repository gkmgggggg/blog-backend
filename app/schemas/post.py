from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from app.models.post import PostStatus


class AuthorOut(BaseModel):
    id: str
    name: str
    avatar: str
    bio: str

    class Config:
        from_attributes = True


class PostResponse(BaseModel):
    id: str
    title: str
    slug: str
    excerpt: str
    content: str
    cover_image: Optional[str]
    author: AuthorOut
    tags: List[str]
    category: str
    status: PostStatus
    reading_time: int
    views: int
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime]

    class Config:
        from_attributes = True


class PostCreate(BaseModel):
    title: str
    slug: Optional[str] = None
    excerpt: str = ""
    content: str
    cover_image: Optional[str] = None
    tags: List[str] = []
    category: str
    status: PostStatus = PostStatus.DRAFT


class PostUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    excerpt: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    status: Optional[PostStatus] = None
