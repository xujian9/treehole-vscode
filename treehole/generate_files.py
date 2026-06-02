"""
项目文件生成脚本
自动生成所有企业级系统文件
"""
import os

def create_file_with_content(filepath, content):
    """创建文件并写入内容"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {filepath}")

# 继续创建剩余模型文件...
models = {
    "app/models/comment.py": '''"""
评论数据模型
"""
from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, func, ForeignKey
from sqlalchemy.orm import relationship
from app.models.database import Base


class Comment(Base):
    """评论表模型"""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="cascade"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="cascade"), nullable=False)
    content = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    author = relationship("User", backref="comments")
    
    def to_dict(self):
        return {
            "id": self.id,
            "post_id": self.post_id,
            "user_id": self.user_id,
            "content": self.content,
            "likes_count": self.likes_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "author": self.author.to_dict() if self.author else None
        }
''',
    
    "app/models/ai_reply.py": '''"""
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
        return {
            "id": self.id,
            "post_id": self.post_id,
            "content": self.content,
            "emotion_type": self.emotion_type,
            "reply_style": self.reply_style,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
''',
    
    "app/models/drift_bottle.py": '''"""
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
   捞_times = Column(Integer, default=0)
    is_opened = Column(Boolean, default=False)
    opened_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reply_content = Column(Text, nullable=True)
    replied_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    sender = relationship("User", foreign_keys=[sender_id])
    opener = relationship("User", foreign_keys=[opened_by])
    
    def to_dict(self):
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "post_id": self.post_id,
           捞_times": self.捞_times,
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
''',
    
    "app/models/emotion_log.py": '''"""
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
        return {
            "id": self.id,
            "user_id": self.user_id,
            "emotion_type": self.emotion_type,
            "emotion_score": self.emotion_score,
            "log_date": self.log_date.isoformat() if self.log_date else None
        }
''',
    
    "app/models/category.py": '''"""
分类数据模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, Integer as SqlInteger, TIMESTAMP, func
from app.models.database import Base


class Category(Base):
    """分类表模型"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    icon = Column(String(20), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    sort_order = Column(SqlInteger, default=0)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "icon": self.icon,
            "description": self.description,
            "is_active": self.is_active,
            "sort_order": self.sort_order
        }
'''
}

# 生成所有模型文件
for filepath, content in models.items():
    create_file_with_content(filepath, content)

print("\\n✅ 所有模型文件创建完成！")
