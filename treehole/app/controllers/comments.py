"""评论控制器"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.services.comment_service import CommentService
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/comments", tags=["评论"])

@router.post("/")
async def create_comment(post_id: int, content: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """创建评论"""
    comment = CommentService.create_comment(db, current_user.id, post_id, content)
    return {"message": "评论成功", "comment": comment.to_dict()}

@router.get("/post/{post_id}")
async def get_comments(post_id: int, page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    """获取帖子评论"""
    return CommentService.get_post_comments(db, post_id, page, page_size)

@router.delete("/{comment_id}")
async def delete_comment(comment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """删除评论"""
    CommentService.delete_comment(db, comment_id, current_user.id)
    return {"message": "删除成功"}
