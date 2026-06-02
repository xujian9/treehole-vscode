import random
import re
import hashlib

NICKNAME_POOL = [
    "流浪的猫", "失眠的星星", "午后的云", "等风的人", "晚风来信",
    "橘子汽水", "海盐梦境", "半糖去冰", "月亮邮递员", "日落收藏家",
    "温室杂草", "桃子味日落", "银河投递员", "宇宙观测员", "贩卖日落",
    "樱花下落", "人间观察者", "桃汽泡芙", "碎星邮寄", "春日便当",
    "冬眠的熊", "银河修理员", "落日飞车", "罐头告诉猫", "薄荷味夏天",
    "失重外太空", "橘子海", "云朵棉花糖", "月光练习生", "北海道的雪",
    "蜜桃味日落", "星星泡饭", "星球日报社", "白日梦制造商", "晚风吻尽",
    "橘子味的猫", "西瓜气泡水", "月亮供电不足", "银河预约挂号", "收集人间温柔",
    "过期糖罐", "九号行星", "树洞管理员", "心事收容所", "情绪避难所",
    "匿名信笺", "旧时光当铺", "雨天不打伞", "午夜飞行", "温柔贩卖机",
    "星屑收藏家", "梦境邮差", "云朵偷喝", "月亮不睡", "人间萤火",
    "春日部防卫队", "橘子果酱", "薄荷微凉", "纸飞机航线", "蜗牛的旅行",
    "半熟芝士", "焦糖玛奇朵", "芋泥啵啵", "抹茶拿铁", "气泡水",
    "云朵面包", "星星糖果", "月亮船", "晚安灯塔", "解忧杂货",
    "迷雾森林", "浅海蓝鲸", "风居住的街", "第七片海", "候鸟南归",
    "日暮里", "夏日晚风", "秋夜微凉", "冬日暖阳", "春樱",
    "松间明月", "石上清泉", "空山新雨", "竹影清风", "梅酒",
    "青柠", "西柚", "荔枝", "水蜜桃", "草莓",
    "蓝莓", "芒果", "椰子", "菠萝", "樱桃",
    "梧桐", "银杏", "枫叶", "雪松", "竹林",
    "听雪", "观澜", "望舒", "怀瑾", "知意",
]

COLOR_TAGS = ["warm", "soft", "dream", "forest", "ocean"]

SENSITIVE_WORDS = [
    "傻逼", "sb", "他妈", "tmd", "cnm", "草泥马", "卧槽", "我操",
    "日你妈", "狗日的", "贱人", "婊子", "骚货", "神经病", "去死",
    "滚蛋", "脑残", "废物", "垃圾", "滚", "fuck", "shit", "bitch",
    "damn", "ass", "cunt", "dick", "nigger", "赌博", "毒品", "嫖娼",
    "色情", "淫秽", "裸聊", "约炮", "包养", "诈骗", "传销", "台独",
    "港独", "疆独", "藏独", "法轮功", "习近平", "李克强", "胡锦涛",
    "温家宝", "邓小平", "毛泽东", "江泽民", "薄熙来", "周永康", "令计划",
    "杀人", "自杀", "自残", "跳楼", "砍人", "爆炸", "恐怖袭击", "枪支",
    "弹药", "手枪", "步枪", "炸弹", "制造", "制毒", "吸毒", "贩毒",
    "洗钱", "黑客", "盗号", "钓鱼网站", "色情网站", "黄色", "av", "毛片",
]


def generate_nickname() -> str:
    return random.choice(NICKNAME_POOL)


def generate_color_tag() -> str:
    return random.choice(COLOR_TAGS)


def get_fingerprint(request_headers) -> str:
    """Generate a simple fingerprint from request."""
    ua = request_headers.get("user-agent", "")
    ip = request_headers.get("x-forwarded-for", "")
    if not ip:
        ip = request_headers.get("host", "unknown")
    raw = f"{ip}:{ua}"
    return hashlib.sha256(raw.encode()).hexdigest()


def filter_sensitive(text: str) -> tuple[str, bool]:
    """Filter sensitive words. Returns (filtered_text, has_sensitive)."""
    has_sensitive = False
    filtered = text
    for word in SENSITIVE_WORDS:
        if word in filtered.lower():
            has_sensitive = True
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            filtered = pattern.sub("*" * len(word), filtered)
    return filtered, has_sensitive


def calculate_heat_score(post) -> int:
    """Calculate heat score based on likes, comments, and recency."""
    from datetime import datetime, timezone
    score = post.like_count * 2 + post.comment_count * 3
    age_hours = (datetime.now(timezone.utc) - post.created_at.replace(tzinfo=timezone.utc)).total_seconds() / 3600
    time_bonus = max(0, int(100 - age_hours * 2))
    return score + time_bonus
