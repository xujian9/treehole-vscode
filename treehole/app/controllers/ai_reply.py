"""AI回信控制器"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.services.ai_service import AIService
from app.services.post_service import PostService
from app.models.ai_reply import AIReply

router = APIRouter(prefix="/ai", tags=["AI回信"])

@router.post("/reply/{post_id}")
async def generate_ai_reply(post_id: int, db: Session = Depends(get_db)):
    """生成AI回信"""
    # 获取帖子
    post = PostService.get_post_by_id(db, post_id)
    
    # 分析情绪
    emotion_type = AIService.analyze_emotion(post.content)
    
    # 生成AI回信
    reply_content = await AIService.generate_reply(post.content, emotion_type)
    
    # 检查是否已有回信
    existing_reply = db.query(AIReply).filter(AIReply.post_id == post_id).first()
    if existing_reply:
        return {"message": "AI回信已存在", "reply": existing_reply.to_dict()}
    
    # 保存回信
    ai_reply = AIReply(
        post_id=post_id,
        content=reply_content,
        emotion_type=emotion_type
    )
    db.add(ai_reply)
    db.commit()
    db.refresh(ai_reply)
    
    return {"message": "AI回信生成成功", "reply": ai_reply.to_dict()}

@router.get("/reply/{post_id}")
async def get_ai_reply(post_id: int, db: Session = Depends(get_db)):
    """获取AI回信"""
    reply = db.query(AIReply).filter(AIReply.post_id == post_id).first()
    if not reply:
        return {"message": "暂无AI回信", "reply": None}
    return {"reply": reply.to_dict()}
