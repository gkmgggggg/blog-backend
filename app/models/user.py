from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str

    created_at: datetime = Field(default_factory=datetime.utcnow)
    refresh_tokens: List["RefreshToken"] = Relationship(back_populates="user")


class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: str = Field(primary_key=True)
    token: str = Field(unique=True, index=True)
    user_id: str = Field(foreign_key="users.id")
    user: Optional[User] = Relationship(back_populates="refresh_tokens")
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
