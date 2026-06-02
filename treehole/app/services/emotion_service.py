"""
情绪月报服务层
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.emotion_log import EmotionLog
from app.models.post import Post
from datetime import date
from typing import Dict, Any


class EmotionService:
    """情绪月报服务"""
    
    @staticmethod
    def log_emotion(db: Session, user_id: int, post_id: int, emotion_type: str, emotion_score: float = None):
        """记录情绪日志"""
        log = EmotionLog(
            user_id=user_id,
            post_id=post_id,
            emotion_type=emotion_type,
            emotion_score=emotion_score,
            log_date=date.today()
        )
        db.add(log)
        db.commit()
        return log
    
    @staticmethod
    def get_monthly_stats(db: Session, user_id: int, year: int, month: int) -> Dict[str, Any]:
        """获取月度情绪统计"""
        # 情绪分布
        emotion_dist = db.query(
            EmotionLog.emotion_type,
            func.count().label('count')
        ).filter(
            EmotionLog.user_id == user_id,
            extract('year', EmotionLog.log_date) == year,
            extract('month', EmotionLog.log_date) == month
        ).group_by(EmotionLog.emotion_type).all()
        
        # 发布频次
        post_count = db.query(func.count(Post.id)).filter(
            Post.user_id == user_id,
            extract('year', Post.created_at) == year,
            extract('month', Post.created_at) == month
        ).scalar()
        
        # 主导情绪
        dominant_emotion = max(emotion_dist, key=lambda x: x.count) if emotion_dist else None
        
        return {
            "emotion_distribution": {e.emotion_type: e.count for e in emotion_dist},
            "post_count": post_count or 0,
            "dominant_emotion": dominant_emotion.emotion_type if dominant_emotion else None,
            "year": year,
            "month": month
        }
    
    @staticmethod
    def get_emotion_chart_data(db: Session, user_id: int, days: int = 30) -> Dict[str, Any]:
        """获取情绪图表数据（近N天）"""
        logs = db.query(EmotionLog).filter(
            EmotionLog.user_id == user_id,
            EmotionLog.log_date >= date.today() - timedelta(days=days)
        ).order_by(EmotionLog.log_date).all()
        
        # 按日期分组
        daily_emotions = {}
        for log in logs:
            date_str = log.log_date.isoformat()
            if date_str not in daily_emotions:
                daily_emotions[date_str] = []
            daily_emotions[date_str].append(log.emotion_type)
        
        return {
            "daily_emotions": daily_emotions,
            "total_logs": len(logs)
        }
