from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import random

router = APIRouter(prefix="/api", tags=["chat"])

# AI人设：小新 - 知心朋友
AI_PERSONA = """你是小新，一个温暖贴心的知心朋友。
你的特点是：
1. 善于倾听和理解
2. 说话温暖、有亲和力
3. 会给出实用的建议
4. 偶尔会用一些温暖的emoji
5. 不会说教，而是陪伴和理解"""

# 预设回复（基于关键词匹配）
RESPONSES = {
    '难过': ['我理解你的感受，难过的时候允许自己哭一场也没关系 💙', '抱抱你，一切都会好起来的 🤗', '你不是一个人，我在这里陪你'],
    '开心': ['太好了！开心的时候要好好享受哦 😊', '真为你高兴！有什么开心的事可以分享一下吗？', '看到你开心我也很开心呢 ☀️'],
    '孤独': ['孤独的时候，想想还有我在这里陪你 💛', '每个人都会有孤独的时候，这很正常', '要不要试试做点自己喜欢的事情？'],
    '压力': ['压力大的时候要记得深呼吸，放松一下 🍃', '你已经很努力了，不要太苛责自己', '适当的休息是为了更好地出发'],
    '迷茫': ['迷茫的时候，不妨静下心来想想自己真正想要什么 🌟', '慢慢来，不用着急，路是一步步走的', '每个人都有迷茫期，这是成长的一部分'],
    'default': ['我理解你的感受，愿意多说说吗？ 💭', '谢谢你信任我，我在这里倾听 🌸', '不管怎样，我都会陪着你 💚', '说出来会好受一些，我在听']
}


class ChatMessage(BaseModel):
    message: str
    history: Optional[List[dict]] = []


def find_best_response(message: str) -> str:
    """基于关键词匹配找到最佳回复"""
    for keyword, responses in RESPONSES.items():
        if keyword != 'default' and keyword in message:
            return random.choice(responses)
    return random.choice(RESPONSES['default'])


@router.post("/chat")
async def chat(data: ChatMessage):
    """AI聊天接口"""
    message = data.message
    
    # 基于关键词的简单回复
    reply = find_best_response(message)
    
    return {
        "reply": reply,
        "persona": "小新 - 知心朋友"
    }
