"""
情绪日志数据模型
"""
from sqlalchemy import Column, Integer, String, Float, Date, TIMESTAMP, func, ForeignKey
from app.models.database import Base


class EmotionLog(Base):
    """情绪日志表模型"""
    __tablename__ = "emotion_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="cascade"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="cascade"), nullable=True)
    emotion_type = Column(String(20), nullable=True)
    emotion_score = Column(Float, nullable=True)
    log_date = Column(Date, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "emotion_type": self.emotion_type,
            "emotion_score": self.emotion_score,
            "log_date": self.log_date.isoformat() if self.log_date else None
        }
