import os
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException
from nanoid import generate as nanoid
from app.config import settings

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_SIZE = settings.max_upload_size_mb * 1024 * 1024


async def save_image(file: UploadFile) -> dict:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, detail={"code": "INVALID_FILE_TYPE", "message": "仅支持 JPEG/PNG/WebP/GIF 格式"})

    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(400, detail={"code": "FILE_TOO_LARGE", "message": f"文件不能超过 {settings.max_upload_size_mb}MB"})

    suffix = Path(file.filename or "image.jpg").suffix.lower() or ".jpg"
    safe_name = f"{nanoid()}{suffix}"
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    dest = upload_dir / safe_name
    async with aiofiles.open(dest, "wb") as f:
        await f.write(contents)

    return {"url": f"/uploads/{safe_name}", "filename": safe_name}
