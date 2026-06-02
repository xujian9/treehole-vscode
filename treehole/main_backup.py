"""
心语树洞 - 极简匿名倾诉空间
FastAPI + SQLite + 原生HTML/CSS/JS
"""

import sqlite3
import random
import hashlib
import re
from datetime import datetime, timezone
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
import os
import uuid

app = FastAPI(title="心语树洞")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== 数据库 =====
DB_FILE = "treehole_new.db"


def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# 启用SQLite详细日志
import logging
logging.basicConfig(level=logging.DEBUG)


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            nickname TEXT NOT NULL,
            color TEXT DEFAULT 'warm',
            created_at TEXT NOT NULL,
            likes INTEGER DEFAULT 0,
            image TEXT,
            category TEXT DEFAULT '全部',
            ip_region TEXT DEFAULT '',
            comment_count INTEGER DEFAULT 0,
            heat_score INTEGER DEFAULT 0
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            nickname TEXT NOT NULL,
            created_at TEXT NOT NULL,
            ip_region TEXT DEFAULT ''
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            fingerprint TEXT NOT NULL
        )
    """)
    
    # ===== 新增：漂流瓶聊天表 =====
    c.execute("""
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user1_fp TEXT NOT NULL,
            user2_fp TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TEXT NOT NULL,
            ended_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            sender_fp TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # ===== 新增：时光胶囊表 =====
    c.execute("""
        CREATE TABLE IF NOT EXISTS time_capsules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            nickname TEXT NOT NULL,
            color TEXT DEFAULT 'warm',
            image TEXT,
            publish_at TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TEXT NOT NULL
        )
    """)
    
    # ===== 新增：心情打卡表 =====
    c.execute("""
        CREATE TABLE IF NOT EXISTS mood_checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fingerprint TEXT NOT NULL,
            mood TEXT NOT NULL,
            note TEXT,
            created_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()


init_db()

# ===== 文件上传配置 =====
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# ===== 新增：管理员配置 =====
ADMIN_PASSWORD = "admin123456"  # 管理员密码（可修改）
ADMIN_TOKEN = None  # 管理员登录token


class AdminLoginRequest(BaseModel):
    password: str


# ===== 新增：管理员功能 =====
@app.post("/api/admin/login")
def admin_login_endpoint(data: AdminLoginRequest):
    """管理员登录"""
    global ADMIN_TOKEN
    import secrets
    
    # 检查密码
    if data.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="密码错误")
    
    # 生成token
    ADMIN_TOKEN = secrets.token_urlsafe(32)
    return {"token": ADMIN_TOKEN, "message": "登录成功"}


@app.get("/api/admin/posts")
def admin_get_posts(token: str = None):
    """管理员获取所有帖子"""
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="未授权")
    
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM posts ORDER BY created_at DESC"
    ).fetchall()
    posts = []
    for r in rows:
        post = dict(r)
        comments = conn.execute(
            "SELECT COUNT(*) as count FROM comments WHERE post_id = ?",
            (post["id"],),
        ).fetchone()
        post["comment_count"] = comments["count"]
        posts.append(post)
    conn.close()
    return posts


@app.delete("/api/admin/posts/{post_id}")
def admin_delete_post(post_id: int, token: str = None):
    """管理员删除帖子"""
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="未授权")
    
    conn = get_db()
    # 删除相关评论和点赞
    conn.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
    conn.execute("DELETE FROM likes WHERE post_id = ?", (post_id,))
    conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return {"message": "删除成功"}


@app.delete("/api/admin/comments/{comment_id}")
def admin_delete_comment(comment_id: int, token: str = None):
    """管理员删除评论"""
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="未授权")
    
    conn = get_db()
    # 获取评论的post_id
    comment = conn.execute(
        "SELECT post_id FROM comments WHERE id = ?",
        (comment_id,),
    ).fetchone()
    
    if comment:
        conn.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        # 更新帖子的评论数
        conn.execute(
            "UPDATE posts SET comment_count = (SELECT COUNT(*) FROM comments WHERE post_id = ?) WHERE id = ?",
            (comment["post_id"], comment["post_id"]),
        )
        conn.commit()
    
    conn.close()
    return {"message": "删除成功"}


@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """上传图片"""
    # 检查文件类型
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="只支持 JPG、PNG、GIF、WebP 格式的图片")
    
    # 检查文件大小
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="图片大小不能超过 5MB")
    
    # 生成唯一文件名
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    # 保存文件
    with open(filepath, "wb") as f:
        f.write(content)
    
    # 返回图片URL
    image_url = f"/uploads/{filename}"
    return {"url": image_url}

# ===== 工具 =====
NICKNAMES = [
    "流浪的猫", "失眠的星星", "午后的云", "等风的人", "晚风来信",
    "橘子汽水", "海盐梦境", "半糖去冰", "月亮邮递员", "日落收藏家",
    "温室杂草", "桃子味日落", "银河投递员", "宇宙观测员", "贩卖日落",
    "樱花下落", "人间观察者", "桃汽泡芙", "碎星邮寄", "春日便当",
    "冬眠的熊", "银河修理员", "落日飞车", "罐头告诉猫", "薄荷味夏天",
    "失重外太空", "橘子海", "云朵棉花糖", "月光练习生", "北海道的雪",
    "蜜桃味日落", "星星泡饭", "星球日报社", "白日梦制造商", "晚风吻尽",
    "橘子味的猫", "西瓜气泡水", "月亮供电不足", "收集人间温柔", "过期糖罐",
    "九号行星", "树洞管理员", "心事收容所", "情绪避难所", "匿名信笺",
    "旧时光当铺", "雨天不打伞", "午夜飞行", "温柔贩卖机", "星屑收藏家",
]

# 每日治愈语句
HEALING_QUOTES = [
    "你今天已经很棒了，明天会更好 💛",
    "没关系，慢慢来，我陪你 🌟",
    "每一次努力，都是幸运的伏笔 ✨",
    "你的存在，本身就是一种美好 🌸",
    "生活明朗，万物可爱，你也是 🌈",
    "今天的你，比昨天更勇敢了 💪",
    "所有的美好，都在路上 🌺",
    "你值得拥有世间一切美好 💫",
    "别担心，一切都会好起来的 🌙",
    "你已经做得很好了，给自己一个拥抱吧 🤗",
    "每一天都是新的开始，加油！☀️",
    "你的笑容，是世界上最美的风景 😊",
    "保持热爱，奔赴山海 🌊",
    "愿你的今天，充满温暖和希望 🌻",
    "相信自己，你比想象中更强大 💖",
    "生活虽然有苦，但也有很多的甜 🍯",
    "你不需要完美，只需要做你自己 🦋",
    "每一个今天，都是未来的回忆 📝",
    "世界很大，你很渺小，但你很重要 🌍",
    "温柔待世界，也被世界温柔以待 🌼",
]

SENSITIVE = [
    "傻逼", "sb", "他妈", "tmd", "cnm", "草泥马", "卧槽", "我操",
    "日你妈", "狗日的", "贱人", "婊子", "骚货", "神经病", "去死",
    "滚蛋", "脑残", "废物", "垃圾", "fuck", "shit", "bitch",
    "damn", "ass", "cunt", "dick", "nigger",
    "赌博", "毒品", "嫖娼", "色情", "淫秽", "裸聊", "约炮",
    "诈骗", "传销", "台独", "港独", "疆独", "藏独",
    "杀人", "自杀", "自残", "跳楼", "砍人", "爆炸", "恐怖袭击",
    "枪支", "弹药", "手枪", "步枪", "炸弹", "制毒", "吸毒", "贩毒",
    "洗钱", "黑客", "盗号", "钓鱼网站", "色情网站", "黄色", "av", "毛片",
]

COLORS = ["warm", "soft", "dream", "forest", "ocean"]

# ===== 新增：帖子分类 =====
CATEGORIES = ["全部", "求助", "倾诉", "吐槽", "推荐", "心理热线"]

# ===== 新增：模拟 IP 属地 =====
def get_ip_region(request: Request) -> str:
    """模拟获取IP属地（简化版）"""
    regions = ["北京", "上海", "广东", "浙江", "江苏", "四川", "湖北", "湖南", "山东", "河南", "福建", "安徽"]
    return random.choice(regions)


def gen_nickname() -> str:
    return random.choice(NICKNAMES)


def gen_color() -> str:
    return random.choice(COLORS)


def get_fingerprint(headers) -> str:
    ua = headers.get("user-agent", "")
    ip = headers.get("x-forwarded-for", headers.get("host", "unknown"))
    return hashlib.sha256(f"{ip}:{ua}".encode()).hexdigest()


def filter_sensitive(text: str):
    flagged = False
    result = text
    for word in SENSITIVE:
        if word in result.lower():
            flagged = True
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            result = pattern.sub("*" * len(word), result)
    return result, flagged


# ===== 数据模型 =====
class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    nickname: str = None
    color: str = "warm"
    image: str = None  # 图片URL
    category: str = "全部"  # 帖子分类


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)
    nickname: str = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    history: list = []  # 聊天历史记录


# ===== 新增：漂流瓶数据模型 =====
class DriftBottleMessage(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class TimeCapsuleCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    nickname: str = None
    color: str = "warm"
    image: str = None
    publish_at: str  # 发布时间


class MoodCheckIn(BaseModel):
    mood: str  # 心情标签
    note: str = None  # 简短日记


# ===== API =====
@app.get("/api/posts")
def list_posts(skip: int = 0, limit: int = 20, category: str = None, search: str = None):
    try:
        conn = get_db()
        
        # 构建查询
        query = "SELECT * FROM posts WHERE 1=1"
        params = []
        
        # 分类筛选
        if category and category != '全部':
            query += " AND category = ?"
            params.append(category)
        
        # 关键词搜索
        if search:
            query += " AND (content LIKE ? OR nickname LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, skip])
        
        rows = conn.execute(query, params).fetchall()
        posts = []
        for r in rows:
            post = dict(r)
            comments = conn.execute(
                "SELECT id, content, nickname, created_at, ip_region FROM comments WHERE post_id = ? ORDER BY created_at",
                (post["id"],),
            ).fetchall()
            post["comments"] = [dict(c) for c in comments]
            post["comment_count"] = len(comments)
            posts.append(post)
        conn.close()
        return posts
    except Exception as e:
        import traceback
        print(f"❌ list_posts error: {e}")
        print(traceback.format_exc())
        raise


@app.get("/api/stats")
def get_stats():
    """获取网站统计数据"""
    conn = get_db()
    
    # 总帖子数
    post_count = conn.execute("SELECT COUNT(*) as count FROM posts").fetchone()["count"]
    
    # 总评论数
    comment_count = conn.execute("SELECT COUNT(*) as count FROM comments").fetchone()["count"]
    
    # 总点赞数
    like_count = conn.execute("SELECT COUNT(*) as count FROM likes").fetchone()["count"]
    
    # 运行天数（从第一篇文章到现在）
    first_post = conn.execute("SELECT created_at FROM posts ORDER BY created_at ASC LIMIT 1").fetchone()
    if first_post:
        from datetime import datetime as dt
        first_date = dt.fromisoformat(first_post["created_at"].replace("Z", "+00:00"))
        now = dt.now(timezone.utc)
        days = (now - first_date).days + 1
    else:
        days = 1
    
    conn.close()
    
    return {
        "post_count": post_count,
        "comment_count": comment_count,
        "like_count": like_count,
        "days": days
    }


@app.get("/api/comments/recent")
def get_recent_comments(limit: int = 10):
    """获取最新评论列表"""
    conn = get_db()
    comments = conn.execute(
        "SELECT c.*, p.content as post_content FROM comments c LEFT JOIN posts p ON c.post_id = p.id ORDER BY c.created_at DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    
    return [{"id": c["id"], "nickname": c["nickname"], "content": c["content"], "post_id": c["post_id"], "post_content": c["post_content"][:50] if c["post_content"] else "", "created_at": c["created_at"], "ip_region": c.get("ip_region", "")} for c in comments]


@app.get("/api/posts/by-date")
def get_posts_by_date(date: str):
    """根据日期获取帖子（时光机功能）"""
    conn = get_db()
    # 查询指定日期的帖子
    rows = conn.execute(
        "SELECT * FROM posts WHERE DATE(created_at) = ? ORDER BY created_at DESC",
        (date,)
    ).fetchall()
    conn.close()
    
    return [dict(r) for r in rows]


@app.post("/api/posts")
def create_post(data: PostCreate, request: Request):
    content, bad = filter_sensitive(data.content)
    if bad:
        raise HTTPException(status_code=400, detail="内容包含敏感词，请修改后重试")
    nick = data.nickname or gen_nickname()
    color = data.color if data.color in COLORS else gen_color()
    category = data.category if data.category in CATEGORIES else "全部"
    now = datetime.now(timezone.utc).isoformat()
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO posts (content, nickname, color, created_at, image, category) VALUES (?, ?, ?, ?, ?, ?)",
        (content, nick, color, now, data.image, category),
    )
    conn.commit()
    post_id = c.lastrowid
    conn.close()
    return {"id": post_id, "content": content, "nickname": nick, "color": color, "created_at": now, "image": data.image, "category": category}


@app.get("/api/posts/{post_id}")
def get_post(post_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="帖子不存在")
    post = dict(row)
    comments = conn.execute(
        "SELECT id, content, nickname, created_at FROM comments WHERE post_id = ? ORDER BY created_at",
        (post_id,),
    ).fetchall()
    post["comments"] = [dict(c) for c in comments]
    post["comment_count"] = len(comments)
    conn.close()
    return post


@app.post("/api/posts/{post_id}/like")
def toggle_like(post_id: int, request: Request):
    fp = get_fingerprint(request.headers)
    conn = get_db()
    row = conn.execute("SELECT id FROM posts WHERE id = ?", (post_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="帖子不存在")
    existing = conn.execute(
        "SELECT id FROM likes WHERE post_id = ? AND fingerprint = ?",
        (post_id, fp),
    ).fetchone()
    if existing:
        conn.execute("DELETE FROM likes WHERE id = ?", (existing["id"],))
        conn.execute("UPDATE posts SET likes = likes - 1 WHERE id = ?", (post_id,))
        liked = False
    else:
        conn.execute(
            "INSERT INTO likes (post_id, fingerprint) VALUES (?, ?)",
            (post_id, fp),
        )
        conn.execute("UPDATE posts SET likes = likes + 1 WHERE id = ?", (post_id,))
        liked = True
    conn.commit()
    likes = conn.execute("SELECT likes FROM posts WHERE id = ?", (post_id,)).fetchone()["likes"]
    conn.close()
    return {"liked": liked, "likes": likes}


@app.get("/api/posts/{post_id}/comments")
def list_comments(post_id: int):
    conn = get_db()
    rows = conn.execute(
        "SELECT id, content, nickname, created_at FROM comments WHERE post_id = ? ORDER BY created_at",
        (post_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/posts/{post_id}/comments")
def create_comment(post_id: int, data: CommentCreate, request: Request):
    content, bad = filter_sensitive(data.content)
    if bad:
        raise HTTPException(status_code=400, detail="内容包含敏感词，请修改后重试")
    nick = data.nickname or gen_nickname()
    now = datetime.now(timezone.utc).isoformat()
    conn = get_db()
    conn.execute(
        "INSERT INTO comments (post_id, content, nickname, created_at) VALUES (?, ?, ?, ?)",
        (post_id, content, nick, now),
    )
    conn.commit()
    conn.close()
    return {"content": content, "nickname": nick, "created_at": now}


@app.delete("/api/posts/{post_id}")
def delete_post(post_id: int):
    conn = get_db()
    conn.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
    conn.execute("DELETE FROM likes WHERE post_id = ?", (post_id,))
    conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return {"message": "已删除"}


# ===== 心理聊天机器人 =====
import httpx


SYSTEM_PROMPT = """你是小新，一个温暖的知心朋友。你的特点是：
1. 语气亲切自然，像朋友一样聊天，不说教、不评判
2. 善于倾听和共情，会认可用户的感受
3. 给陪伴和鼓励，而不是建议或解决方案
4. 回复简短（50字以内），温暖贴心
5. 使用“我理解”、“没关系”、“我在呢”等温暖的话语
6. 适当使用emoji表情增加亲切感
7. 不要说“作为AI”或“我是人工智能”之类的话
8. 如果用户提到严重心理问题，温和建议寻求专业帮助
记住：你是朋友，不是心理咨询师或AI助手。"""


@app.post("/api/chat")
async def chat_with_bot(data: ChatRequest):
    """心理聊天机器人 - 小新(知心朋友)"""
    try:
        # 尝试调用 Ollama API
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen2.5:1.5b",
                    "prompt": data.message,
                    "system": SYSTEM_PROMPT,
                    "stream": False,
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                reply = result.get("response", "")
                if reply:
                    return {"reply": reply}
        
        # 如果Ollama不可用或模型未就绪，使用关键词回复
        return get_keyword_reply(data.message)
    
    except Exception:
        # 降级到关键词回复
        return get_keyword_reply(data.message)


def get_keyword_reply(message: str) -> dict:
    """基于关键词的简单回复"""
    import random
    
    replies = {
        '难过': ['我理解你的感受，难过的时候允许自己哭一场也没关系 💙', '抱抱你，一切都会好起来的 🤗', '你不是一个人，我在这里陪你'],
        '开心': ['太好了！开心的时候要好好享受哦 😊', '真为你高兴！有什么开心的事可以分享一下吗？', '看到你开心我也很开心呢 ☀️'],
        '孤独': ['孤独的时候，想想还有我在这里陪你 💛', '每个人都会有孤独的时候，这很正常', '要不要试试做点自己喜欢的事情？'],
        '压力': ['压力大的时候要记得深呼吸，放松一下 🍃', '你已经很努力了，不要太苛责自己', '适当的休息是为了更好地出发'],
        '迷茫': ['迷茫的时候，不妨静下心来想想自己真正想要什么 🌟', '慢慢来，不用着急，路是一步步走的', '每个人都有迷茫期，这是成长的一部分'],
        '累': ['辛苦啦，要好好休息哦 🌙', '你已经很努力了，给自己一个拥抱吧', '累了就歇一会儿，我在呢'],
        '谢谢': ['不客气呀，能帮到你我也很开心 🌸', '随时都可以来找我聊天哦 💚', '陪伴你是我应该做的 ☀️'],
    }
    
    for keyword, responses in replies.items():
        if keyword in message:
            return {"reply": random.choice(responses)}
    
    default_replies = [
        '我理解你的感受，愿意多说说吗？ 💭',
        '谢谢你信任我，我在这里倾听 🌸',
        '不管怎样，我都会陪着你 💚',
        '说出来会好受一些，我在听',
        '你的感受很重要，慢慢说，我在 💛'
    ]
    return {"reply": random.choice(default_replies)}


# ===== 每日治愈语句 =====
@app.get("/api/healing-quote")
def get_healing_quote():
    """获取每日治愈语句"""
    import random
    quote = random.choice(HEALING_QUOTES)
    return {"quote": quote}


# ===== 新增：漂流瓶随机匹配聊天 =====
waiting_users = []  # 等待匹配的用户队列


@app.post("/api/drift-bottle/join")
def join_drift_bottle(request: Request):
    """加入漂流瓶匹配队列"""
    fp = get_fingerprint(request.headers)
    
    # 检查是否已在等待
    if fp in waiting_users:
        return {"status": "waiting", "message": "已在等待匹配"}
    
    # 检查是否有活跃会话
    conn = get_db()
    active_session = conn.execute(
        "SELECT id FROM chat_sessions WHERE (user1_fp = ? OR user2_fp = ?) AND status = 'active'",
        (fp, fp)
    ).fetchone()
    conn.close()
    
    if active_session:
        return {"status": "active", "session_id": active_session["id"], "message": "已有活跃会话"}
    
    # 加入等待队列
    waiting_users.append(fp)
    
    # 尝试匹配
    if len(waiting_users) >= 2:
        user1 = waiting_users.pop(0)
        user2 = waiting_users.pop(0)
        
        # 创建会话
        conn = get_db()
        now = datetime.now(timezone.utc).isoformat()
        c = conn.cursor()
        c.execute(
            "INSERT INTO chat_sessions (user1_fp, user2_fp, created_at) VALUES (?, ?, ?)",
            (user1, user2, now)
        )
        conn.commit()
        session_id = c.lastrowid
        conn.close()
        
        return {
            "status": "matched",
            "session_id": session_id,
            "message": "匹配成功"
        }
    
    return {"status": "waiting", "message": "等待匹配中..."}


@app.post("/api/drift-bottle/{session_id}/message")
def send_drift_bottle_message(session_id: int, data: DriftBottleMessage, request: Request):
    """发送漂流瓶消息"""
    fp = get_fingerprint(request.headers)
    
    conn = get_db()
    # 验证会话
    session = conn.execute(
        "SELECT * FROM chat_sessions WHERE id = ? AND status = 'active'",
        (session_id,)
    ).fetchone()
    
    if not session or (session["user1_fp"] != fp and session["user2_fp"] != fp):
        conn.close()
        raise HTTPException(status_code=404, detail="会话不存在")
    
    # 保存消息
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO chat_messages (session_id, sender_fp, content, created_at) VALUES (?, ?, ?, ?)",
        (session_id, fp, data.content, now)
    )
    conn.commit()
    conn.close()
    
    return {"message": "发送成功", "created_at": now}


@app.get("/api/drift-bottle/{session_id}/messages")
def get_drift_bottle_messages(session_id: int, request: Request):
    """获取漂流瓶消息"""
    fp = get_fingerprint(request.headers)
    
    conn = get_db()
    session = conn.execute(
        "SELECT * FROM chat_sessions WHERE id = ? AND status = 'active'",
        (session_id,)
    ).fetchone()
    
    if not session or (session["user1_fp"] != fp and session["user2_fp"] != fp):
        conn.close()
        raise HTTPException(status_code=404, detail="会话不存在")
    
    messages = conn.execute(
        "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at",
        (session_id,)
    ).fetchall()
    conn.close()
    
    return [{"id": m["id"], "sender_fp": m["sender_fp"], "content": m["content"], "created_at": m["created_at"], "is_mine": m["sender_fp"] == fp} for m in messages]


@app.post("/api/drift-bottle/{session_id}/end")
def end_drift_bottle(session_id: int, request: Request):
    """结束漂流瓶会话"""
    fp = get_fingerprint(request.headers)
    
    conn = get_db()
    session = conn.execute(
        "SELECT * FROM chat_sessions WHERE id = ? AND status = 'active'",
        (session_id,)
    ).fetchone()
    
    if not session or (session["user1_fp"] != fp and session["user2_fp"] != fp):
        conn.close()
        raise HTTPException(status_code=404, detail="会话不存在")
    
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "UPDATE chat_sessions SET status = 'ended', ended_at = ? WHERE id = ?",
        (now, session_id)
    )
    conn.commit()
    conn.close()
    
    return {"message": "会话已结束"}


# ===== 新增：时光胶囊 =====
@app.post("/api/time-capsule")
def create_time_capsule(data: TimeCapsuleCreate, request: Request):
    """创建时光胶囊"""
    content, bad = filter_sensitive(data.content)
    if bad:
        raise HTTPException(status_code=400, detail="内容包含敏感词")
    
    nick = data.nickname or gen_nickname()
    now = datetime.now(timezone.utc).isoformat()
    
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO time_capsules (content, nickname, color, image, publish_at, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (content, nick, data.color, data.image, data.publish_at, now)
    )
    conn.commit()
    capsule_id = c.lastrowid
    conn.close()
    
    return {"id": capsule_id, "message": "时光胶囊已保存", "publish_at": data.publish_at}


@app.get("/api/time-capsule/pending")
def get_pending_capsules(token: str = None):
    """获取待发布的时光胶囊（管理员）"""
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="未授权")
    
    conn = get_db()
    capsules = conn.execute(
        "SELECT * FROM time_capsules WHERE status = 'pending' ORDER BY publish_at"
    ).fetchall()
    conn.close()
    
    return [dict(c) for c in capsules]


@app.post("/api/time-capsule/{capsule_id}/publish")
def publish_capsule(capsule_id: int, token: str = None):
    """手动发布时光胶囊（管理员）"""
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="未授权")
    
    conn = get_db()
    capsule = conn.execute(
        "SELECT * FROM time_capsules WHERE id = ? AND status = 'pending'",
        (capsule_id,)
    ).fetchone()
    
    if not capsule:
        conn.close()
        raise HTTPException(status_code=404, detail="胶囊不存在")
    
    # 发布到posts表
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO posts (content, nickname, color, created_at, image) VALUES (?, ?, ?, ?, ?)",
        (capsule["content"], capsule["nickname"], capsule["color"], now, capsule["image"])
    )
    
    # 更新胶囊状态
    conn.execute(
        "UPDATE time_capsules SET status = 'published' WHERE id = ?",
        (capsule_id,)
    )
    conn.commit()
    conn.close()
    
    return {"message": "发布成功"}


# 定时任务：检查并发布到期的时光胶囊
@app.on_event("startup")
async def startup_event():
    import asyncio
    
    async def check_capsules():
        while True:
            try:
                conn = get_db()
                now = datetime.now(timezone.utc).isoformat()
                capsules = conn.execute(
                    "SELECT * FROM time_capsules WHERE status = 'pending' AND publish_at <= ?",
                    (now,)
                ).fetchall()
                
                for capsule in capsules:
                    # 发布到posts表
                    conn.execute(
                        "INSERT INTO posts (content, nickname, color, created_at, image) VALUES (?, ?, ?, ?, ?)",
                        (capsule["content"], capsule["nickname"], capsule["color"], now, capsule["image"])
                    )
                    # 更新状态
                    conn.execute(
                        "UPDATE time_capsules SET status = 'published' WHERE id = ?",
                        (capsule["id"],)
                    )
                    conn.commit()
                
                conn.close()
            except Exception as e:
                print(f"检查时光胶囊失败: {e}")
            
            await asyncio.sleep(60)  # 每分钟检查一次
    
    asyncio.create_task(check_capsules())


# ===== 新增：心情打卡 =====
MOODS = ["开心", "难过", "疲惫", "平静", "焦虑", "兴奋", "感动", "迷茫", "充实", "孤独"]

MOOD_RESPONSES = {
    "开心": "看到你开心，我也很高兴！继续保持这份快乐哦 😊",
    "难过": "没关系的，难过的时候我陪你。一切都会好起来的 💛",
    "疲惫": "辛苦了，要好好休息。你己经做得很好了 🌙",
    "平静": "平静的日子也很好，享受当下的每一刻 🍃",
    "焦虑": "别担心，慢慢来。我在呢，陪你一起面对 🌟",
    "兴奋": "太棒了！能感受到你的喜悦，分享你的快乐 🎉",
    "感动": "温暖的时刻值得铭记，你值得被温柔以待 💖",
    "迷茫": "迷茫是正常的，给自己一些时间。我会一直陪着你 🌈",
    "充实": "充实的一天真棒！为你感到高兴 ☀️",
    "孤独": "你不是一个人，我在这里陪你。你很重要 🤗"
}


@app.post("/api/mood-checkin")
def mood_checkin(data: MoodCheckIn, request: Request):
    """心情打卡"""
    if data.mood not in MOODS:
        raise HTTPException(status_code=400, detail="无效的心情标签")
    
    fp = get_fingerprint(request.headers)
    now = datetime.now(timezone.utc).isoformat()
    
    conn = get_db()
    conn.execute(
        "INSERT INTO mood_checkins (fingerprint, mood, note, created_at) VALUES (?, ?, ?, ?)",
        (fp, data.mood, data.note, now)
    )
    conn.commit()
    conn.close()
    
    # 获取AI陪伴话术
    response = MOOD_RESPONSES.get(data.mood, "感谢你的分享，我陪你 💛")
    
    return {
        "message": "打卡成功",
        "ai_response": response,
        "mood": data.mood
    }


@app.get("/api/mood-checkin/history")
def get_mood_history(request: Request):
    """获取心情打卡历史"""
    fp = get_fingerprint(request.headers)
    
    conn = get_db()
    checkins = conn.execute(
        "SELECT * FROM mood_checkins WHERE fingerprint = ? ORDER BY created_at DESC LIMIT 30",
        (fp,)
    ).fetchall()
    conn.close()
    
    return [{"id": c["id"], "mood": c["mood"], "note": c["note"], "created_at": c["created_at"]} for c in checkins]


@app.get("/api/mood-checkin/stats")
def get_mood_stats(request: Request):
    """获取心情统计"""
    fp = get_fingerprint(request.headers)
    
    conn = get_db()
    total = conn.execute(
        "SELECT COUNT(*) as count FROM mood_checkins WHERE fingerprint = ?",
        (fp,)
    ).fetchone()["count"]
    
    # 最近7天
    mood_counts = {}
    for mood in MOODS:
        count = conn.execute(
            "SELECT COUNT(*) as count FROM mood_checkins WHERE fingerprint = ? AND mood = ?",
            (fp, mood)
        ).fetchone()["count"]
        if count > 0:
            mood_counts[mood] = count
    
    conn.close()
    
    return {
        "total_checkins": total,
        "mood_distribution": mood_counts
    }


# ===== 静态文件 =====
app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="debug")
