from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session
from app.schemas.common import ApiResponse
from app.services import post_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
async def get_stats(session: AsyncSession = Depends(get_session)):
    stats = await post_service.get_stats(session)
    return ApiResponse(data=stats)
