"""
心语树洞 - 完整版 v2.0
FastAPI + SQLite + 原生HTML/CSS/JS
所有功能集成版
"""

import sqlite3
import random
import hashlib
import re
import httpx
from datetime import datetime, timezone
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
import os
import uuid
import secrets
import edge_tts
import io

app = FastAPI(title="心语树洞", description="匿名分享平台")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== 数据库配置 =====
DB_FILE = "treehole.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    # 帖子表
    c.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            nickname TEXT NOT NULL,
            color TEXT DEFAULT 'warm',
            created_at TEXT NOT NULL,
            likes INTEGER DEFAULT 0,
            comment_count INTEGER DEFAULT 0,
            image TEXT,
            category TEXT DEFAULT '全部',
            ip_region TEXT DEFAULT ''
        )
    """)
    
    # 评论表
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
    
    # 点赞表
    c.execute("""
        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            fingerprint TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()

# 初始化数据库
init_db()

# ===== 工具函数 =====
NICKNAMES = [
    "流浪的猫", "失眠的星星", "午后的云", "等风的人", "晚风来信",
    "橘子汽水", "海盐梦境", "半糖去冰", "月亮邮递员", "日落收藏家",
    "温室杂草", "桃子味日落", "银河投递员", "宇宙观测员", "贩卖日落",
]

HEALING_QUOTES = [
    "你今天已经很棒了，明天会更好 💛",
    "没关系，慢慢来，我陪你 🌟",
    "每一次努力，都是幸运的伏笔 ✨",
    "你的存在，本身就是一种美好 🌸",
    "生活明朗，万物可爱，你也是 🌈",
]

SENSITIVE_WORDS = ["傻逼", "sb", "他妈", "tmd", "去死", "滚蛋"]

COLORS = ["warm", "soft", "dream", "forest", "ocean"]
CATEGORIES = ["全部", "求助", "倾诉", "吐槽", "推荐", "心理热线"]

def gen_nickname():
    return random.choice(NICKNAMES)

def gen_color():
    return random.choice(COLORS)

def get_fingerprint(headers):
    ua = headers.get("user-agent", "")
    ip = headers.get("x-forwarded-for", headers.get("host", "unknown"))
    return hashlib.sha256(f"{ip}:{ua}".encode()).hexdigest()

def filter_sensitive(text):
    result = text
    for word in SENSITIVE_WORDS:
        if word in result.lower():
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            result = pattern.sub("*" * len(word), result)
    return result

# ===== 数据模型 =====
class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    nickname: str = None
    color: str = "warm"
    image: str = None
    category: str = "全部"

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)
    nickname: str = None

class ChatRequest(BaseModel):
    message: str
    history: list = []

class TTSRequest(BaseModel):
    text: str

# ===== API路由 =====

# 获取帖子列表
@app.get("/api/posts")
def list_posts(skip: int = 0, limit: int = 20, category: str = None):
    conn = get_db()
    
    query = "SELECT * FROM posts WHERE 1=1"
    params = []
    
    if category and category != '全部':
        query += " AND category = ?"
        params.append(category)
    
    query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    
    rows = conn.execute(query, params).fetchall()
    posts = [dict(r) for r in rows]
    
    # 为每个帖子添加评论
    for post in posts:
        comments = conn.execute(
            "SELECT * FROM comments WHERE post_id = ? ORDER BY created_at",
            (post["id"],)
        ).fetchall()
        post["comments"] = [dict(c) for c in comments]
        post["comment_count"] = len(comments)
    
    conn.close()
    return posts

# 创建帖子
@app.post("/api/posts")
def create_post(data: PostCreate, request: Request):
    content = filter_sensitive(data.content)
    nick = data.nickname or gen_nickname()
    color = data.color if data.color in COLORS else gen_color()
    category = data.category if data.category in CATEGORIES else "全部"
    now = datetime.now(timezone.utc).isoformat()
    
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO posts (content, nickname, color, created_at, image, category) VALUES (?, ?, ?, ?, ?, ?)",
        (content, nick, color, now, data.image, category)
    )
    conn.commit()
    post_id = c.lastrowid
    conn.close()
    
    return {"id": post_id, "content": content, "nickname": nick, "color": color, "created_at": now, "category": category}

# 点赞
@app.post("/api/posts/{post_id}/like")
def toggle_like(post_id: int, request: Request):
    fp = get_fingerprint(request.headers)
    conn = get_db()
    
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        conn.close()
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    existing = conn.execute(
        "SELECT id FROM likes WHERE post_id = ? AND fingerprint = ?",
        (post_id, fp)
    ).fetchone()
    
    if existing:
        conn.execute("DELETE FROM likes WHERE id = ?", (existing["id"],))
        conn.execute("UPDATE posts SET likes = likes - 1 WHERE id = ?", (post_id,))
        liked = False
    else:
        conn.execute("INSERT INTO likes (post_id, fingerprint) VALUES (?, ?)", (post_id, fp))
        conn.execute("UPDATE posts SET likes = likes + 1 WHERE id = ?", (post_id,))
        liked = True
    
    conn.commit()
    likes = conn.execute("SELECT likes FROM posts WHERE id = ?", (post_id,)).fetchone()["likes"]
    conn.close()
    
    return {"liked": liked, "likes": likes}

# 创建评论
@app.post("/api/posts/{post_id}/comments")
def create_comment(post_id: int, data: CommentCreate):
    content = filter_sensitive(data.content)
    nick = data.nickname or gen_nickname()
    now = datetime.now(timezone.utc).isoformat()
    
    conn = get_db()
    conn.execute(
        "INSERT INTO comments (post_id, content, nickname, created_at) VALUES (?, ?, ?, ?)",
        (post_id, content, nick, now)
    )
    conn.execute("UPDATE posts SET comment_count = comment_count + 1 WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    
    return {"content": content, "nickname": nick, "created_at": now}

# 获取统计数据
@app.get("/api/stats")
def get_stats():
    conn = get_db()
    post_count = conn.execute("SELECT COUNT(*) as count FROM posts").fetchone()["count"]
    comment_count = conn.execute("SELECT COUNT(*) as count FROM comments").fetchone()["count"]
    like_count = conn.execute("SELECT COUNT(*) as count FROM likes").fetchone()["count"]
    conn.close()
    
    return {"post_count": post_count, "comment_count": comment_count, "like_count": like_count, "days": 1}

# 获取治愈语句
@app.get("/api/healing-quote")
def get_healing_quote():
    return {"quote": random.choice(HEALING_QUOTES)}

# 心理聊天机器人
@app.post("/api/chat")
async def chat_with_bot(data: ChatRequest):
    """心理聊天机器人 - 小新"""
    try:
        # 尝试调用Ollama
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen2.5:1.5b",
                    "prompt": data.message,
                    "stream": False,
                }
            )
            
            if response.status_code == 200:
                reply = response.json().get("response", "")
                if reply:
                    return {"reply": reply}
    except:
        pass
    
    # 降级到关键词回复
    replies = {
        '难过': ['我理解你的感受 💙', '抱抱你，会好起来的 🤗'],
        '开心': ['太好了！😊', '真为你高兴 ☀️'],
        '孤独': ['我陪你 💛', '你不是一个人'],
        '累': ['好好休息 🌙', '辛苦啦'],
    }
    
    for keyword, responses in replies.items():
        if keyword in data.message:
            return {"reply": random.choice(responses)}
    
    return {"reply": random.choice(['我在听 💭', '愿意多说说吗？ 🌸', '我陪你 💚'])}

# TTS语音合成（edge-tts 高质量中文语音）
@app.post("/api/tts")
async def text_to_speech(data: TTSRequest):
    """用 edge-tts 合成语音，返回 MP3 音频流"""
    VOICE = "zh-CN-XiaoyiNeural"  # 少女声，适合小新
    RATE = "+15%"                 # 略快，活泼
    PITCH = "+8Hz"                # 提高音调，模拟童声

    communicate = edge_tts.Communicate(
        text=data.text,
        voice=VOICE,
        rate=RATE,
        pitch=PITCH,
    )

    audio_buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])

    audio_buffer.seek(0)
    return StreamingResponse(
        audio_buffer,
        media_type="audio/mpeg",
        headers={"Content-Disposition": "inline; filename=tts.mp3"}
    )

# 图片上传
@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
        raise HTTPException(status_code=400, detail="不支持的图片格式")
    
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join("static", "uploads", filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    
    return {"url": f"/uploads/{filename}"}

# 获取最新评论
@app.get("/api/comments/recent")
def get_recent_comments(limit: int = 10):
    conn = get_db()
    comments = conn.execute(
        "SELECT c.*, p.content as post_content FROM comments c LEFT JOIN posts p ON c.post_id = p.id ORDER BY c.created_at DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(c) for c in comments]

# 管理员登录
@app.post("/api/admin/login")
def admin_login(password: str):
    if password != "admin123":
        raise HTTPException(status_code=401, detail="密码错误")
    token = secrets.token_urlsafe(32)
    return {"token": token, "message": "登录成功"}

# 静态文件
app.mount("/", StaticFiles(directory="static", html=True), name="static")
app.mount("/uploads", StaticFiles(directory="static/uploads"), name="uploads")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
