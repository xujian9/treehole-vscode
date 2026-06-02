/**
 * 心语树洞 - 前端应用 (简化版)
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
        nickname: localStorage.getItem('treehole_nickname') || genNickname(),
        currentUser: null,
        token: localStorage.getItem('treehole_token') || null,
        chatHistory: [],
        chatOpen: false,
        selectedImage: null,  // 选中的图片
        imageUploading: false,  // 图片上传中
        emojiBombActive: false,  // 表情轰炸是否激活
        emojiBombInterval: null,  // 表情轰炸定时器
        capsuleMode: false,  // 是否为时光胶囊模式
    },

    init() {
        localStorage.setItem('treehole_nickname', this.state.nickname);
        this.bindEvents();
        this.goHome();
        this.loadPosts(true);
        this.checkAuth();
        this.loadHealingQuote();  // 加载每日治愈语句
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
        const regPassword = document.getElementById('reg-password');
        if (regPassword) {
            regPassword.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.register();
            });
        }
        
        // 评论输入框回车键支持
        const commentInput = document.getElementById('comment-input');
        if (commentInput) {
            commentInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.submitComment();
                }
            });
        }
        
        // 聊天输入框回车键支持
        const chatInput = document.getElementById('chat-input');
        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendChat();
                }
            });
            
            // 自动调整高度
            chatInput.addEventListener('input', function() {
                this.style.height = 'auto';
                this.style.height = Math.min(this.scrollHeight, 100) + 'px';
            });
        }
    },

    // ===== 页面切换 =====
    goHome(e) {
        if (e) e.preventDefault();
        this.hideAllPages();
        document.getElementById('page-home').classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    showPublish() {
        this.hideAllPages();
        document.getElementById('page-publish').classList.remove('hidden');
        const hint = document.getElementById('nickname-hint');
        if (hint) hint.querySelector('b').textContent = this.state.nickname;
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    showDetail(postId) {
        this.state.currentPostId = postId;
        this.hideAllPages();
        document.getElementById('page-detail').classList.remove('hidden');
        this.loadPostDetail(postId);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    hideAllPages() {
        document.querySelectorAll('.page').forEach(p => p.classList.add('hidden'));
    },

    // ===== 帖子列表 =====
    async loadPosts(reset = false) {
        if (reset) {
            this.state.skip = 0;
            this.state.posts = [];
            this.state.hasMore = true;
        }
        if (!this.state.hasMore) return;

        const listEl = document.getElementById('posts-list');
        if (this.state.skip === 0) {
            listEl.innerHTML = '<div class="skeleton skeleton-card"></div><div class="skeleton skeleton-card"></div>';
        }

        try {
            const res = await fetch(`${API_BASE}/api/posts?skip=${this.state.skip}&limit=${this.state.limit}`);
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
            const loadMoreEl = document.getElementById('load-more');
            if (loadMoreEl) loadMoreEl.style.display = this.state.hasMore ? 'block' : 'none';
        } catch (err) {
            console.error(err);
            this.showToast('网络错误');
        }
    },

    renderPosts() {
        const listEl = document.getElementById('posts-list');
        if (this.state.posts.length === 0) {
            listEl.innerHTML = `
                <div class="empty-state">
                    <div class="icon">&#127807;</div>
                    <p>还没有树洞，来写下第一条心事吧</p>
                </div>
            `;
            return;
        }
        listEl.innerHTML = this.state.posts.map(post => this.createPostHTML(post)).join('');
    },

    createPostHTML(post, isDetail = false) {
        const time = this.formatTime(post.created_at);
        const content = this.escapeHtml(post.content);
        const maxLen = isDetail ? 10000 : 280;
        const displayContent = content.length > maxLen ? content.slice(0, maxLen) + '...' : content;
        const color = post.color || 'warm';
        const image = post.image ? `<div class="post-image"><img src="${this.escapeHtml(post.image)}" alt="图片" onclick="event.stopPropagation(); app.showImageModal('${this.escapeHtml(post.image)}')"></div>` : '';

        return `
            <article class="post-card" data-color="${color}" data-id="${post.id}" onclick="${isDetail ? '' : `app.showDetail(${post.id})`}">
                <div class="post-header">
                    <div class="post-author">
                        <div class="author-avatar">&#127807;</div>
                        <span class="author-name">${this.escapeHtml(post.nickname)}</span>
                    </div>
                    <span class="post-time">${time}</span>
                </div>
                <div class="post-content">${displayContent}</div>
                ${image}
                <div class="post-footer">
                    <button class="post-action" onclick="event.stopPropagation(); app.toggleLike(${post.id})">
                        <span class="icon">&#9825;</span>
                        <span>${post.likes || 0}</span>
                    </button>
                    <button class="post-action" onclick="event.stopPropagation(); app.showDetail(${post.id})">
                        <span class="icon">&#128172;</span>
                        <span>${post.comment_count || 0}</span>
                    </button>
                </div>
            </article>
        `;
    },

    setSort(sort) {
        this.state.sort = sort;
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.sort === sort);
        });
        this.loadPosts(true);
    },

    loadMore() {
        this.loadPosts();
    },

    // ===== 发布 =====
    setColor(color) {
        this.state.selectedColor = color;
        document.querySelectorAll('.color-dot').forEach(dot => {
            dot.classList.toggle('active', dot.dataset.color === color);
        });
    },

    // 图片选择
    handleImageSelect(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        // 检查文件大小
        if (file.size > 5 * 1024 * 1024) {
            this.showToast('图片大小不能超过 5MB');
            return;
        }
        
        // 检查文件类型
        if (!file.type.startsWith('image/')) {
            this.showToast('请选择图片文件');
            return;
        }
        
        this.state.selectedImage = file;
        
        // 显示预览
        const reader = new FileReader();
        reader.onload = (e) => {
            const preview = document.getElementById('image-preview');
            const previewImg = document.getElementById('preview-img');
            const placeholder = document.getElementById('upload-placeholder');
            
            previewImg.src = e.target.result;
            preview.classList.remove('hidden');
            placeholder.classList.add('hidden');
        };
        reader.readAsDataURL(file);
    },

    // 移除图片
    removeImage() {
        this.state.selectedImage = null;
        const preview = document.getElementById('image-preview');
        const placeholder = document.getElementById('upload-placeholder');
        const input = document.getElementById('image-input');
        
        preview.classList.add('hidden');
        placeholder.classList.remove('hidden');
        input.value = '';
    },

    // 上传图片
    async uploadImage() {
        if (!this.state.selectedImage) return null;
        
        this.state.imageUploading = true;
        const publishBtn = document.getElementById('publish-btn');
        if (publishBtn) {
            publishBtn.disabled = true;
            publishBtn.textContent = '上传图片中...';
        }
        
        try {
            const formData = new FormData();
            formData.append('file', this.state.selectedImage);
            
            const res = await fetch(`${API_BASE}/api/upload-image`, {
                method: 'POST',
                body: formData
            });
            
            const data = await res.json();
            
            if (!res.ok) {
                this.showToast(data.detail || '图片上传失败');
                return null;
            }
            
            return data.url;
        } catch (err) {
            console.error('图片上传失败:', err);
            this.showToast('图片上传失败');
            return null;
        } finally {
            this.state.imageUploading = false;
            if (publishBtn) {
                publishBtn.disabled = false;
                publishBtn.textContent = '发布';
            }
        }
    },

    async submitPost() {
        const contentEl = document.getElementById('publish-content');
        const content = contentEl.value.trim();
        if (!content && !this.state.selectedImage) {
            this.showToast('请写点什么或添加图片吧');
            return;
        }
        
        // 如果有图片，先上传
        let imageUrl = null;
        if (this.state.selectedImage) {
            imageUrl = await this.uploadImage();
            if (this.state.imageUploading) return;  // 如果上传失败或中，不继续
        }

        try {
            const res = await fetch(`${API_BASE}/api/posts`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    content,
                    nickname: this.state.nickname,
                    color: this.state.selectedColor,
                    image: imageUrl
                }),
            });

            const data = await res.json();
            if (!res.ok) {
                this.showToast(data.detail || '发布失败');
                return;
            }

            this.showToast('发布成功！');
            contentEl.value = '';
            const cc = document.getElementById('char-count');
            if (cc) cc.textContent = '0';
            this.state.nickname = genNickname();
            localStorage.setItem('treehole_nickname', this.state.nickname);
            
            // 清除图片
            this.removeImage();
            
            this.goHome();
            this.loadPosts(true);
        } catch (err) {
            console.error(err);
            this.showToast('网络错误');
        }
    },

    // ===== 详情 =====
    async loadPostDetail(postId) {
        const postEl = document.getElementById('detail-post');
        postEl.innerHTML = '<div class="skeleton skeleton-card"></div>';

        try {
            const res = await fetch(`${API_BASE}/api/posts/${postId}`);
            if (!res.ok) {
                this.showToast('帖子不存在');
                this.goHome();
                return;
            }
            const post = await res.json();
            postEl.innerHTML = this.createPostHTML(post, true);
            const cc = document.getElementById('comment-count');
            if (cc) cc.textContent = post.comment_count || 0;
            const comHint = document.getElementById('comment-nickname-hint');
            if (comHint) comHint.querySelector('b').textContent = this.state.nickname;
            this.renderComments(post.comments || []);
        } catch (err) {
            console.error(err);
            this.showToast('加载失败');
        }
    },

    renderComments(comments) {
        const listEl = document.getElementById('comments-list');
        if (!comments.length) {
            listEl.innerHTML = `
                <div class="empty-state">
                    <div class="icon">&#128172;</div>
                    <p>还没有评论，来留下你的温柔吧</p>
                </div>
            `;
            return;
        }
        listEl.innerHTML = comments.map(c => `
            <div class="comment-item">
                <div class="comment-header">
                    <span class="comment-author">${this.escapeHtml(c.nickname)}</span>
                    <span class="comment-time">${this.formatTime(c.created_at)}</span>
                </div>
                <div class="comment-body">${this.escapeHtml(c.content)}</div>
            </div>
        `).join('');
    },

    async submitComment() {
        const input = document.getElementById('comment-input');
        const content = input.value.trim();
        if (!content) {
            this.showToast('请输入评论内容');
            return;
        }
        const postId = this.state.currentPostId;
        if (!postId) return;

        try {
            const res = await fetch(`${API_BASE}/api/posts/${postId}/comments`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    content,
                    nickname: this.state.nickname,
                }),
            });

            const data = await res.json();
            if (!res.ok) {
                this.showToast(data.detail || '评论失败');
                return;
            }

            this.showToast('评论成功！');
            input.value = '';
            this.state.nickname = genNickname();
            localStorage.setItem('treehole_nickname', this.state.nickname);
            this.loadPostDetail(postId);
            this.loadPosts(true);
        } catch (err) {
            console.error(err);
            this.showToast('网络错误');
        }
    },

    // ===== 点赞 =====
    async toggleLike(postId) {
        try {
            const res = await fetch(`${API_BASE}/api/posts/${postId}/like`, { method: 'POST' });
            if (!res.ok) return;
            const data = await res.json();

            const post = this.state.posts.find(p => p.id === postId);
            if (post) {
                post.likes = data.likes;
            }
            this.renderPosts();

            if (this.state.currentPostId === postId) {
                const detailPost = document.querySelector('.detail-post .post-card');
                if (detailPost) {
                    const likeBtn = detailPost.querySelector('.post-action');
                    likeBtn.innerHTML = `<span class="icon">${data.liked ? '&#10084;' : '&#9825;'}</span><span>${data.likes}</span>`;
                    likeBtn.classList.toggle('liked', data.liked);
                }
            }
        } catch (err) {
            console.error(err);
        }
    },

    // ===== 认证相关 =====
    async checkAuth() {
        if (!this.state.token) {
            this.updateAuthUI();
            return;
        }
        
        try {
            const res = await fetch(`${API_BASE}/api/auth/me`, {
                headers: {
                    'Authorization': `Bearer ${this.state.token}`
                }
            });
            
            if (res.ok) {
                const user = await res.json();
                this.state.currentUser = user;
                this.updateAuthUI();
            } else {
                // Token无效，清除
                this.state.token = null;
                this.state.currentUser = null;
                localStorage.removeItem('treehole_token');
                this.updateAuthUI();
            }
        } catch (err) {
            console.error('认证检查失败:', err);
            this.updateAuthUI();
        }
    },

    updateAuthUI() {
        const navAuth = document.getElementById('nav-auth');
        const userMenu = document.getElementById('user-menu');
        const userName = document.getElementById('user-name');
        const bottomAuth = document.getElementById('bottom-auth');
        
        if (this.state.currentUser) {
            // 已登录
            if (navAuth) navAuth.classList.add('hidden');
            if (userMenu) userMenu.classList.remove('hidden');
            if (userName) userName.textContent = this.state.currentUser.username;
            if (bottomAuth) bottomAuth.querySelector('.icon').innerHTML = '&#128100;';
            if (bottomAuth) bottomAuth.querySelector('span:last-child').textContent = this.state.currentUser.username;
        } else {
            // 未登录
            if (navAuth) navAuth.classList.remove('hidden');
            if (userMenu) userMenu.classList.add('hidden');
            if (bottomAuth) bottomAuth.querySelector('.icon').innerHTML = '&#128100;';
            if (bottomAuth) bottomAuth.querySelector('span:last-child').textContent = '我的';
        }
    },

    toggleAuthModal() {
        if (this.state.currentUser) {
            // 已登录状态下点击"我的"，可以显示用户信息或不做操作
            return;
        }
        const modal = document.getElementById('auth-modal');
        if (modal) modal.classList.remove('hidden');
    },

    closeAuthModal(e) {
        if (e && e.target !== e.currentTarget) return;
        const modal = document.getElementById('auth-modal');
        if (modal) modal.classList.add('hidden');
    },

    switchAuthTab(tab) {
        document.querySelectorAll('.auth-tab').forEach(t => {
            t.classList.toggle('active', t.dataset.tab === tab);
        });
        document.getElementById('panel-login').classList.toggle('hidden', tab !== 'login');
        document.getElementById('panel-register').classList.toggle('hidden', tab !== 'register');
    },

    async login() {
        const username = document.getElementById('login-username').value.trim();
        const password = document.getElementById('login-password').value;
        const loginBtn = event.target;
        
        if (!username || !password) {
            this.showToast('请输入用户名和密码');
            return;
        }
        
        // 禁用按钮
        loginBtn.disabled = true;
        loginBtn.textContent = '登录中...';
        
        try {
            const formData = new URLSearchParams();
            formData.append('username', username);
            formData.append('password', password);
            
            const res = await fetch(`${API_BASE}/api/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded'
                },
                body: formData.toString()
            });
            
            const data = await res.json();
            
            if (!res.ok) {
                this.showToast(data.detail || '登录失败');
                return;
            }
            
            // 保存token
            this.state.token = data.access_token;
            localStorage.setItem('treehole_token', data.access_token);
            
            // 获取用户信息
            await this.checkAuth();
            
            this.showToast('登录成功！');
            this.closeAuthModal();
            
            // 清空表单
            document.getElementById('login-username').value = '';
            document.getElementById('login-password').value = '';
        } catch (err) {
            console.error('登录失败:', err);
            this.showToast('网络错误');
        } finally {
            // 恢复按钮
            loginBtn.disabled = false;
            loginBtn.textContent = '登录';
        }
    },

    async register() {
        const username = document.getElementById('reg-username').value.trim();
        const password = document.getElementById('reg-password').value;
        const regBtn = event.target;
        
        if (!username || !password) {
            this.showToast('请输入用户名和密码');
            return;
        }
        
        if (username.length < 3 || username.length > 20) {
            this.showToast('用户名长度应为3-20个字符');
            return;
        }
        
        if (password.length < 6) {
            this.showToast('密码长度至少6位');
            return;
        }
        
        // 禁用按钮
        regBtn.disabled = true;
        regBtn.textContent = '注册中...';
        
        try {
            const res = await fetch(`${API_BASE}/api/auth/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username,
                    password
                })
            });
            
            const data = await res.json();
            
            if (!res.ok) {
                this.showToast(data.detail || '注册失败');
                return;
            }
            
            this.showToast('注册成功！请登录');
            // 切换到登录tab
            this.switchAuthTab('login');
            
            // 清空表单
            document.getElementById('reg-username').value = '';
            document.getElementById('reg-password').value = '';
        } catch (err) {
            console.error('注册失败:', err);
            this.showToast('网络错误');
        } finally {
            // 恢复按钮
            regBtn.disabled = false;
            regBtn.textContent = '注册';
        }
    },

    logout() {
        this.state.token = null;
        this.state.currentUser = null;
        localStorage.removeItem('treehole_token');
        this.updateAuthUI();
        this.showToast('已退出登录');
    },

    // ===== 聊天机器人 =====
    toggleChat() {
        this.state.chatOpen = !this.state.chatOpen;
        const container = document.getElementById('chat-container');
        if (container) {
            container.classList.toggle('hidden', !this.state.chatOpen);
        }
        
        // 打开时聚焦输入框
        if (this.state.chatOpen) {
            setTimeout(() => {
                const input = document.getElementById('chat-input');
                if (input) input.focus();
            }, 100);
        }
    },

    async sendChat() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        
        if (!message) {
            return;
        }
        
        // 清空输入框
        input.value = '';
        input.style.height = 'auto';
        
        // 隐藏欢迎界面
        const welcome = document.querySelector('.chat-welcome');
        if (welcome) welcome.style.display = 'none';
        
        // 显示用户消息
        this.addChatMessage('user', message);
        
        // 添加到历史
        this.state.chatHistory.push({ role: 'user', content: message });
        
        // 显示加载状态
        const sendBtn = event.target.closest('button');
        if (sendBtn) sendBtn.disabled = true;
        
        // 显示打字指示器
        this.showTypingIndicator();
        
        try {
            const res = await fetch(`${API_BASE}/api/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    history: this.state.chatHistory
                })
            });
            
            const data = await res.json();
            
            if (!res.ok) {
                this.addChatMessage('bot', data.detail || '抱歉，我现在有点累，稍后再聊吧 😅');
                return;
            }
            
            // 显示机器人回复
            this.addChatMessage('bot', data.reply);
            
            // 添加到历史
            this.state.chatHistory.push({ role: 'assistant', content: data.reply });
            
        } catch (err) {
            console.error('聊天失败:', err);
            this.addChatMessage('bot', '网络好像有点问题，请稍后再试 🌐');
        } finally {
            if (sendBtn) sendBtn.disabled = false;
            this.hideTypingIndicator();
        }
    },

    addChatMessage(type, content) {
        const messagesContainer = document.getElementById('chat-messages');
        if (!messagesContainer) return;
        
        const time = this.formatTime(new Date().toISOString());
        const avatar = type === 'bot' ? '&#129302;' : '&#128100;';
        
        const messageHTML = `
            <div class="chat-message ${type}">
                <div class="message-avatar">${avatar}</div>
                <div>
                    <div class="message-content">${this.escapeHtml(content)}</div>
                    <div class="message-time">${time}</div>
                </div>
            </div>
        `;
        
        messagesContainer.insertAdjacentHTML('beforeend', messageHTML);
        this.scrollToBottom();
    },

    showTypingIndicator() {
        const messagesContainer = document.getElementById('chat-messages');
        if (!messagesContainer) return;
        
        const typingHTML = `
            <div class="chat-message bot" id="typing-indicator">
                <div class="message-avatar">&#129302;</div>
                <div class="message-content">
                    <div class="typing-indicator">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>
            </div>
        `;
        
        messagesContainer.insertAdjacentHTML('beforeend', typingHTML);
        this.scrollToBottom();
    },

    hideTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) indicator.remove();
    },

    scrollToBottom() {
        const messagesContainer = document.getElementById('chat-messages');
        if (messagesContainer) {
            setTimeout(() => {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }, 50);
        }
    },

    // 图片放大查看
    showImageModal(imageUrl) {
        // 创建模态框
        const modal = document.createElement('div');
        modal.className = 'image-modal';
        modal.onclick = () => modal.remove();
        
        modal.innerHTML = `
            <div class="image-modal-content" onclick="event.stopPropagation()">
                <img src="${imageUrl}" alt="大图">
                <button class="image-modal-close" onclick="this.closest('.image-modal').remove()">&times;</button>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // 按 ESC 关闭
        const escHandler = (e) => {
            if (e.key === 'Escape') {
                modal.remove();
                document.removeEventListener('keydown', escHandler);
            }
        };
        document.addEventListener('keydown', escHandler);
    },

    // ===== 新增：每日治愈语句 =====
    async showHealingQuote() {
        const modal = document.getElementById('healing-modal');
        if (modal) modal.classList.remove('hidden');
        await this.loadHealingQuote();
    },

    closeHealingModal(e) {
        if (e && e.target !== e.currentTarget) return;
        const modal = document.getElementById('healing-modal');
        if (modal) modal.classList.add('hidden');
    },

    async loadHealingQuote() {
        // 更新主页左上角的治愈语句
        const badgeText = document.getElementById('healing-badge-text');
        // 更新弹窗中的治愈语句
        const quoteEl = document.getElementById('healing-quote');
        
        const loadingText = '加载中...';
        if (badgeText) badgeText.textContent = loadingText;
        if (quoteEl) quoteEl.textContent = loadingText;
        
        try {
            const res = await fetch(`${API_BASE}/api/healing-quote`);
            const data = await res.json();
            
            if (res.ok) {
                if (badgeText) badgeText.textContent = data.quote;
                if (quoteEl) quoteEl.textContent = data.quote;
            } else {
                const fallback = '你今天已经很棒了，明天会更好 💛';
                if (badgeText) badgeText.textContent = fallback;
                if (quoteEl) quoteEl.textContent = fallback;
            }
        } catch (err) {
            console.error('加载治愈语句失败:', err);
            const fallback = '没关系，慢慢来，我陪你 🌟';
            if (badgeText) badgeText.textContent = fallback;
            if (quoteEl) quoteEl.textContent = fallback;
        }
    },

    // ===== 新增：表情轰炸特效 =====
    toggleEmojiBomb() {
        if (this.state.emojiBombActive) {
            this.stopEmojiBomb();
        } else {
            this.startEmojiBomb();
        }
    },

    startEmojiBomb() {
        this.state.emojiBombActive = true;
        const container = document.getElementById('emoji-container');
        if (!container) return;
        
        container.classList.remove('hidden');
        container.classList.add('active');
        
        // 黄色笑脸表情列表
        const yellowEmojis = [
            '😀', '😃', '😄', '😁', '😆', '😅', '😂', '🤣', '😊', '😇',
            '🙂', '🙃', '😉', '😌', '😍', '🥰', '😘', '😗', '😙', '😚',
            '😋', '😛', '😝', '😜', '🤪', '🤨', '🧐', '🤓', '😎', '🤩',
            '🥳', '😏', '😒', '😞', '😔', '😟', '😕', '🙁', '☹️', '😣',
            '😖', '😫', '😩', '🥺', '😢', '😭', '😤', '😠', '😡'
        ];
        
        // 立即创建一批表情
        for (let i = 0; i < 20; i++) {
            setTimeout(() => this.createEmoji(container, yellowEmojis), i * 100);
        }
        
        // 持续创建新表情
        this.state.emojiBombInterval = setInterval(() => {
            if (this.state.emojiBombActive) {
                this.createEmoji(container, yellowEmojis);
            }
        }, 200);
        
        // 显示关闭按钮
        this.showEmojiCloseBtn();
        
        this.showToast('表情轰炸已启动！🎉');
    },

    createEmoji(container, emojis) {
        const emoji = document.createElement('div');
        emoji.className = 'emoji-bomb';
        emoji.textContent = emojis[Math.floor(Math.random() * emojis.length)];
        
        // 随机位置
        const left = Math.random() * 100;
        emoji.style.left = `${left}%`;
        
        // 随机大小
        const size = 2 + Math.random() * 4; // 2rem - 6rem
        emoji.style.fontSize = `${size}rem`;
        
        // 随机动画持续时间
        const duration = 3 + Math.random() * 4; // 3-7秒
        emoji.style.animationDuration = `${duration}s`;
        
        // 随机延迟
        const delay = Math.random() * 2;
        emoji.style.animationDelay = `${delay}s`;
        
        // 点击表情时放大
        emoji.onclick = () => {
            emoji.style.transform = 'scale(2)';
            setTimeout(() => emoji.remove(), 300);
        };
        
        container.appendChild(emoji);
        
        // 动画结束后移除
        setTimeout(() => {
            if (emoji.parentNode) {
                emoji.remove();
            }
        }, (duration + delay) * 1000);
    },

    showEmojiCloseBtn() {
        // 移除已存在的关闭按钮
        const existingBtn = document.querySelector('.emoji-close-btn');
        if (existingBtn) existingBtn.remove();
        
        const closeBtn = document.createElement('button');
        closeBtn.className = 'emoji-close-btn';
        closeBtn.textContent = '停止表情轰炸 ✋';
        closeBtn.onclick = () => this.stopEmojiBomb();
        
        document.body.appendChild(closeBtn);
    },

    stopEmojiBomb() {
        this.state.emojiBombActive = false;
        
        // 清除定时器
        if (this.state.emojiBombInterval) {
            clearInterval(this.state.emojiBombInterval);
            this.state.emojiBombInterval = null;
        }
        
        // 隐藏容器
        const container = document.getElementById('emoji-container');
        if (container) {
            container.classList.add('hidden');
            container.classList.remove('active');
            container.innerHTML = '';  // 清空所有表情
        }
        
        // 移除关闭按钮
        const closeBtn = document.querySelector('.emoji-close-btn');
        if (closeBtn) closeBtn.remove();
        
        this.showToast('表情轰炸已停止');
    },

    // ===== 工具 =====
    showToast(msg) {
        const toast = document.getElementById('toast');
        toast.textContent = msg;
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 2500);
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

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },
};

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

// ===== 新增：时光胶囊功能 =====
app.toggleCapsuleOptions = function() {
    const checkbox = document.getElementById('capsule-checkbox');
    const options = document.getElementById('capsule-options');
    
    checkbox.checked = !checkbox.checked;
    this.state.capsuleMode = checkbox.checked;
    
    if (this.state.capsuleMode) {
        options.classList.remove('hidden');
    } else {
        options.classList.add('hidden');
    }
};

app.submitPost = async function() {
    const content = document.getElementById('publish-content').value.trim();
    if (!content) {
        this.showToast('写点什么吧');
        return;
    }

    const btn = document.getElementById('publish-btn');
    btn.disabled = true;
    btn.textContent = '发布中...';

    try {
        // 如果有图片，先上传
        let imageUrl = null;
        if (this.state.selectedImage) {
            imageUrl = await this.uploadImage(this.state.selectedImage);
            if (!imageUrl) {
                throw new Error('图片上传失败');
            }
        }

        // 检查是否为时光胶囊模式
        if (this.state.capsuleMode) {
            const capsuleTime = document.getElementById('capsule-time').value;
            if (!capsuleTime) {
                this.showToast('请选择发布时间');
                btn.disabled = false;
                btn.textContent = '发布';
                return;
            }

            const publishAt = new Date(capsuleTime).toISOString();
            if (new Date(publishAt) <= new Date()) {
                this.showToast('请选择未来的时间');
                btn.disabled = false;
                btn.textContent = '发布';
                return;
            }

            // 提交时光胶囊
            const res = await fetch(`${API_BASE}/api/time-capsule`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    content,
                    nickname: this.state.nickname,
                    color: this.state.selectedColor,
                    image: imageUrl,
                    publish_at: publishAt
                })
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || '发布失败');

            this.showToast('时光胶囊已保存！到时间会自动发布');
        } else {
            // 普通发布
            const postData = {
                content,
                nickname: this.state.nickname,
                color: this.state.selectedColor
            };
            if (imageUrl) postData.image = imageUrl;

            const res = await fetch(`${API_BASE}/api/posts`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(postData)
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || '发布失败');

            this.showToast('发布成功');
        }

        // 重置表单
        document.getElementById('publish-content').value = '';
        document.getElementById('char-count').textContent = '0';
        this.removeImage();
        
        // 重置时光胶囊
        this.state.capsuleMode = false;
        const checkbox = document.getElementById('capsule-checkbox');
        if (checkbox) checkbox.checked = false;
        const options = document.getElementById('capsule-options');
        if (options) options.classList.add('hidden');

        this.goHome();
        this.loadPosts(true);

    } catch (error) {
        console.error('发布失败:', error);
        this.showToast(error.message || '发布失败');
    } finally {
        btn.disabled = false;
        btn.textContent = '发布';
    }
};

// 启动
document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
