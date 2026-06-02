from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from database import get_db
from models import Like, Post
from utils import get_fingerprint, calculate_heat_score

router = APIRouter(prefix="/api/posts", tags=["likes"])


@router.post("/{post_id}/like")
def toggle_like(
    post_id: int,
    request: Request = None,
    db: Session = Depends(get_db),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="树洞不存在")

    fingerprint = get_fingerprint(request.headers) if request else ""
    existing = db.query(Like).filter(
        Like.post_id == post_id,
        Like.fingerprint == fingerprint
    ).first()

    if existing:
        db.delete(existing)
        post.like_count = max(0, post.like_count - 1)
        liked = False
    else:
        like = Like(post_id=post_id, fingerprint=fingerprint)
        db.add(like)
        post.like_count = post.like_count + 1
        liked = True

    post.heat_score = calculate_heat_score(post)
    db.commit()
    db.refresh(post)
    return {"liked": liked, "like_count": post.like_count, "heat_score": post.heat_score}
