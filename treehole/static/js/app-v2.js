/**
 * 心语树洞 V2 - 三栏式布局前端逻辑（BUG修复+全套动效版）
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
        chatAnimating: false,
        isTalking: false,
        currentUtterance: null,
        lipInterval: null,
        currentAudio: null,
        audioLipInterval: null,
        preloadedImages: {},
        preloadedAudios: [],
        lipSyncActive: false,
        currentBlobUrl: null,
    },

    // 角色图片配置
    characterImages: {
        idle: '/images/character-idle.png',
        talking: '/images/character-talking.png',
        happy: '/images/character-happy.png',
    },

    // 预录音频配置
    greetingAudios: [
        '/audio/greeting-1.wav',
        '/audio/greeting-2.wav',
    ],

    init() {
        localStorage.setItem('treehole_nickname', this.state.nickname);
        this.bindEvents();
        this.loadPosts(true);
        this.loadStats();
        this.loadRecentComments();
        this.loadHealingQuote();
        this.setupScrollReveal();
        this.setupParallax();
        this.checkAuth();
        this.updateUserProfileDisplay();
        this.initCharacter();
        
        // 更新昵称显示
        const nicknameDisplay = document.getElementById('nickname-display');
        if (nicknameDisplay) {
            nicknameDisplay.textContent = this.state.nickname;
        }

        // 页面载入动画
        document.body.classList.add('page-transition');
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
        const registerPassword = document.getElementById('register-password');
        if (registerPassword) {
            registerPassword.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.register();
            });
        }
    },

    // ===== 滚动渐入动画 (scroll reveal) =====
    setupScrollReveal() {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry, index) => {
                if (entry.isIntersecting) {
                    setTimeout(() => {
                        entry.target.classList.add('visible');
                    }, index * 60); // stagger错落载入
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

        // 帖子卡片滚动渐现
        setTimeout(() => {
            document.querySelectorAll('.post-card').forEach(card => {
                card.classList.add('scroll-reveal-init');
                observer.observe(card);
            });
        }, 800);

        // 右侧widget滚动渐现
        document.querySelectorAll('.widget').forEach((widget, i) => {
            widget.style.setProperty('--stagger-delay', `${i * 0.1}s`);
            observer.observe(widget);
        });

        // 区块标题滚动入视口
        document.querySelectorAll('.sidebar-header, .site-stats h4, .widget h3').forEach(el => {
            el.classList.add('title-reveal-init');
            observer.observe(el);
        });

        // hero banner
        const hero = document.querySelector('.hero-banner');
        if (hero) observer.observe(hero);

        this._scrollObserver = observer;
    },

    // ===== 视差滚动 (parallax) =====
    setupParallax() {
        // 创建视差背景层
        const bg1 = document.createElement('div');
        bg1.className = 'parallax-bg parallax-layer-1';
        bg1.innerHTML = '<div class="parallax-shape shape-circle" style="top:10%;left:5%"></div><div class="parallax-shape shape-circle" style="top:60%;left:85%"></div><div class="parallax-shape shape-dot" style="top:30%;left:70%"></div><div class="parallax-shape shape-dot" style="top:80%;left:15%"></div>';
        
        const bg2 = document.createElement('div');
        bg2.className = 'parallax-bg parallax-layer-2';
        bg2.innerHTML = '<div class="parallax-shape shape-ring" style="top:20%;left:90%"></div><div class="parallax-shape shape-ring" style="top:70%;left:10%"></div>';
        
        document.body.prepend(bg2);
        document.body.prepend(bg1);

        let ticking = false;
        window.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(() => {
                    const scrollY = window.scrollY;
                    const l1 = document.querySelector('.parallax-layer-1');
                    const l2 = document.querySelector('.parallax-layer-2');
                    if (l1) l1.style.transform = `translateY(${scrollY * 0.08}px)`;
                    if (l2) l2.style.transform = `translateY(${scrollY * 0.15}px)`;
                    ticking = false;
                });
                ticking = true;
            }
        }, { passive: true });
    },

    // ===== 导航和页面切换 =====
    goHome() {
        this.state.currentCategory = '全部';
        this.state.searchKeyword = '';
        
        // 重置搜索框
        const searchInput = document.getElementById('search-input');
        if (searchInput) searchInput.value = '';
        
        // 重置分类标签 (smooth transition)
        document.querySelectorAll('.tab').forEach(tab => {
            tab.classList.toggle('active', tab.dataset.category === '全部');
        });
        
        this.loadPosts(true);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    showPublish() {
        const modal = document.getElementById('publish-modal');
        modal.classList.remove('hidden');
        // spring弹性出场动画
        const card = modal.querySelector('.publish-modal-enterprise');
        if (card) {
            card.style.animation = 'none';
            void card.offsetWidth;
            card.style.animation = 'modalSpringIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        }
        
        // 初始化昵称输入框
        const nicknameInput = document.getElementById('nickname-input');
        if (nicknameInput && !nicknameInput.value) {
            nicknameInput.value = this.state.nickname || '星星泡饭';
        }
    },

    closePublishModal(event) {
        if (event && event.target !== event.currentTarget) return;
        const modal = document.getElementById('publish-modal');
        const card = modal.querySelector('.publish-modal-enterprise');
        if (card) {
            card.style.animation = 'modalSpringOut 0.3s cubic-bezier(0.4, 0, 0.2, 1) forwards';
            setTimeout(() => {
                modal.classList.add('hidden');
                card.style.animation = '';
            }, 300);
        } else {
            modal.classList.add('hidden');
        }
    },

    showDetail(postId) {
        this.state.currentPostId = postId;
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
            
            if (this.state.currentCategory && this.state.currentCategory !== '全部') {
                url += `&category=${encodeURIComponent(this.state.currentCategory)}`;
            }
            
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

            // 重新观察新渲染的帖子卡片 (scroll reveal)
            if (this._scrollObserver) {
                setTimeout(() => {
                    document.querySelectorAll('.post-card:not(.visible)').forEach((card, i) => {
                        card.classList.add('scroll-reveal-init');
                        card.style.setProperty('--stagger-delay', `${i * 0.05}s`);
                        this._scrollObserver.observe(card);
                    });
                }, 50);
            }
            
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
        
        container.innerHTML = this.state.posts.map((post, index) => `
            <div class="post-card" style="--stagger-delay: ${index * 0.05}s" onclick="app.showDetail(${post.id})">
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

    // ===== 分类筛选 (smooth transition) =====
    filterByCategory(category) {
        this.state.currentCategory = category;
        
        // 平滑切换分类标签 - 先移除所有active再添加
        document.querySelectorAll('.tab').forEach(tab => {
            if (tab.dataset.category === category) {
                tab.classList.add('active');
            } else {
                tab.classList.remove('active');
            }
        });
        
        this.loadPosts(true);
    },

    // ===== 搜索功能 =====
    searchPosts() {
        const input = document.getElementById('search-input');
        this.state.searchKeyword = input.value.trim();
        this.loadPosts(true);
    },

    // ===== 点赞 (spring animation) =====
    async likePost(postId) {
        try {
            const res = await fetch(`${API_BASE}/api/posts/${postId}/like`, {
                method: 'POST',
            });
            const data = await res.json();
            
            if (res.ok) {
                const post = this.state.posts.find(p => p.id === postId);
                if (post) {
                    post.likes = data.likes;
                    this.renderPosts();
                }
                // 弹性回弹反馈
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
        
        // 单选绑定 + hover反馈微交互
        document.querySelectorAll('.category-tag').forEach(btn => {
            if (btn.dataset.category === category) {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
    },

    setColor(color) {
        this.state.selectedColor = color;
        
        // 颜色选择器点击赋值 + spring回弹
        document.querySelectorAll('.color-circle').forEach(dot => {
            if (dot.dataset.color === color) {
                dot.classList.add('active');
            } else {
                dot.classList.remove('active');
            }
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
        const fileInput = document.getElementById('image-input');
        if (fileInput) fileInput.value = '';
        const placeholder = document.getElementById('upload-placeholder');
        const preview = document.getElementById('image-preview');
        if (placeholder) placeholder.classList.remove('hidden');
        if (preview) preview.classList.add('hidden');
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
            this.shakeElement(document.getElementById('publish-btn'));
            return;
        }
        
        if (content.length < 5) {
            this.showToast('内容太短了，再写几句吧');
            this.shakeElement(document.getElementById('publish-btn'));
            return;
        }

        const btn = document.getElementById('publish-btn');
        const btnNormal = btn.querySelector('.btn-text-normal');
        const btnLoading = btn.querySelector('.btn-loading');
        
        // 显示加载状态（保留DOM结构）
        btn.disabled = true;
        if (btnNormal) btnNormal.classList.add('hidden');
        if (btnLoading) btnLoading.classList.remove('hidden');

        try {
            let imageUrl = null;
            if (this.state.selectedImage) {
                imageUrl = await this.uploadImage(this.state.selectedImage);
                if (!imageUrl) {
                    throw new Error('图片上传失败');
                }
            }

            const nickname = document.getElementById('nickname-input').value.trim() || this.state.nickname || '流浪的猫';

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

            // 提交成功上弹动画
            btn.classList.add('success');
            this.showToast('心事已发送，愿它能被温柔接住 💚');
            
            // 重置表单
            document.getElementById('publish-content').value = '';
            const charCount = document.getElementById('char-count');
            if (charCount) charCount.textContent = '0';
            this.removeImage();
            
            setTimeout(() => {
                this.closePublishModal();
                btn.classList.remove('success');
            }, 500);
            
            // 刷新列表
            this.loadPosts(true);
            
            // 更新发帖数
            this.state.postCount++;

        } catch (error) {
            console.error('发布失败:', error);
            this.showToast(error.message || '发送失败，请稍后重试');
            // 提交失败抖动动画
            btn.classList.add('error');
            setTimeout(() => btn.classList.remove('error'), 500);
            this.shakeElement(btn);
        } finally {
            // 恢复按钮状态（保留DOM结构）
            this.resetPublishButton();
        }
    },

    resetPublishButton() {
        const btn = document.getElementById('publish-btn');
        if (!btn) return;
        const btnNormal = btn.querySelector('.btn-text-normal');
        const btnLoading = btn.querySelector('.btn-loading');
        btn.disabled = false;
        if (btnNormal) btnNormal.classList.remove('hidden');
        if (btnLoading) btnLoading.classList.add('hidden');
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

    // ===== AI聊天 (spring弹性动画+smooth平滑过渡) =====
    toggleChat() {
        if (this.state.chatAnimating) return;
        this.state.chatAnimating = true;

        this.state.chatOpen = !this.state.chatOpen;
        const chatContainer = document.getElementById('chat-container');
        const chatFab = document.getElementById('chat-fab');
        
        if (this.state.chatOpen) {
            // 打开：先显示，再spring弹性入场
            chatContainer.classList.remove('hidden');
            chatContainer.style.animation = 'chatSpringIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) forwards';
            if (chatFab) {
                chatFab.style.transition = 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)';
                chatFab.style.transform = 'scale(0)';
                chatFab.style.opacity = '0';
                setTimeout(() => { chatFab.style.display = 'none'; }, 300);
            }
        } else {
            // 关闭：先smooth退出，再隐藏
            chatContainer.style.animation = 'chatSpringOut 0.3s cubic-bezier(0.4, 0, 0.2, 1) forwards';
            setTimeout(() => {
                chatContainer.classList.add('hidden');
                chatContainer.style.animation = '';
            }, 300);
            if (chatFab) {
                chatFab.style.display = 'flex';
                setTimeout(() => {
                    chatFab.style.transform = 'scale(1)';
                    chatFab.style.opacity = '1';
                }, 50);
            }
        }

        setTimeout(() => { this.state.chatAnimating = false; }, 500);
    },

    closeChat() {
        if (this.state.chatOpen) {
            this.stopSpeaking();
            this.toggleChat();
        }
    },

    async sendChatMessage() {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();
        if (!message) return;
        
        input.value = '';
        this.stopSpeaking();
        this.appendChatMessage('user', message);
        this.setCharacterState('listening');
        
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
                // 数字人开始说话 + TTS配音
                this.setCharacterState('talking');
                this.speakText(data.reply);
            } else {
                this.appendChatMessage('bot', '抱歉，我暂时无法回复，请稍后再试 💛');
                this.setCharacterState('idle');
            }
        } catch (error) {
            console.error('聊天失败:', error);
            this.appendChatMessage('bot', '网络连接失败，请稍后重试 💛');
            this.setCharacterState('idle');
        }
    },

    appendChatMessage(type, content) {
        const container = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        const contentClass = type === 'bot' ? 'message-content bot-reply-content' : 'message-content';
        messageDiv.innerHTML = `<div class="${contentClass}">${this.escapeHtml(content)}</div>`;
        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    },

    // ===== TTS语音合成（后端edge-tts） + 口型联动 =====
    async speakText(text) {
        this.stopAllAudio();

        try {
            const resp = await fetch('/api/tts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text }),
            });

            if (!resp.ok) throw new Error('TTS请求失败: ' + resp.status);

            const blob = await resp.blob();
            const url = URL.createObjectURL(blob);
            const audio = new Audio(url);
            this.state.currentAudio = audio;
            this.state.currentBlobUrl = url;

            audio.onplay = () => {
                this.setCharacterState('talking');
                this.updateVoiceIndicator(true);
                this._startLipSync();
            };

            audio.onended = () => {
                this._stopLipSync();
                this.setCharacterState('idle');
                this.updateVoiceIndicator(false);
                this._cleanupBlobUrl();
            };

            audio.onerror = () => {
                this._stopLipSync();
                this.setCharacterState('idle');
                this.updateVoiceIndicator(false);
                this._cleanupBlobUrl();
                this._fallbackTTS(text);
            };

            await audio.play();
        } catch (e) {
            console.warn('后端TTS失败，降级到浏览器TTS:', e);
            this._fallbackTTS(text);
        }
    },

    // 浏览器TTS降级方案
    _fallbackTTS(text) {
        if (!('speechSynthesis' in window)) {
            this.setCharacterState('talking');
            const duration = Math.max(text.length * 0.15, 2);
            setTimeout(() => this.setCharacterState('idle'), duration * 1000);
            return;
        }

        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'zh-CN';
        utterance.rate = 0.88;
        utterance.pitch = 1.6;
        utterance.volume = 1.0;

        utterance.onstart = () => {
            this.setCharacterState('talking');
            this.updateVoiceIndicator(true);
            this._startLipSync();
        };
        utterance.onend = () => {
            this._stopLipSync();
            this.setCharacterState('idle');
            this.updateVoiceIndicator(false);
        };
        utterance.onerror = () => {
            this._stopLipSync();
            this.setCharacterState('idle');
            this.updateVoiceIndicator(false);
        };

        this.state.currentUtterance = utterance;
        window.speechSynthesis.speak(utterance);
    },

    // 清理blob URL释放内存
    _cleanupBlobUrl() {
        if (this.state.currentBlobUrl) {
            URL.revokeObjectURL(this.state.currentBlobUrl);
            this.state.currentBlobUrl = null;
        }
    },

    // ===== 停止所有音频（TTS + 预录音频） =====
    stopAllAudio() {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
        if (this.state.currentAudio) {
            this.state.currentAudio.pause();
            this.state.currentAudio.currentTime = 0;
            this.state.currentAudio = null;
        }
        this._cleanupBlobUrl();
        this._stopLipSync();
        this.state.isTalking = false;
    },

    stopSpeaking() {
        this.stopAllAudio();
        this.setCharacterState('idle');
        this.updateVoiceIndicator(false);
    },

    // ===== 统一口型同步系统 =====
    _startLipSync() {
        this._stopLipSync();
        this.state.lipSyncActive = true;
        const img = document.getElementById('character-img');
        if (!img) return;

        const talkingSrc = this.state.preloadedImages['talking'];
        const idleSrc = this.state.preloadedImages['idle'];
        if (!talkingSrc || !idleSrc) return;

        let isTalkingFrame = false;
        this.state.lipInterval = setInterval(() => {
            isTalkingFrame = !isTalkingFrame;
            img.src = isTalkingFrame ? talkingSrc : idleSrc;
        }, 180);
    },

    _stopLipSync() {
        if (this.state.lipInterval) {
            clearInterval(this.state.lipInterval);
            this.state.lipInterval = null;
        }
        if (this.state.audioLipInterval) {
            clearInterval(this.state.audioLipInterval);
            this.state.audioLipInterval = null;
        }
        this.state.lipSyncActive = false;
    },

    // ===== 数字人状态管理 =====
    setCharacterState(state) {
        const img = document.getElementById('character-img');
        const statusEl = document.getElementById('character-status');

        if (img) {
            img.classList.remove('idle', 'talking', 'happy', 'listening');
            img.classList.add(state);

            // 切换图片（从预加载缓存）
            const src = this.state.preloadedImages[state] || this.state.preloadedImages['idle'];
            if (src && !this.state.lipSyncActive) {
                img.src = src;
            }
        }

        // 更新状态文字
        if (statusEl) {
            const statusMap = {
                'idle': '小新在线',
                'talking': '小新说话中...',
                'happy': '小新很开心',
                'listening': '小新在听...'
            };
            statusEl.textContent = statusMap[state] || '小新在线';
        }

        // 用户发消息时角色轻微反应
        if (state === 'listening' && img) {
            img.classList.add('bounce');
            setTimeout(() => img.classList.remove('bounce'), 600);
        }
    },

    updateVoiceIndicator(active) {
        const area = document.getElementById('chat-character-area');
        if (!area) return;

        let indicator = area.querySelector('.voice-indicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'voice-indicator';
            indicator.innerHTML = '<div class="voice-dot"></div><div class="voice-dot"></div><div class="voice-dot"></div><div class="voice-dot"></div><div class="voice-dot"></div>';
            area.appendChild(indicator);
        }

        indicator.classList.toggle('active', active);
    },

    // 点击数字人：播放预录音频 + 弹跳 + 口型同步
    characterClick() {
        this.stopAllAudio();

        const img = document.getElementById('character-img');
        if (!img) return;

        img.classList.add('bounce');
        setTimeout(() => img.classList.remove('bounce'), 600);

        // 尝试播放预录音频
        if (this.state.preloadedAudios.length > 0) {
            const audio = this.state.preloadedAudios[
                Math.floor(Math.random() * this.state.preloadedAudios.length)
            ];
            const audioClone = audio.cloneNode(); // clone以避免并发播放冲突
            this.state.currentAudio = audioClone;

            this.setCharacterState('happy');

            audioClone.onplay = () => {
                this.setCharacterState('talking');
                this.updateVoiceIndicator(true);
                this._startLipSync();
            };

            audioClone.onended = () => {
                this._stopLipSync();
                this.setCharacterState('idle');
                this.updateVoiceIndicator(false);
                this.state.currentAudio = null;
            };

            audioClone.onerror = () => {
                // 音频失败降级到TTS
                this._stopLipSync();
                this.setCharacterState('idle');
                this.updateVoiceIndicator(false);
                const greetings = [
                    '嘿嘿~', '动感光波~哔哔哔！', '你好呀~',
                    '今天心情怎么样呀？', '我是野原新之助~今年5岁~',
                    '漂亮的大姐姐~', '我要吃小熊饼干~'
                ];
                this.speakText(greetings[Math.floor(Math.random() * greetings.length)]);
            };

            audioClone.play().catch(() => {
                // autoplay blocked, fallback to TTS
                this._stopLipSync();
                this.setCharacterState('happy');
                this.speakText('嘿嘿~');
            });
        } else {
            // 没有预录音频，使用TTS
            const greetings = [
                '嘿嘿~', '动感光波~哔哔哔！', '你好呀~',
                '今天心情怎么样呀？', '我是野原新之助~今年5岁~',
                '漂亮的大姐姐~', '我要吃小熊饼干~'
            ];
            this.setCharacterState('happy');
            this.speakText(greetings[Math.floor(Math.random() * greetings.length)]);
            setTimeout(() => {
                if (!this.state.isTalking) {
                    this.setCharacterState('idle');
                }
            }, 3000);
        }
    },

    // 初始化数字人
    initCharacter() {
        const img = document.getElementById('character-img');
        if (img) {
            img.classList.add('idle');
        }

        // 预加载角色图片
        Object.entries(this.characterImages).forEach(([state, src]) => {
            const preloadImg = new Image();
            preloadImg.src = src;
            preloadImg.onerror = () => {
                console.warn(`角色图片加载失败: ${src}`);
            };
            this.state.preloadedImages[state] = src;
        });

        // 预加载音频
        this.greetingAudios.forEach(src => {
            const audio = new Audio();
            audio.src = src;
            audio.preload = 'auto';
            audio.onerror = () => {
                console.warn(`音频加载失败: ${src}`);
            };
            this.state.preloadedAudios.push(audio);
        });

        // 预加载语音引擎
        if ('speechSynthesis' in window) {
            window.speechSynthesis.getVoices();
            window.speechSynthesis.onvoiceschanged = () => {
                window.speechSynthesis.getVoices();
            };
        }
    },

    // ===== 用户认证 =====
    checkAuth() {
        if (this.state.token) {
            console.log('已登录');
        }
    },

    toggleAuthModal(tab = 'login') {
        const modal = document.getElementById('auth-modal');
        modal.classList.remove('hidden');
        this.switchAuthTab(tab);
        // spring动画
        const card = modal.querySelector('.modal-card');
        if (card) {
            card.style.animation = 'none';
            void card.offsetWidth;
            card.style.animation = 'modalSpringIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        }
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
            this.showToast('请填写完整信息');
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
                
                setTimeout(() => {
                    this.closeAuthModal();
                    this.updateUserProfileDisplay();
                }, 300);
            } else {
                this.showToast(data.detail || '登录失败，请检查用户名和密码');
                this.shakeElement(btn);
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
        
        if (!username || username.length < 3) {
            this.showToast('用户名至少3位');
            return;
        }
        
        if (!password || password.length < 6) {
            this.showToast('密码至少6位');
            return;
        }
        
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
                document.getElementById('register-username').value = '';
                document.getElementById('register-password').value = '';
                document.getElementById('register-confirm-password').value = '';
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
        if (!confirm('确定要退出登录吗？')) return;
        
        this.state.token = null;
        this.state.currentUser = null;
        localStorage.removeItem('treehole_token');
        
        this.updateUserProfileDisplay();
        this.showToast('已退出登录');
    },

    // ===== 工具函数 =====
    showToast(message, duration = 2000) {
        const toast = document.createElement('div');
        toast.className = 'toast-notification';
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
            animation: toastIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        `;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.style.animation = 'toastOut 0.3s cubic-bezier(0.4, 0, 0.2, 1) forwards';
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
            this.state.nickname = newNickname;
            // spring弹性动画
            this.bounceElement(input);
        }
    },
    
    updateUserProfileDisplay() {
        const avatarDisplay = document.getElementById('user-avatar-display');
        const nameDisplay = document.getElementById('user-name-display');
        const bioDisplay = document.getElementById('user-bio-display');
        const authWidget = document.getElementById('sidebar-auth');
        const profileWidget = document.getElementById('user-profile-widget');
        
        if (avatarDisplay) avatarDisplay.textContent = this.state.avatar;
        if (nameDisplay) nameDisplay.textContent = this.state.nickname;
        if (bioDisplay) bioDisplay.textContent = this.state.bio || '点击修改资料';
        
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
        
        document.querySelectorAll('.avatar-option').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.avatar === avatar);
        });
    },

    showProfile() {
        document.getElementById('profile-nickname').value = this.state.nickname;
        document.getElementById('profile-bio').value = this.state.bio;
        
        document.querySelectorAll('.avatar-option').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.avatar === this.state.avatar);
        });
        
        const joinDate = new Date(this.state.joinDate);
        document.getElementById('profile-join-date').textContent = 
            `${joinDate.getFullYear()}-${String(joinDate.getMonth() + 1).padStart(2, '0')}-${String(joinDate.getDate()).padStart(2, '0')}`;
        
        document.getElementById('profile-post-count').textContent = this.state.postCount;
        
        const modal = document.getElementById('profile-modal');
        modal.classList.remove('hidden');
        // spring弹性动画
        const card = modal.querySelector('.modal-card');
        if (card) {
            card.style.animation = 'none';
            void card.offsetWidth;
            card.style.animation = 'modalSpringIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
        }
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
            this.state.nickname = newNickname;
            this.state.bio = newBio;
            
            localStorage.setItem('treehole_nickname', newNickname);
            localStorage.setItem('treehole_avatar', this.state.avatar);
            localStorage.setItem('treehole_bio', newBio);
            localStorage.setItem('treehole_join_date', this.state.joinDate);
            
            this.updateUserProfileDisplay();
            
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

    // ===== 动画辅助函数 =====
    shakeElement(el) {
        if (!el) return;
        el.classList.add('shake-animation');
        setTimeout(() => el.classList.remove('shake-animation'), 500);
    },

    bounceElement(el) {
        if (!el) return;
        el.classList.add('bounce-animation');
        setTimeout(() => el.classList.remove('bounce-animation'), 600);
    }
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

// 添加CSS动画（增强版）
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
            transform: translateX(-50%) translateY(20px) scale(0.9);
        }
        to {
            opacity: 1;
            transform: translateX(-50%) translateY(0) scale(1);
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
