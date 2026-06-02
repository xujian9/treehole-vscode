"""后台管理控制器"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.database import get_db
from app.dependencies import get_current_admin_user, get_current_user
from app.models.user import User
from app.models.post import Post
from app.models.comment import Comment

router = APIRouter(tags=["后台管理"])

@router.get("/admin/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取管理后台数据看板"""
    total_users = db.query(func.count(User.id)).scalar()
    total_posts = db.query(func.count(Post.id)).scalar()
    total_comments = db.query(func.count(Comment.id)).scalar()
    
    return {
        "total_users": total_users or 0,
        "total_posts": total_posts or 0,
        "total_comments": total_comments or 0
    }

@router.get("/admin/posts")
async def get_all_posts(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取所有帖子（管理）"""
    query = db.query(Post)
    total = query.count()
    posts = query.order_by(Post.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return {
        "posts": [post.to_dict() for post in posts],
        "total": total
    }

@router.put("/admin/posts/{post_id}/hide")
async def hide_post(
    post_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """隐藏违规帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.is_hidden = True
    db.commit()
    
    return {"message": "帖子已隐藏"}

@router.delete("/admin/posts/{post_id}")
async def admin_delete_post(
    post_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """管理员删除帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    db.delete(post)
    db.commit()
    
    return {"message": "帖子已删除"}

@router.get("/admin/users")
async def get_all_users(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取所有用户"""
    query = db.query(User)
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return {
        "users": [user.to_dict() for user in users],
        "total": total
    }

@router.put("/admin/users/{user_id}/ban")
async def ban_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """封禁用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.is_active = False
    db.commit()
    
    return {"message": "用户已封禁"}

@router.put("/admin/users/{user_id}/unban")
async def unban_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """解封用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.is_active = True
    db.commit()
    
    return {"message": "用户已解封"}
