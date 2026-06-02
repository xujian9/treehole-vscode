from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from database import get_db
from models import Comment, Post
from schemas import CommentCreate, CommentOut
from utils import generate_nickname, get_fingerprint, filter_sensitive
from routers.auth import get_current_user, User
from typing import Optional, List

router = APIRouter(prefix="/api/posts", tags=["comments"])


@router.get("/{post_id}/comments", response_model=List[CommentOut])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="树洞不存在")
    return post.comments


@router.post("/{post_id}/comments", response_model=CommentOut)
def create_comment(
    post_id: int,
    data: CommentCreate,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="树洞不存在")

    content, has_sensitive = filter_sensitive(data.content)
    if has_sensitive:
        raise HTTPException(status_code=400, detail="内容包含敏感词，请修改后重试")

    nickname = data.nickname or generate_nickname()
    comment = Comment(
        post_id=post_id,
        content=content,
        nickname=nickname,
        author_id=current_user.id if current_user else None,
    )
    db.add(comment)
    post.comment_count = db.query(Comment).filter(Comment.post_id == post_id).count() + 1
    db.commit()
    db.refresh(comment)
    return comment
