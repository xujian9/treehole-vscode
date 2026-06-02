/**
 * 心语树洞 V2 - 三栏式布局前端逻辑
 */

const API_BASE = '';

const app = {
    state: {
        sort: 'latest',
        posts: [],
        skip: 0,
        limit: 10,
        hasMore: true,
        currentPostId: null,
        selectedColor: 'warm',
        selectedCategory: '全部',
        nickname: localStorage.getItem('treehole_nickname') || genNickname(),
        avatar: localStorage.getItem('treehole_avatar') || '🌿',
        bio: localStorage.getItem('treehole_bio') || '',
        currentUser: null,
        token: localStorage.getItem('treehole_token') || null,
        chatHistory: [],
        chatOpen: false,
        selectedImage: null,
        imageUploading: false,
        emojiBombActive: false,
        emojiBombInterval: null,
        currentCategory: '全部',
        searchKeyword: '',
        joinDate: localStorage.getItem('treehole_join_date') || new Date().toISOString(),
        postCount: 0,
    },

    init() {
        localStorage.setItem('treehole_nickname', this.state.nickname);
        this.bindEvents();
        this.loadPosts(true);
        this.loadStats();
        this.loadRecentComments();
        this.loadHealingQuote();
        this.checkAuth();
        this.updateUserProfileDisplay();
        
        // 更新昵称显示
        const nicknameDisplay = document.getElementById('nickname-display');
        if (nicknameDisplay) {
            nicknameDisplay.textContent = this.state.nickname;
        }
    },

    bindEvents() {
        const textarea = document.getElementById('publish-content');
        if (textarea) {
            textarea.addEventListener('input', () => {
                const el = document.getElementById('char-count');
                if (el) el.textContent = textarea.value.length;
            });
        }
        
        // 登录表单回车键支持
        const loginPassword = document.getElementById('login-password');
        if (loginPassword) {
            loginPassword.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.login();
            });
        }
        
        // 注册表单回车键支持
        const registerConfirmPassword = document.getElementById('register-confirm-password');
        if (registerConfirmPassword) {
            registerConfirmPassword.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.register();
            });
        }
    },

    // ===== 导航和页面切换 =====
    goHome() {
        this.state.currentCategory = '全部';
        this.state.searchKeyword = '';
        
        // 重置搜索框
        const searchInput = document.getElementById('search-input');
        if (searchInput) searchInput.value = '';
        
        // 重置分类标签
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.category === '全部');
        });
        
        this.loadPosts(true);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    showPublish() {
        document.getElementById('publish-modal').classList.remove('hidden');
        
        // 初始化昵称输入框
        const nicknameInput = document.getElementById('nickname-input');
        if (nicknameInput && !nicknameInput.value) {
            nicknameInput.value = this.state.nickname || '星星泡饭';
        }
    },

    closePublishModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('publish-modal').classList.add('hidden');
    },

    showDetail(postId) {
        this.state.currentPostId = postId;
        // 这里可以跳转到详情页或打开详情弹窗
        console.log('查看帖子详情:', postId);
    },

    // ===== 帖子加载 =====
    async loadPosts(reset = false) {
        if (reset) {
            this.state.skip = 0;
            this.state.posts = [];
            this.state.hasMore = true;
        }
        if (!this.state.hasMore) return;

        const listEl = document.getElementById('posts-list');
        if (this.state.skip === 0) {
            listEl.innerHTML = '<div class="loading">加载中...</div>';
        }

        try {
            let url = `${API_BASE}/api/posts?skip=${this.state.skip}&limit=${this.state.limit}`;
            
            // 添加分类参数
            if (this.state.currentCategory && this.state.currentCategory !== '全部') {
                url += `&category=${encodeURIComponent(this.state.currentCategory)}`;
            }
            
            // 添加搜索参数
            if (this.state.searchKeyword) {
                url += `&search=${encodeURIComponent(this.state.searchKeyword)}`;
            }
            
            const res = await fetch(url);
            const data = await res.json();
            
            if (!Array.isArray(data)) {
                this.showToast('加载失败');
                return;
            }
            
            if (data.length < this.state.limit) {
                this.state.hasMore = false;
            }
            
            if (reset) {
                this.state.posts = data;
            } else {
                this.state.posts.push(...data);
            }
            
            this.state.skip += data.length;
            this.renderPosts();
            
            // 更新加载更多按钮
            const loadMoreEl = document.getElementById('load-more');
            if (loadMoreEl) {
                loadMoreEl.style.display = this.state.hasMore ? 'block' : 'none';
            }
            
        } catch (error) {
            console.error('加载失败:', error);
            this.showToast('加载失败，请重试');
        }
    },

    loadMore() {
        this.loadPosts(false);
    },

    renderPosts() {
        const container = document.getElementById('posts-list');
        
        if (this.state.posts.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">🌱</div>
                    <p>还没有帖子，来做第一个分享的人吧！</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = this.state.posts.map(post => `
            <div class="post-card" onclick="app.showDetail(${post.id})">
                <div class="post-header">
                    <div class="post-author">
                        <div class="author-avatar">${post.avatar || '🌿'}</div>
                        <div class="author-info">
                            <div class="author-name">${this.escapeHtml(post.nickname)}</div>
                            <div class="author-meta">
                                ${post.ip_region || '未知属地'} · ${this.formatTime(post.created_at)}
                            </div>
                        </div>
                    </div>
                    <span class="post-category">${post.category || '全部'}</span>
                </div>
                
                <div class="post-content">${this.escapeHtml(post.content)}</div>
                
                ${post.image ? `<img class="post-image" src="${post.image}" alt="图片" onclick="event.stopPropagation()">` : ''}
                
                <div class="post-footer">
                    <button class="post-action" onclick="event.stopPropagation(); app.likePost(${post.id})">
                        🤗 抱抱 ${post.likes || 0}
                    </button>
                    <button class="post-action" onclick="event.stopPropagation(); app.showDetail(${post.id})">
                        💬 评论 ${post.comment_count || 0}
                    </button>
                </div>
            </div>
        `).join('');
    },

    // ===== 分类筛选 =====
    filterByCategory(category) {
        this.state.currentCategory = category;
        this.loadPosts(true);
        
        // 更新标签样式
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.category === category);
        });
    },

    // ===== 搜索功能 =====
    searchPosts() {
        const input = document.getElementById('search-input');
        this.state.searchKeyword = input.value.trim();
        this.loadPosts(true);
    },

    // ===== 点赞 =====
    async likePost(postId) {
        try {
            const res = await fetch(`${API_BASE}/api/posts/${postId}/like`, {
                method: 'POST',
            });
            const data = await res.json();
            
            if (res.ok) {
                // 更新本地状态
                const post = this.state.posts.find(p => p.id === postId);
                if (post) {
                    post.likes = data.likes;
                    this.renderPosts();
                }
                this.showToast(data.liked ? '抱抱成功 💛' : '已取消抱抱');
            }
        } catch (error) {
            console.error('点赞失败:', error);
            this.showToast('操作失败');
        }
    },

    // ===== 发布帖子 =====
    selectCategory(category) {
        this.state.selectedCategory = category;
        
        document.querySelectorAll('.category-tag').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.category === category);
        });
    },

    setColor(color) {
        this.state.selectedColor = color;
        document.querySelectorAll('.color-dot').forEach(dot => {
            dot.classList.toggle('active', dot.dataset.color === color);
        });
    },

    handleImageSelect(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        if (file.size > 5 * 1024 * 1024) {
            this.showToast('图片不能超过5MB');
            return;
        }
        
        this.state.selectedImage = file;
        
        const reader = new FileReader();
        reader.onload = (e) => {
            document.getElementById('preview-img').src = e.target.result;
            document.getElementById('upload-placeholder').classList.add('hidden');
            document.getElementById('image-preview').classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    },

    removeImage() {
        this.state.selectedImage = null;
        document.getElementById('image-input').value = '';
        document.getElementById('upload-placeholder').classList.remove('hidden');
        document.getElementById('image-preview').classList.add('hidden');
    },

    async uploadImage(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const res = await fetch(`${API_BASE}/api/upload-image`, {
                method: 'POST',
                body: formData,
            });
            
            const data = await res.json();
            if (res.ok) {
                return data.url;
            }
            return null;
        } catch (error) {
            console.error('上传失败:', error);
            return null;
        }
    },

    async submitPost() {
        const content = document.getElementById('publish-content').value.trim();
        if (!content) {
            this.showToast('写点什么吧 💭');
            return;
        }
        
        if (content.length < 5) {
            this.showToast('内容太短了，再写几句吧');
            return;
        }

        const btn = document.getElementById('publish-btn');
        const btnNormal = btn.querySelector('.btn-text-normal');
        const btnLoading = btn.querySelector('.btn-loading');
        
        // 显示加载状态
        btn.disabled = true;
        btnNormal.classList.add('hidden');
        btnLoading.classList.remove('hidden');

        try {
            let imageUrl = null;
            if (this.state.selectedImage) {
                imageUrl = await this.uploadImage(this.state.selectedImage);
                if (!imageUrl) {
                    throw new Error('图片上传失败');
                }
            }

            // 使用昵称输入框的值
            const nickname = document.getElementById('nickname-input').value.trim() || '流浪的猫';

            const postData = {
                content,
                nickname: nickname,
                color: this.state.selectedColor,
                category: this.state.selectedCategory || '全部',
                avatar: this.state.avatar
            };
            
            if (imageUrl) {
                postData.image = imageUrl;
            }

            const res = await fetch(`${API_BASE}/api/posts`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(postData)
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || '发布失败');

            this.showToast('心事已发送，愿它能被温柔接住 💚');
            
            // 重置表单
            document.getElementById('publish-content').value = '';
            document.getElementById('char-count').textContent = '0';
            this.removeImage();
            this.closePublishModal();
            
            // 刷新列表
            this.loadPosts(true);
            
            // 更新发帖数
            this.state.postCount++;

        } catch (error) {
            console.error('发布失败:', error);
            this.showToast(error.message || '发送失败，请稍后重试');
        } finally {
            // 恢复按钮状态
            btn.disabled = false;
            btnNormal.classList.remove('hidden');
            btnLoading.classList.add('hidden');
        }
    },

    // ===== 网站统计 =====
    async loadStats() {
        try {
            const res = await fetch(`${API_BASE}/api/stats`);
            const stats = await res.json();
            
            document.getElementById('stat-posts').textContent = stats.post_count;
            document.getElementById('stat-comments').textContent = stats.comment_count;
            document.getElementById('stat-days').textContent = stats.days;
        } catch (error) {
            console.error('加载统计失败:', error);
        }
    },

    // ===== 最新评论 =====
    async loadRecentComments() {
        try {
            const res = await fetch(`${API_BASE}/api/comments/recent?limit=10`);
            const comments = await res.json();
            
            const container = document.getElementById('recent-comments');
            
            if (comments.length === 0) {
                container.innerHTML = '<p class="empty-hint">暂无评论</p>';
                return;
            }
            
            container.innerHTML = comments.map(c => `
                <div class="recent-comment" onclick="app.showDetail(${c.post_id})" style="cursor: pointer;">
                    <div class="comment-nickname">${this.escapeHtml(c.nickname)}</div>
                    <div class="comment-content">${this.escapeHtml(c.content)}</div>
                    <div class="comment-post">回复了：${this.escapeHtml(c.post_content)}...</div>
                </div>
            `).join('');
        } catch (error) {
            console.error('加载评论失败:', error);
        }
    },

    // ===== 时光机 =====
    async loadPostsByDate() {
        const dateInput = document.getElementById('time-machine-date');
        const date = dateInput.value;
        
        if (!date) return;
        
        try {
            const res = await fetch(`${API_BASE}/api/posts/by-date?date=${date}`);
            const posts = await res.json();
            
            this.state.posts = posts;
            this.renderPosts();
            
            if (posts.length === 0) {
                this.showToast('这天还没有帖子');
            } else {
                this.showToast(`找到 ${posts.length} 条记录`);
            }
        } catch (error) {
            console.error('加载失败:', error);
            this.showToast('加载失败');
        }
    },

    // ===== 治愈语句 =====
    async loadHealingQuote() {
        const quoteEl = document.getElementById('healing-quote');
        
        try {
            const res = await fetch(`${API_BASE}/api/healing-quote`);
            const data = await res.json();
            
            if (res.ok) {
                quoteEl.textContent = data.quote;
            }
        } catch (error) {
            console.error('加载治愈语句失败:', error);
            quoteEl.textContent = '每一天都是新的开始 💛';
        }
    },

    // ===== 表情轰炸 =====
    toggleEmojiBomb() {
        if (this.state.emojiBombActive) {
            this.stopEmojiBomb();
        } else {
            this.startEmojiBomb();
        }
    },

    startEmojiBomb() {
        this.state.emojiBombActive = true;
        
        const yellowEmojis = ['😀', '😃', '😄', '😁', '😆', '😅', '🤣', '😂', '🙂', '🙃', '😉', '😊', '😇', '🥰', '😍', '🤩', '😘', '😗', '😚', '😙', '😋', '😛', '😜', '🤪', '😝', '🤑', '🤗', '🤭', '🤫', '🤔', '🤐', '🤨', '😐', '😑', '😶', '😏', '😒', '🙄', '😬', '🤥', '😌', '😔', '😪', '🤤', '😴', '😷', '🤒', '🤕', '🤢', '🤮'];
        
        const container = document.createElement('div');
        container.id = 'emoji-bomb-container';
        container.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:9999;overflow:hidden;';
        document.body.appendChild(container);
        
        for (let i = 0; i < 20; i++) {
            setTimeout(() => this.createEmoji(container, yellowEmojis), i * 100);
        }
        
        this.state.emojiBombInterval = setInterval(() => {
            if (this.state.emojiBombActive) {
                this.createEmoji(container, yellowEmojis);
            }
        }, 200);
        
        this.showToast('表情轰炸开始！🎉');
    },

    createEmoji(container, emojis) {
        const emoji = document.createElement('div');
        emoji.textContent = emojis[Math.floor(Math.random() * emojis.length)];
        emoji.style.cssText = `
            position: absolute;
            left: ${Math.random() * 100}%;
            top: -50px;
            font-size: ${2 + Math.random() * 4}rem;
            animation: emojiFall ${3 + Math.random() * 4}s linear forwards;
            pointer-events: auto;
            cursor: pointer;
        `;
        
        emoji.onclick = () => {
            emoji.style.transform = 'scale(1.5)';
            emoji.style.opacity = '0';
            setTimeout(() => emoji.remove(), 200);
        };
        
        container.appendChild(emoji);
        
        setTimeout(() => {
            if (emoji.parentNode) emoji.remove();
        }, 7000);
    },

    stopEmojiBomb() {
        this.state.emojiBombActive = false;
        if (this.state.emojiBombInterval) {
            clearInterval(this.state.emojiBombInterval);
            this.state.emojiBombInterval = null;
        }
        const container = document.getElementById('emoji-bomb-container');
        if (container) container.remove();
        this.showToast('表情轰炸停止');
    },

    // ===== AI聊天 =====
    toggleChat() {
        this.state.chatOpen = !this.state.chatOpen;
        const chatContainer = document.getElementById('chat-container');
        chatContainer.classList.toggle('hidden', !this.state.chatOpen);
    },

    async sendChatMessage() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        if (!message) return;
        
        input.value = '';
        this.appendChatMessage('user', message);
        
        this.state.chatHistory.push({ role: 'user', content: message });
        
        try {
            const res = await fetch(`${API_BASE}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message,
                    history: this.state.chatHistory.slice(-10)
                })
            });
            
            const data = await res.json();
            
            if (res.ok) {
                this.appendChatMessage('bot', data.reply);
                this.state.chatHistory.push({ role: 'assistant', content: data.reply });
            } else {
                this.appendChatMessage('bot', '抱歉，我暂时无法回复，请稍后再试 💛');
            }
        } catch (error) {
            console.error('聊天失败:', error);
            this.appendChatMessage('bot', '网络连接失败，请稍后重试 💛');
        }
    },

    appendChatMessage(type, content) {
        const container = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.innerHTML = `<div class="message-content">${this.escapeHtml(content)}</div>`;
        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    },

    // ===== 用户认证 =====
    checkAuth() {
        if (this.state.token) {
            // 已登录状态
            console.log('已登录');
        }
    },

    toggleAuthModal(tab = 'login') {
        document.getElementById('auth-modal').classList.remove('hidden');
        this.switchAuthTab(tab);
    },

    closeAuthModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('auth-modal').classList.add('hidden');
    },

    switchAuthTab(tab) {
        document.querySelectorAll('.auth-tab').forEach(t => {
            t.classList.toggle('active', t.dataset.tab === tab);
        });
        
        document.getElementById('login-form').classList.toggle('hidden', tab !== 'login');
        document.getElementById('register-form').classList.toggle('hidden', tab !== 'register');
    },

    async login() {
        const username = document.getElementById('login-username').value.trim();
        const password = document.getElementById('login-password').value;
        
        if (!username || !password) {
            this.showToast('请输入用户名和密码');
            return;
        }
        
        const btn = document.getElementById('login-btn');
        btn.disabled = true;
        btn.textContent = '登录中...';
        
        try {
            const res = await fetch(`${API_BASE}/api/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            
            const data = await res.json();
            
            if (res.ok) {
                this.state.token = data.token;
                this.state.currentUser = data.user;
                localStorage.setItem('treehole_token', data.token);
                
                this.showToast('登录成功！欢迎回来 🌳');
                
                // 清空表单
                document.getElementById('login-username').value = '';
                document.getElementById('login-password').value = '';
                
                // 关闭弹窗
                setTimeout(() => {
                    this.closeAuthModal();
                    this.updateUserProfileDisplay();
                }, 300);
            } else {
                this.showToast(data.detail || '登录失败，请检查用户名和密码');
            }
        } catch (error) {
            console.error('登录失败:', error);
            this.showToast('登录失败，请稍后重试');
        } finally {
            btn.disabled = false;
            btn.textContent = '登录';
        }
    },

    async register() {
        const username = document.getElementById('register-username').value.trim();
        const password = document.getElementById('register-password').value;
        const confirmPassword = document.getElementById('register-confirm-password').value;
        
        // 验证用户名
        if (!username || username.length < 3) {
            this.showToast('用户名至少3位');
            return;
        }
        
        // 验证密码
        if (!password || password.length < 6) {
            this.showToast('密码至少6位');
            return;
        }
        
        // 验证确认密码
        if (password !== confirmPassword) {
            this.showToast('两次密码输入不一致');
            return;
        }
        
        const btn = document.getElementById('register-btn');
        btn.disabled = true;
        btn.textContent = '注册中...';
        
        try {
            const res = await fetch(`${API_BASE}/api/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            
            const data = await res.json();
            
            if (res.ok) {
                this.showToast('注册成功！请登录 ✨');
                // 清空表单
                document.getElementById('register-username').value = '';
                document.getElementById('register-password').value = '';
                document.getElementById('register-confirm-password').value = '';
                // 切换到登录页
                setTimeout(() => this.switchAuthTab('login'), 500);
            } else {
                this.showToast(data.detail || '注册失败');
            }
        } catch (error) {
            console.error('注册失败:', error);
            this.showToast('注册失败，请稍后重试');
        } finally {
            btn.disabled = false;
            btn.textContent = '注册';
        }
    },

    logout() {
        this.state.token = null;
        this.state.currentUser = null;
        localStorage.removeItem('treehole_token');
        this.showToast('已退出登录');
    },

    // ===== 工具函数 =====
    showToast(message, duration = 2000) {
        const toast = document.createElement('div');
        toast.textContent = message;
        toast.style.cssText = `
            position: fixed;
            bottom: 100px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(0,0,0,0.8);
            color: #fff;
            padding: 12px 24px;
            border-radius: 24px;
            font-size: 0.95rem;
            z-index: 10000;
            animation: toastIn 0.3s ease;
        `;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.style.animation = 'toastOut 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },

    formatTime(iso) {
        const d = new Date(iso);
        const now = new Date();
        const diff = (now - d) / 1000;
        
        if (diff < 60) return '刚刚';
        if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`;
        if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`;
        if (diff < 604800) return `${Math.floor(diff / 86400)}天前`;
        
        return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    },

    // ===== 用户资料功能 =====
    
    // 生成随机昵称
    generateRandomNickname() {
        const adjectives = [
            '星星', '云朵', '晚风', '清晨', '月光',
            '暖阳', '微光', '小雨', '花', '落叶',
            '彩虹', '雪花', '流', '梦', '时光'
        ];
        
        const nouns = [
            '泡饭', '邮递员', '收藏家', '旅行者', '诗人',
            '画家', '歌手', '舞者', '摄影师', '作家',
            '捕手', '守护者', '使者', '精灵', '仙人'
        ];
        
        const randomAdj = adjectives[Math.floor(Math.random() * adjectives.length)];
        const randomNoun = nouns[Math.floor(Math.random() * nouns.length)];
        
        const newNickname = randomAdj + randomNoun;
        
        const input = document.getElementById('nickname-input');
        if (input) {
            input.value = newNickname;
            // 添加动画效果
            input.style.transform = 'scale(1.05)';
            setTimeout(() => {
                input.style.transform = 'scale(1)';
            }, 200);
        }
    },
    
    updateUserProfileDisplay() {
        // 更新左侧导航栏的用户信息
        const avatarDisplay = document.getElementById('user-avatar-display');
        const nameDisplay = document.getElementById('user-name-display');
        const bioDisplay = document.getElementById('user-bio-display');
        const authWidget = document.getElementById('sidebar-auth');
        const profileWidget = document.getElementById('user-profile-widget');
        
        if (avatarDisplay) avatarDisplay.textContent = this.state.avatar;
        if (nameDisplay) nameDisplay.textContent = this.state.nickname;
        if (bioDisplay) bioDisplay.textContent = this.state.bio || '点击修改资料';
        
        // 根据登录状态显示不同组件
        if (this.state.token) {
            if (authWidget) authWidget.classList.add('hidden');
            if (profileWidget) profileWidget.classList.remove('hidden');
        } else {
            if (authWidget) authWidget.classList.remove('hidden');
            if (profileWidget) profileWidget.classList.add('hidden');
        }
    },

    selectAvatar(avatar) {
        this.state.avatar = avatar;
        
        // 更新选中状态
        document.querySelectorAll('.avatar-option').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.avatar === avatar);
        });
    },

    showProfile() {
        // 填充当前资料
        document.getElementById('profile-nickname').value = this.state.nickname;
        document.getElementById('profile-bio').value = this.state.bio;
        
        // 设置头像选中状态
        document.querySelectorAll('.avatar-option').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.avatar === this.state.avatar);
        });
        
        // 显示加入时间
        const joinDate = new Date(this.state.joinDate);
        document.getElementById('profile-join-date').textContent = 
            `${joinDate.getFullYear()}-${String(joinDate.getMonth() + 1).padStart(2, '0')}-${String(joinDate.getDate()).padStart(2, '0')}`;
        
        // 显示帖子数
        document.getElementById('profile-post-count').textContent = this.state.postCount;
        
        // 显示弹窗
        document.getElementById('profile-modal').classList.remove('hidden');
    },

    closeProfileModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('profile-modal').classList.add('hidden');
    },

    saveProfile() {
        const newNickname = document.getElementById('profile-nickname').value.trim();
        const newBio = document.getElementById('profile-bio').value.trim();
        
        if (!newNickname || newNickname.length < 2) {
            this.showToast('昵称至少2个字符');
            return;
        }
        
        if (newNickname.length > 20) {
            this.showToast('昵称最多20个字符');
            return;
        }
        
        const btn = document.getElementById('save-profile-btn');
        btn.disabled = true;
        btn.textContent = '保存中...';
        
        try {
            // 保存到本地存储
            this.state.nickname = newNickname;
            this.state.bio = newBio;
            
            localStorage.setItem('treehole_nickname', newNickname);
            localStorage.setItem('treehole_avatar', this.state.avatar);
            localStorage.setItem('treehole_bio', newBio);
            localStorage.setItem('treehole_join_date', this.state.joinDate);
            
            // 更新显示
            this.updateUserProfileDisplay();
            
            const nicknameDisplay = document.getElementById('nickname-display');
            if (nicknameDisplay) {
                nicknameDisplay.textContent = newNickname;
            }
            
            this.showToast('资料保存成功 ✨');
            this.closeProfileModal();
            
        } catch (error) {
            console.error('保存失败:', error);
            this.showToast('保存失败');
        } finally {
            btn.disabled = false;
            btn.textContent = '保存';
        }
    },

    logout() {
        if (!confirm('确定要退出登录吗？')) return;
        
        this.state.token = null;
        this.state.currentUser = null;
        localStorage.removeItem('treehole_token');
        
        this.updateUserProfileDisplay();
        this.showToast('已退出登录');
    },
};

// ===== 辅助函数 =====
function genNickname() {
    const pool = [
        "流浪的猫", "失眠的星星", "午后的云", "等风的人", "晚风来信",
        "橘子汽水", "海盐梦境", "半糖去冰", "月亮邮递员", "日落收藏家",
        "温室杂草", "桃子味日落", "银河投递员", "宇宙观测员", "贩卖日落",
        "樱花下落", "人间观察者", "桃汽泡芙", "碎星邮寄", "春日便当",
        "冬眠的熊", "银河修理员", "落日飞车", "罐头告诉猫", "薄荷味夏天",
        "失重外太空", "橘子海", "云朵棉花糖", "月光练习生", "北海道的雪",
        "蜜桃味日落", "星星泡饭", "星球日报社", "白日梦制造商", "晚风吻尽",
        "橘子味的猫", "西瓜气泡水", "月亮供电不足", "收集人间温柔", "过期糖罐",
    ];
    return pool[Math.floor(Math.random() * pool.length)];
}

// 启动
document.addEventListener('DOMContentLoaded', () => {
    app.init();
});

// 添加CSS动画
const style = document.createElement('style');
style.textContent = `
    @keyframes emojiFall {
        0% {
            transform: translateY(0) rotate(0deg);
            opacity: 1;
        }
        100% {
            transform: translateY(100vh) rotate(360deg);
            opacity: 0;
        }
    }
    
    @keyframes toastIn {
        from {
            opacity: 0;
            transform: translateX(-50%) translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateX(-50%) translateY(0);
        }
    }
    
    @keyframes toastOut {
        from {
            opacity: 1;
            transform: translateX(-50%) translateY(0);
        }
        to {
            opacity: 0;
            transform: translateX(-50%) translateY(20px);
        }
    }
    
    .loading {
        text-align: center;
        padding: 40px;
        color: var(--text-muted);
    }
    
    .empty-state {
        text-align: center;
        padding: 60px 20px;
    }
    
    .empty-icon {
        font-size: 4rem;
        margin-bottom: 16px;
    }
    
    .empty-hint {
        text-align: center;
        color: var(--text-muted);
        padding: 20px;
    }
`;
document.head.appendChild(style);
