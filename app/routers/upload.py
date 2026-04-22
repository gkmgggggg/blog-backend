from fastapi import APIRouter, Depends, UploadFile, File
from app.deps.auth import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.services.upload_service import save_image

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    result = await save_image(file)
    return ApiResponse(data=result)
