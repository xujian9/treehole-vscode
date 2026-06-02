"""情绪月报控制器"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.services.emotion_service import EmotionService
from app.dependencies import get_current_user
from app.models.user import User
from datetime import date

router = APIRouter(prefix="/emotion", tags=["情绪月报"])

@router.get("/monthly-report")
async def get_monthly_report(year: int = None, month: int = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取情绪月报"""
    if not year or not month:
        today = date.today()
        year = today.year
        month = today.month
    
    stats = EmotionService.get_monthly_stats(db, current_user.id, year, month)
    return stats

@router.get("/chart-data")
async def get_chart_data(days: int = 30, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取情绪图表数据"""
    return EmotionService.get_emotion_chart_data(db, current_user.id, days)
