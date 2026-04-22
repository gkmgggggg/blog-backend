from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session
from app.deps.auth import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, UserOut
from app.schemas.common import ApiResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=ApiResponse[TokenResponse])
async def login(data: LoginRequest, session: AsyncSession = Depends(get_session)):
    user = await auth_service.authenticate_user(data.email, data.password, session)
    if not user:
        raise HTTPException(401, detail={"code": "UNAUTHORIZED", "message": "邮箱或密码错误"})
    access_token = auth_service.create_access_token(user.id)
    refresh_token = await auth_service.create_refresh_token(user.id, session)
    return ApiResponse(data=TokenResponse(access_token=access_token, refresh_token=refresh_token))


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
async def refresh(refresh_token: str, session: AsyncSession = Depends(get_session)):
    result = await auth_service.rotate_refresh_token(refresh_token, session)
    if not result:
        raise HTTPException(401, detail={"code": "UNAUTHORIZED", "message": "Refresh token 无效或已过期"})
    access_token, new_refresh = result
    return ApiResponse(data=TokenResponse(access_token=access_token, refresh_token=new_refresh))


@router.post("/logout")
async def logout(refresh_token: str, session: AsyncSession = Depends(get_session)):
    await auth_service.revoke_refresh_token(refresh_token, session)
    return ApiResponse(data={"logged_out": True})


@router.get("/me", response_model=ApiResponse[UserOut])
async def me(current_user: User = Depends(get_current_user)):
    return ApiResponse(data=UserOut(id=current_user.id, email=current_user.email))
