from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from nanoid import generate as nanoid
from app.config import settings
from app.models.user import User, RefreshToken

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode(
        {"sub": user_id, "exp": expire},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


async def authenticate_user(email: str, password: str, session: AsyncSession) -> Optional[User]:
    result = await session.exec(select(User).where(User.email == email))
    user = result.first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


async def create_refresh_token(user_id: str, session: AsyncSession) -> str:
    token = nanoid(size=64)
    expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    rt = RefreshToken(id=nanoid(), token=token, user_id=user_id, expires_at=expires_at)
    session.add(rt)
    await session.commit()
    return token


async def rotate_refresh_token(old_token: str, session: AsyncSession) -> Optional[tuple[str, str]]:
    result = await session.exec(select(RefreshToken).where(RefreshToken.token == old_token))
    rt = result.first()
    if not rt or rt.expires_at < datetime.utcnow():
        return None
    await session.delete(rt)
    new_refresh = await create_refresh_token(rt.user_id, session)
    new_access = create_access_token(rt.user_id)
    return new_access, new_refresh


async def revoke_refresh_token(token: str, session: AsyncSession) -> bool:
    result = await session.exec(select(RefreshToken).where(RefreshToken.token == token))
    rt = result.first()
    if not rt:
        return False
    await session.delete(rt)
    await session.commit()
    return True


async def ensure_admin_user(session: AsyncSession):
    result = await session.exec(select(User).where(User.email == settings.admin_email))
    if not result.first():
        user = User(
            id=nanoid(),
            email=settings.admin_email,
            password_hash=hash_password(settings.admin_password),
        )
        session.add(user)
        await session.commit()
