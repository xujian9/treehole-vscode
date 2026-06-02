"""
AI服务层
处理Ollama大模型调用和情绪分析
"""
import httpx
from app.config import settings
from typing import Optional


class AIService:
    """AI服务"""
    
    # 情绪关键词映射
    EMOTION_KEYWORDS = {
        '倾诉': ['难过', '伤心', '孤独', '寂寞', '想念', '失落', '忧郁', '悲伤'],
        '吐槽': ['烦', '生气', '讨厌', '不爽', '抱怨', '恶心', '无语', '烦躁'],
        '求助': ['怎么办', '帮助', '建议', '求助', '困惑', '迷茫', '不知道']
    }
    
    # 不同情绪的回复风格
    STYLE_PROMPTS = {
        '倾诉': "你是一个温暖的朋友，请用温柔治愈的语气安慰对方，给予理解和陪伴",
        '吐槽': "你是一个理解者，请用共情+理性分析的方式回应，先理解情绪再给建议",
        '求助': "你是一个智者，请给出实用建议和温暖鼓励，帮助对方找到方向"
    }
    
    @staticmethod
    def analyze_emotion(content: str) -> str:
        """
        分析情绪类型
        基于关键词匹配进行简单情绪分类
        """
        for emotion, keywords in AIService.EMOTION_KEYWORDS.items():
            if any(kw in content for kw in keywords):
                return emotion
        return '其他'
    
    @staticmethod
    async def generate_reply(content: str, emotion_type: str) -> Optional[str]:
        """
        生成AI回信
        调用Ollama本地大模型
        """
        try:
            prompt = f"""
            {AIService.STYLE_PROMPTS.get(emotion_type, '请用温暖的语气回应')}
            
            用户说：{content}
            
            请用200字以内回复，要求：
            1. 真诚、温暖、有力量
            2. 不要说教，多理解
            3. 给出具体建议或安慰
            4. 结尾给予鼓励
            """
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    settings.OLLAMA_URL,
                    json={
                        "model": settings.OLLAMA_MODEL,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get('response', '').strip()
                else:
                    print(f"Ollama API error: {response.status_code}")
                    return None
                    
        except Exception as e:
            print(f"AI generation failed: {str(e)}")
            # 返回默认回复
            return "感谢你的分享，愿你能被温柔以待。记住，一切都会好起来的 💚"
    
    @staticmethod
    def get_default_reply(emotion_type: str) -> str:
        """获取默认AI回复（当Ollama不可用时）"""
        default_replies = {
            '倾诉': "你的感受很重要，有人在这里倾听你。允许自己有情绪，也相信明天会更好 💚",
            '吐槽': "理解你的心情，有时候发泄出来就好。一切都会过去的，加油 💪",
            '求助': "遇到问题说明你在成长，慢慢来，一步一步解决，你会变得更强大 ✨",
            '其他': "感谢你的分享，愿你能被温柔以待 💚"
        }
        return default_replies.get(emotion_type, default_replies['其他'])
