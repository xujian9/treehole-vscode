"""
帖子相关Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PostCreate(BaseModel):
    """创建帖子"""
    content: str = Field(..., min_length=5, max_length=5000, description="帖子内容")
    category: str = Field(default="全部", description="分类")
    mood_color: Optional[str] = Field(default="warm", description="心情色")
    image_url: Optional[str] = None
    is_drift_bottle: bool = Field(default=False, description="是否为漂流瓶")


class PostUpdate(BaseModel):
    """更新帖子"""
    content: Optional[str] = None
    category: Optional[str] = None
    mood_color: Optional[str] = None
    is_hidden: Optional[bool] = None


class PostResponse(BaseModel):
    """帖子响应"""
    id: int
    user_id: int
    content: str
    category: str
    mood_color: Optional[str]
    image_url: Optional[str]
    is_drift_bottle: bool
    emotion_type: Optional[str]
    likes_count: int
    comments_count: int
    created_at: Optional[datetime]
    author: Optional[dict] = None
    
    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    """帖子列表响应"""
    posts: list[PostResponse]
    total: int
    page: int
    page_size: int
