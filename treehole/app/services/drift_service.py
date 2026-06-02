"""
漂流瓶服务层
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.drift_bottle import DriftBottle, DriftQuota
from app.models.post import Post
from datetime import date, timedelta
from fastapi import HTTPException
import random


class DriftService:
    """漂流瓶服务"""
    
    @staticmethod
    def create_bottle(db: Session, user_id: int, post_id: int) -> DriftBottle:
        """创建漂流瓶"""
        bottle = DriftBottle(
            sender_id=user_id,
            post_id=post_id
        )
        db.add(bottle)
        db.commit()
        db.refresh(bottle)
        return bottle
    
    @staticmethod
    def get_daily_quota(db: Session, user_id: int) -> int:
        """获取今日剩余捞瓶次数"""
        today = date.today()
        quota = db.query(DriftQuota).filter(
            DriftQuota.user_id == user_id,
            DriftQuota.date == today
        ).first()
        
        if not quota:
            quota = DriftQuota(user_id=user_id, date=today, remaining_quota=3)
            db.add(quota)
            db.commit()
            db.refresh(quota)
        
        return quota.remaining_quota
    
    @staticmethod
    def consume_quota(db: Session, user_id: int) -> bool:
        """消耗一次捞瓶次数"""
        today = date.today()
        quota = db.query(DriftQuota).filter(
            DriftQuota.user_id == user_id,
            DriftQuota.date == today
        ).first()
        
        if not quota or quota.remaining_quota <= 0:
            return False
        
        quota.remaining_quota -= 1
        db.commit()
        return True
    
    @staticmethod
    def get_random_bottle(db: Session, exclude_user_id: int) -> DriftBottle:
        """随机获取一个未打开的漂流瓶"""
        bottle = db.query(DriftBottle).filter(
            DriftBottle.is_opened == False,
            DriftBottle.sender_id != exclude_user_id
        ).order_by(func.rand()).first()
        
        return bottle
    
    @staticmethod
    def open_bottle(db: Session, bottle_id: int, opener_id: int) -> DriftBottle:
        """打开漂流瓶"""
        bottle = db.query(DriftBottle).filter(DriftBottle.id == bottle_id).first()
        if not bottle:
            raise HTTPException(status_code=404, detail="漂流瓶不存在")
        
        if bottle.is_opened:
            raise HTTPException(status_code=400, detail="漂流瓶已被打开")
        
        bottle.is_opened = True
        bottle.opened_by = opener_id
        bottle.found_times += 1
        
        db.commit()
        db.refresh(bottle)
        
        return bottle
    
    @staticmethod
    def reply_bottle(db: Session, bottle_id: int, user_id: int, reply_content: str) -> DriftBottle:
        """回复漂流瓶"""
        bottle = db.query(DriftBottle).filter(DriftBottle.id == bottle_id).first()
        if not bottle:
            raise HTTPException(status_code=404, detail="漂流瓶不存在")
        
        if not bottle.is_opened:
            raise HTTPException(status_code=400, detail="需要先打开漂流瓶")
        
        bottle.reply_content = reply_content
        bottle.replied_at = func.now()
        
        db.commit()
        db.refresh(bottle)
        
        return bottle
