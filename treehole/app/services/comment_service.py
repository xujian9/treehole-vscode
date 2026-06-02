"""
评论服务层
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.comment import Comment
from app.models.post import Post
from fastapi import HTTPException, status


class CommentService:
    """评论服务"""
    
    @staticmethod
    def create_comment(db: Session, user_id: int, post_id: int, content: str) -> Comment:
        """创建评论"""
        # 验证帖子存在
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="帖子不存在")
        
        new_comment = Comment(
            user_id=user_id,
            post_id=post_id,
            content=content
        )
        
        db.add(new_comment)
        
        # 更新帖子评论数
        post.comments_count += 1
        
        db.commit()
        db.refresh(new_comment)
        
        return new_comment
    
    @staticmethod
    def get_post_comments(db: Session, post_id: int, page: int = 1, page_size: int = 20) -> dict:
        """获取帖子评论"""
        query = db.query(Comment).filter(Comment.post_id == post_id)
        total = query.count()
        
        comments = query.order_by(desc(Comment.created_at)).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return {
            "comments": [comment.to_dict() for comment in comments],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    @staticmethod
    def delete_comment(db: Session, comment_id: int, user_id: int) -> bool:
        """删除评论"""
        comment = db.query(Comment).filter(Comment.id == comment_id).first()
        if not comment:
            raise HTTPException(status_code=404, detail="评论不存在")
        
        if comment.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权删除他人评论")
        
        # 更新帖子评论数
        post = db.query(Post).filter(Post.id == comment.post_id).first()
        if post:
            post.comments_count = max(0, post.comments_count - 1)
        
        db.delete(comment)
        db.commit()
        
        return True
