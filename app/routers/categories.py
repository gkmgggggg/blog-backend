from fastapi import APIRouter
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/categories", tags=["categories"])

CATEGORIES = ["前端开发", "后端开发", "技术趋势", "工具效率", "架构设计", "开源项目"]


@router.get("")
async def get_categories():
    return ApiResponse(data=CATEGORIES)
