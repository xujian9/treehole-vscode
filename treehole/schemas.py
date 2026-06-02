from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=6, max_length=50)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)
    nickname: Optional[str] = None


class CommentOut(BaseModel):
    id: int
    post_id: int
    content: str
    nickname: str
    created_at: datetime

    class Config:
        from_attributes = True


class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    nickname: Optional[str] = None
    color_tag: Optional[str] = "warm"
    is_anonymous: Optional[bool] = True


class PostOut(BaseModel):
    id: int
    content: str
    nickname: str
    color_tag: str
    is_anonymous: bool
    created_at: datetime
    like_count: int
    comment_count: int
    heat_score: int
    comments: Optional[List[CommentOut]] = []
    user_liked: Optional[bool] = False

    class Config:
        from_attributes = True


class PostListOut(BaseModel):
    id: int
    content: str
    nickname: str
    color_tag: str
    created_at: datetime
    like_count: int
    comment_count: int
    heat_score: int
    user_liked: Optional[bool] = False

    class Config:
        from_attributes = True
