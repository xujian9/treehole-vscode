"""用户中心控制器"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.database import get_db
from app.services.post_service import PostService
from app.models.post import Post
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/center", tags=["用户中心"])

@router.get("/my-posts")
async def get_my_posts(page: int = 1, page_size: int = 20, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """我的发帖"""
    return PostService.get_user_posts(db, current_user.id, page, page_size)

@router.get("/stats")
async def get_user_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """用户统计"""
    post_count = db.query(func.count(Post.id)).filter(Post.user_id == current_user.id).scalar()
    return {
        "post_count": post_count or 0,
        "user": current_user.to_dict()
    }
