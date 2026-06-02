"""
漂流瓶数据模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, func, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.models.database import Base


class DriftBottle(Base):
    """漂流瓶表模型"""
    __tablename__ = "drift_bottles"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id"), unique=True, nullable=False)
    found_times = Column(Integer, default=0)
    is_opened = Column(Boolean, default=False)
    opened_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reply_content = Column(Text, nullable=True)
    replied_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    sender = relationship("User", foreign_keys=[sender_id])
    opener = relationship("User", foreign_keys=[opened_by])
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "post_id": self.post_id,
            "found_times": self.found_times,
            "is_opened": self.is_opened,
            "reply_content": self.reply_content,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class DriftQuota(Base):
    """每日捞瓶配额表"""
    __tablename__ = "drift_quota"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="cascade"), nullable=False)
    date = Column(Date, nullable=False)
    remaining_quota = Column(Integer, default=3)
