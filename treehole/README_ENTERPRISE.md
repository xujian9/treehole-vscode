# 心语树洞企业版 v2.0

> 企业级匿名树洞系统 - AI暖心回信、漂流树洞、情绪月报

## ✨ 核心功能

### 1. AI暖心回信
- 接入Ollama本地大模型（mistral）
- 自动识别情绪分类（倾诉/吐槽/求助）
- 生成不同风格安慰回信
- 全局异常捕获，统一Toast提示

### 2. 漂流树洞
- 发帖可选投入漂流瓶
- 每人每日3次捞瓶次数
- 随机匹配陌生人查看并匿名回信
- 全程双方隐私隔离

### 3. 情绪月报
- 自动统计用户发帖情绪
- 发布频次分析
- 可视化情绪图表卡片
- 支持图片保存

### 4. 企业级后台管理
- 管理员登录、权限分级
- 内容管理（批量删除、违规下架）
- 用户管理（封禁违规账号）
- 分类管理（自定义增删改）
- 数据看板（统计仪表盘）

### 5. 完善用户系统
- 注册/登录/记住登录态
- 修改昵称/头像
- 个人中心（我的发帖/收藏/AI回信/漂流瓶记录）

## 🏗️ 技术架构

### 技术栈
- **后端**: FastAPI + SQLAlchemy + MySQL
- **前端**: 原生HTML5 + CSS3 + JavaScript
- **AI**: Ollama (mistral模型)
- **部署**: Vercel + PWA支持

### 分层架构
```
├── 控制层 (Controllers) - HTTP路由
├── 服务层 (Services) - 业务逻辑
├── 数据层 (Models) - 数据库模型
├── 中间件 (Middleware) - 全局处理
└── 工具类 (Utils) - 通用工具
```

## 📁 项目结构

```
treehole/
├── app/
│   ├── main.py                    # 应用入口
│   ├── config.py                  # 配置管理
│   ├── dependencies.py            # 依赖注入
│   ├── controllers/               # 控制层（8个路由）
│   ├── services/                  # 服务层（6个服务）
│   ├── models/                    # 数据模型层（8个模型）
│   ├── schemas/                   # Pydantic模式
│   ├── middleware/                # 中间件
│   └── utils/                     # 工具类
├── static/                        # 静态资源
├── migrations/
│   └── init_mysql.sql             # 数据库初始化
├── vercel.json                    # Vercel部署配置
├── requirements-enterprise.txt    # Python依赖
├── .env.example                   # 环境变量示例
└── start_enterprise.py            # 启动脚本
```

## 🚀 快速开始

### 环境要求
- Python 3.8+
- MySQL 8.0+
- Ollama（可选，用于AI功能）

### 1. 安装MySQL

```bash
# Windows: 下载并安装 MySQL 8.0
# https://dev.mysql.com/downloads/mysql/

# 创建数据库
mysql -u root -p
CREATE DATABASE treehole CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;
```

### 2. 初始化数据库

```bash
mysql -u root -p treehole < migrations/init_mysql.sql
```

### 3. 安装依赖

```bash
pip install -r requirements-enterprise.txt
```

### 4. 配置环境变量

```bash
# 复制环境变量文件
cp .env.example .env

# 编辑 .env 文件，填入你的MySQL配置
```

### 5. 安装Ollama（可选）

```bash
# Windows: 下载并安装 Ollama
# https://ollama.ai

# 拉取mistral模型
ollama pull mistral

# 启动Ollama
ollama serve
```

### 6. 启动服务

```bash
# 方式1: 使用启动脚本
python start_enterprise.py

# 方式2: 直接运行
python -m app.main

# 访问: http://localhost:8000
# API文档: http://localhost:8000/docs
```

## 📡 API接口

### 认证相关
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户
- `PUT /api/auth/me` - 更新用户信息

### 帖子相关
- `POST /api/posts/` - 创建帖子
- `GET /api/posts/` - 获取帖子列表
- `GET /api/posts/{id}` - 获取帖子详情
- `PUT /api/posts/{id}` - 更新帖子
- `DELETE /api/posts/{id}` - 删除帖子

### AI回信
- `POST /api/ai/reply/{post_id}` - 生成AI回信
- `GET /api/ai/reply/{post_id}` - 获取AI回信

### 漂流瓶
- `POST /api/drift/bottle/{post_id}` - 投入漂流瓶
- `GET /api/drift/quota` - 获取捞瓶配额
- `GET /api/drift/random` - 随机捞瓶
- `POST /api/drift/bottle/{id}/reply` - 回复漂流瓶

### 情绪月报
- `GET /api/emotion/monthly-report` - 获取月报
- `GET /api/emotion/chart-data` - 获取图表数据

### 用户中心
- `GET /api/user/center/my-posts` - 我的发帖
- `GET /api/user/center/stats` - 用户统计

### 评论
- `POST /api/comments/` - 创建评论
- `GET /api/comments/post/{id}` - 获取评论列表
- `DELETE /api/comments/{id}` - 删除评论

## 🌐 Vercel部署

### 1. 安装Vercel CLI

```bash
npm i -g vercel
```

### 2. 登录Vercel

```bash
vercel login
```

### 3. 部署

```bash
vercel

# 生产环境部署
vercel --prod
```

### 4. 配置环境变量

在Vercel控制台添加：
- `DATABASE_URL` - MySQL连接字符串
- `SECRET_KEY` - JWT密钥
- `OLLAMA_HOST` - Ollama主机地址

## 📱 PWA支持

### 添加到手机桌面

1. 在浏览器中打开网站
2. 点击浏览器菜单
3. 选择"添加到主屏幕"
4. 即可像原生应用一样使用

## 🔐 安全特性

- ✅ JWT Token认证
- ✅ 密码BCrypt加密
- ✅ XSS防护
- ✅ SQL注入防护
- ✅ 图片格式校验
- ✅ 表单参数验证
- ✅ 全局异常捕获

## 📊 数据库表

- `users` - 用户表
- `posts` - 帖子表
- `comments` - 评论表
- `ai_replies` - AI回信表
- `drift_bottles` - 漂流瓶表
- `drift_quota` - 捞瓶配额表
- `emotion_logs` - 情绪日志表
- `categories` - 分类表
- `admin_logs` - 管理日志表

## 🎯 开发计划

- [x] 企业级架构搭建
- [x] 用户认证系统
- [x] AI暖心回信
- [x] 漂流树洞
- [x] 情绪月报
- [ ] 前端UI实现
- [ ] 后台管理界面
- [ ] PWA完整支持
- [ ] 性能优化
- [ ] 单元测试

## 📝 默认账号

### 管理员
- 用户名: `admin`
- 密码: `admin123`

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 开源协议

MIT License

## 💬 联系方式

如有问题或建议，请提交Issue。

---

**心语树洞** - 匿名分享，寻找共鸣 💚
