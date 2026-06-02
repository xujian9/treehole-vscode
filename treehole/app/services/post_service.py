"""
帖子服务层
处理帖子创建、查询、更新等业务逻辑
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.post import Post
from fastapi import HTTPException, status
from typing import Optional


class PostService:
    """帖子服务"""
    
    @staticmethod
    def create_post(db: Session, user_id: int, content: str, category: str = "全部", 
                   mood_color: str = "warm", image_url: str = None, 
                   is_drift_bottle: bool = False) -> Post:
        """创建帖子"""
        new_post = Post(
            user_id=user_id,
            content=content,
            category=category,
            mood_color=mood_color,
            image_url=image_url,
            is_drift_bottle=is_drift_bottle
        )
        
        db.add(new_post)
        db.commit()
        db.refresh(new_post)
        
        return new_post
    
    @staticmethod
    def get_posts(db: Session, page: int = 1, page_size: int = 20, 
                  category: str = None) -> dict:
        """获取帖子列表"""
        query = db.query(Post).filter(Post.is_hidden == False)
        
        if category and category != "全部":
            query = query.filter(Post.category == category)
        
        # 总数
        total = query.count()
        
        # 分页
        posts = query.order_by(desc(Post.created_at)).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return {
            "posts": [post.to_dict() for post in posts],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    @staticmethod
    def get_post_by_id(db: Session, post_id: int) -> Post:
        """根据ID获取帖子"""
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="帖子不存在"
            )
        return post
    
    @staticmethod
    def get_user_posts(db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
        """获取用户的帖子"""
        query = db.query(Post).filter(
            Post.user_id == user_id,
            Post.is_hidden == False
        )
        
        total = query.count()
        posts = query.order_by(desc(Post.created_at)).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return {
            "posts": [post.to_dict() for post in posts],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    @staticmethod
    def delete_post(db: Session, post_id: int, user_id: int) -> bool:
        """删除帖子"""
        post = PostService.get_post_by_id(db, post_id)
        
        if post.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除他人帖子"
            )
        
        db.delete(post)
        db.commit()
        
        return True
    
    @staticmethod
    def update_post(db: Session, post_id: int, user_id: int, **kwargs) -> Post:
        """更新帖子"""
        post = PostService.get_post_by_id(db, post_id)
        
        if post.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改他人帖子"
            )
        
        for key, value in kwargs.items():
            if hasattr(post, key) and value is not None:
                setattr(post, key, value)
        
        db.commit()
        db.refresh(post)
        
        return post
