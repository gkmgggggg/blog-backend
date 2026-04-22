from enum import Enum
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON

if TYPE_CHECKING:
    from app.models.author import Author


class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


class Post(SQLModel, table=True):
    __tablename__ = "posts"

    id: str = Field(primary_key=True)
    title: str
    slug: str = Field(unique=True, index=True)
    excerpt: str = Field(default="")
    content: str
    cover_image: Optional[str] = None

    author_id: str = Field(foreign_key="authors.id")
    author: Optional["Author"] = Relationship(back_populates="posts")

    tags: List[str] = Field(default=[], sa_column=Column(JSON))
    category: str = Field(index=True)
    status: PostStatus = Field(default=PostStatus.DRAFT, index=True)
    reading_time: int = Field(default=1)
    views: int = Field(default=0)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: Optional[datetime] = None
