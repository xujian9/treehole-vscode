"""
帖子数据模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, Float, TIMESTAMP, func, ForeignKey
from sqlalchemy.orm import relationship
from app.models.database import Base


class Post(Base):
    """帖子表模型"""
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="cascade"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    mood_color = Column(String(20), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_drift_bottle = Column(Boolean, default=False)
    emotion_type = Column(String(20), nullable=True)  # 倾诉/吐槽/求助/推荐/其他
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    is_hidden = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), index=True)
    
    # 关系
    author = relationship("User", backref="posts")
    ai_reply = relationship("AIReply", backref="post", uselist=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "content": self.content,
            "category": self.category,
            "mood_color": self.mood_color,
            "image_url": self.image_url,
            "is_drift_bottle": self.is_drift_bottle,
            "emotion_type": self.emotion_type,
            "likes_count": self.likes_count,
            "comments_count": self.comments_count,
            "is_hidden": self.is_hidden,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "author": self.author.to_dict() if self.author else None
        }
