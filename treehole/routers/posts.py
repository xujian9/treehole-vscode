from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from database import get_db
from models import Post, Like
from schemas import PostCreate, PostOut, PostListOut
from utils import generate_nickname, generate_color_tag, get_fingerprint, filter_sensitive, calculate_heat_score
from routers.auth import get_current_user, User
from typing import List, Optional

router = APIRouter(prefix="/api/posts", tags=["posts"])


def attach_user_liked(posts: List, fingerprint: str, db: Session):
    if not posts:
        return
    post_ids = [p.id for p in posts]
    liked = db.query(Like.post_id).filter(
        Like.post_id.in_(post_ids),
        Like.fingerprint == fingerprint
    ).all()
    liked_set = {l[0] for l in liked}
    for p in posts:
        p.user_liked = p.id in liked_set


@router.get("", response_model=List[PostListOut])
def list_posts(
    sort: str = "latest",
    skip: int = 0,
    limit: int = 20,
    request: Request = None,
    db: Session = Depends(get_db),
):
    query = db.query(Post)
    if sort == "hot":
        query = query.order_by(Post.heat_score.desc(), Post.created_at.desc())
    else:
        query = query.order_by(Post.created_at.desc())
    posts = query.offset(skip).limit(limit).all()
    fp = get_fingerprint(request.headers) if request else ""
    attach_user_liked(posts, fp, db)
    return posts


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, request: Request = None, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="树洞不存在")
    fp = get_fingerprint(request.headers) if request else ""
    attach_user_liked([post], fp, db)
    return post


@router.post("", response_model=PostOut)
def create_post(
    data: PostCreate,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    content, has_sensitive = filter_sensitive(data.content)
    if has_sensitive:
        raise HTTPException(status_code=400, detail="内容包含敏感词，请修改后重试")

    nickname = data.nickname or generate_nickname()
    color_tag = data.color_tag or generate_color_tag()

    post = Post(
        content=content,
        nickname=nickname,
        color_tag=color_tag,
        is_anonymous=data.is_anonymous if data.is_anonymous is not None else True,
        author_id=current_user.id if current_user else None,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="树洞不存在")
    if not current_user or (post.author_id != current_user.id):
        raise HTTPException(status_code=403, detail="无权删除")
    db.delete(post)
    db.commit()
    return {"message": "删除成功"}
