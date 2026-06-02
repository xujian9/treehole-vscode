"""
AI回信数据模型
"""
from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, func, ForeignKey
from app.models.database import Base


class AIReply(Base):
    """AI回信表模型"""
    __tablename__ = "ai_replies"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="cascade"), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    emotion_type = Column(String(20), nullable=True)
    reply_style = Column(String(20), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "post_id": self.post_id,
            "content": self.content,
            "emotion_type": self.emotion_type,
            "reply_style": self.reply_style,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
