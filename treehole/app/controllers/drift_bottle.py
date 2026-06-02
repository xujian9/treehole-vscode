"""漂流瓶控制器"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.services.drift_service import DriftService
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/drift", tags=["漂流瓶"])

@router.post("/bottle/{post_id}")
async def create_bottle(post_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """投入漂流瓶"""
    bottle = DriftService.create_bottle(db, current_user.id, post_id)
    return {"message": "漂流瓶已投入大海", "bottle_id": bottle.id}

@router.get("/quota")
async def get_quota(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取今日捞瓶配额"""
    quota = DriftService.get_daily_quota(db, current_user.id)
    return {"remaining_quota": quota}

@router.get("/random")
async def get_random_bottle(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """随机捞一个漂流瓶"""
    # 检查配额
    quota = DriftService.get_daily_quota(db, current_user.id)
    if quota <= 0:
        return {"message": "今日捞瓶次数已用完", "bottle": None}
    
    # 获取随机瓶子
    bottle = DriftService.get_random_bottle(db, current_user.id)
    if not bottle:
        return {"message": "暂时没有可用的漂流瓶", "bottle": None}
    
    # 消耗配额
    DriftService.consume_quota(db, current_user.id)
    
    # 打开瓶子
    bottle = DriftService.open_bottle(db, bottle.id, current_user.id)
    
    return {"message": "捞到了一个漂流瓶", "bottle": bottle.to_dict()}

@router.post("/bottle/{bottle_id}/reply")
async def reply_bottle(bottle_id: int, reply_content: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """回复漂流瓶"""
    bottle = DriftService.reply_bottle(db, bottle_id, current_user.id, reply_content)
    return {"message": "回复成功", "bottle": bottle.to_dict()}
