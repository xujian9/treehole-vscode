"""
帖子控制器
处理帖子相关的HTTP请求
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.schemas.post import PostCreate, PostUpdate, PostResponse, PostListResponse
from app.services.post_service import PostService
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/posts", tags=["帖子"])


@router.post("/", response_model=PostResponse)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建帖子"""
    post = PostService.create_post(
        db=db,
        user_id=current_user.id,
        content=post_data.content,
        category=post_data.category,
        mood_color=post_data.mood_color,
        image_url=post_data.image_url,
        is_drift_bottle=post_data.is_drift_bottle
    )
    return post


@router.get("/", response_model=PostListResponse)
async def get_posts(
    page: int = 1,
    page_size: int = 20,
    category: str = None,
    db: Session = Depends(get_db)
):
    """获取帖子列表"""
    return PostService.get_posts(db, page, page_size, category)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    """获取帖子详情"""
    post = PostService.get_post_by_id(db, post_id)
    return post


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新帖子"""
    post = PostService.update_post(
        db=db,
        post_id=post_id,
        user_id=current_user.id,
        **post_data.dict(exclude_unset=True)
    )
    return post


@router.delete("/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除帖子"""
    PostService.delete_post(db, post_id, current_user.id)
    return {"message": "删除成功"}
