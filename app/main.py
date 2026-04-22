from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pathlib import Path
from app.config import settings
from app.database import create_db_and_tables
from app.routers import posts, tags, categories, stats, upload, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(
    title="DevBlog API",
    description="博客后端 API，支持文章 CRUD、认证、文件上传",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务（上传目录）
uploads_dir = Path(settings.upload_dir)
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

# 路由注册
prefix = "/api"
app.include_router(posts.router, prefix=prefix)
app.include_router(tags.router, prefix=prefix)
app.include_router(categories.router, prefix=prefix)
app.include_router(stats.router, prefix=prefix)
app.include_router(upload.router, prefix=prefix)
app.include_router(auth.router, prefix=prefix)


@app.get("/")
async def root():
    return {"message": "DevBlog API", "docs": "/docs", "version": "1.0.0"}


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"success": False, "error": {"code": "NOT_FOUND", "message": f"路由 {request.url.path} 不存在"}},
    )


@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": {"code": "INTERNAL_ERROR", "message": "服务器内部错误"}},
    )
