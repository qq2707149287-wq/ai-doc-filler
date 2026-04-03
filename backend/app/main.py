from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routers import documents, templates, export
from app.models.database import engine, Base
from app.utils.file_cleanup import cleanup_temp_files


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时创建数据库表
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭时清理临时文件
    cleanup_temp_files()


app = FastAPI(
    title="AI Doc Filler",
    version="1.0.0",
    description="AI 驱动的文档自动填充工具",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(templates.router)
app.include_router(export.router)


@app.get("/api/v1/health")
def health_check():
    return {"code": 200, "message": "ok", "data": {"status": "healthy", "version": "1.0.0"}}
