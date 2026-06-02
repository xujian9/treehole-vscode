"""
用户数据模型
"""
from sqlalchemy import Column, Integer, String, Boolean, Enum, TIMESTAMP, func
from app.models.database import Base
import enum


class UserRole(str, enum.Enum):
    """用户角色枚举"""
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class User(Base):
    """用户表模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50), nullable=False)
    avatar = Column(String(255), nullable=True)
    email = Column(String(100), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.USER, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "username": self.username,
            "nickname": self.nickname,
            "avatar": self.avatar,
            "email": self.email,
            "role": self.role.value if self.role else "user",
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
