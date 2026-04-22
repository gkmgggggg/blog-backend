from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.post import Post


class Author(SQLModel, table=True):
    __tablename__ = "authors"

    id: str = Field(primary_key=True)
    name: str
    avatar: str
    bio: str = Field(default="")

    posts: List["Post"] = Relationship(back_populates="author")
