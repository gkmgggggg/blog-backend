from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session
from app.schemas.common import ApiResponse
from app.services import post_service

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("")
async def get_tags(session: AsyncSession = Depends(get_session)):
    tags = await post_service.get_all_tags(session)
    return ApiResponse(data=tags)
