"""
心语树洞 - 完整版
FastAPI + SQLAlchemy + 用户认证系统
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
import uvicorn

# 导入路由
from routers import auth, posts, comments, likes, chat

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="心语树洞")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(likes.router)
app.include_router(chat.router)

# 静态文件
app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    uvicorn.run("app_main:app", host="0.0.0.0", port=8000, reload=True)
