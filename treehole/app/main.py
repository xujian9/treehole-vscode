"""
FastAPI应用主入口
企业级树洞系统 v2.0
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.models.database import engine, Base
from app.middleware.error_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print(f"🌳 {settings.APP_NAME} v{settings.APP_VERSION} 启动中...")
    print(f"📊 数据库: {settings.DATABASE_NAME}")
    print(f"🤖 Ollama: {settings.OLLAMA_URL}")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表初始化完成")
    
    yield
    
    # 关闭时执行
    print(f"👋 {settings.APP_NAME} 正在关闭...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="企业级匿名树洞系统 - AI暖心回信、漂流树洞、情绪月报",
    lifespan=lifespan
)

# 注册全局异常处理
register_exception_handlers(app)

# CORS中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="static/uploads"), name="uploads")

# 导入并注册路由
from app.controllers import auth, posts, comments, ai_reply, drift_bottle, emotion_report, admin, user_center

app.include_router(auth.router, prefix="/api")
app.include_router(posts.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(ai_reply.router, prefix="/api")
app.include_router(drift_bottle.router, prefix="/api")
app.include_router(emotion_report.router, prefix="/api")
app.include_router(admin.router, prefix="/api/admin")
app.include_router(user_center.router, prefix="/api/user")


@app.get("/")
async def root():
    """根路径 - 返回主页面"""
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
