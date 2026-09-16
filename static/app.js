document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const urlForm = document.getElementById('urlForm');
    const ytUrlInput = document.getElementById('ytUrlInput');
    const languageSelect = document.getElementById('languageSelect');
    const pasteBtn = document.getElementById('pasteBtn');

    const processingCard = document.getElementById('processingCard');
    const progressBarFill = document.getElementById('progressBarFill');
    const processingStepTitle = document.getElementById('processingStepTitle');
    const workspaceSection = document.getElementById('workspaceSection');

    const ytEmbedPlayer = document.getElementById('ytEmbedPlayer');
    const metaTitle = document.getElementById('metaTitle');
    const metaChannel = document.getElementById('metaChannel');
    const metaDuration = document.getElementById('metaDuration');
    const metaViews = document.getElementById('metaViews');
    const metaDescription = document.getElementById('metaDescription');

    const summaryContent = document.getElementById('summaryContent');
    const talksContent = document.getElementById('talksContent');
    const actionItemsContent = document.getElementById('actionItemsContent');
    const keyDecisionsContent = document.getElementById('keyDecisionsContent');
    const openQuestionsContent = document.getElementById('openQuestionsContent');
    const transcriptContent = document.getElementById('transcriptContent');
    const transcriptSearchInput = document.getElementById('transcriptSearchInput');

    const chatToggleBtn = document.getElementById('chatToggleBtn');
    const chatModal = document.getElementById('chatModal');
    const chatCloseBtn = document.getElementById('chatCloseBtn');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatBody = document.getElementById('chatBody');
    const chatSubtitle = document.getElementById('chatSubtitle');

    let fullTranscriptText = "";

    // 1. Theme Management (Dark / Light)
    const themeBtnText = document.getElementById('themeBtnText');
    const savedTheme = localStorage.getItem('lumora_theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    if (themeBtnText) {
        themeBtnText.textContent = savedTheme === 'dark' ? 'Whitish Glass' : 'Dark Space';
    }

    themeToggleBtn.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('lumora_theme', newTheme);
        if (themeBtnText) {
            themeBtnText.textContent = newTheme === 'dark' ? 'Whitish Glass' : 'Dark Space';
        }
    });

    // 2. Clipboard Paste Helper
    pasteBtn.addEventListener('click', async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text) {
                ytUrlInput.value = text.trim();
                triggerMetadataFetch(ytUrlInput.value);
            }
        } catch (err) {
            console.log('Clipboard read failed:', err);
        }
    });

    ytUrlInput.addEventListener('input', () => {
        const url = ytUrlInput.value.trim();
        const videoId = extractYouTubeId(url);
        if (videoId) {
            ytEmbedPlayer.src = `https://www.youtube-nocookie.com/embed/${videoId}?rel=0`;
            triggerMetadataFetch(url);
        }
    });

    function extractYouTubeId(url) {
        if (!url) return null;
        const regExp = /(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?|shorts|live)\/|.*[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})/;
        const match = url.match(regExp);
        return match ? match[1] : null;
    }

    async function triggerMetadataFetch(url) {
        try {
            const res = await fetch('/api/metadata', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });
            const data = await res.json();
            if (data.success && data.metadata) {
                renderMetadata(data.metadata);
            }
        } catch (e) {
            console.log('Metadata fetch error:', e);
        }
    }

    function renderMetadata(meta) {
        if (meta.title) metaTitle.textContent = meta.title;
        if (meta.channel) metaChannel.textContent = meta.channel;
        if (meta.duration) metaDuration.textContent = meta.duration;
        if (meta.view_count) metaViews.textContent = Number(meta.view_count).toLocaleString();
        if (meta.description) metaDescription.textContent = meta.description;
        chatSubtitle.textContent = `Context: ${meta.title || 'YouTube Video'}`;
    }

    function resetChatState() {
        chatBody.innerHTML = `
            <div class="message ai-message">
                <div class="msg-bubble">
                    Hi! Ask any question about this video in English, Hindi, or Hinglish.
                </div>
            </div>
        `;
        chatInput.value = '';
        const title = metaTitle ? metaTitle.textContent : 'YouTube Video';
        chatSubtitle.textContent = title && title !== 'Video Metadata' ? `Context: ${title}` : 'RAG Chat Context Active';
    }

    // 3. Form Submit & Video Pipeline Execution
    urlForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const url = ytUrlInput.value.trim();
        const language = languageSelect.value;
        if (!url) return;

        // Reset chat UI whenever a new video is submitted for analysis
        resetChatState();

        const videoId = extractYouTubeId(url);
        if (videoId) {
            ytEmbedPlayer.src = `https://www.youtube-nocookie.com/embed/${videoId}?rel=0`;
        }

        // Show Stepper & Progress
        processingCard.classList.remove('hidden');
        workspaceSection.classList.add('hidden');
        updateProgress(10, 'Step 1: Extracting Metadata & Audio Specs...', 'step1');

        const timers = [];
        try {
            timers.push(setTimeout(() => updateProgress(30, 'Step 2: Slicing Audio Chunks...', 'step2'), 1500));
            timers.push(setTimeout(() => updateProgress(55, 'Step 3: Transcribing Audio with Speech-to-Text...', 'step3'), 3500));
            timers.push(setTimeout(() => updateProgress(80, 'Step 4: AI Summarization & Key Insights...', 'step4'), 7000));
            timers.push(setTimeout(() => updateProgress(95, 'Step 5: Building RAG Vector Index...', 'step5'), 10000));

            const res = await fetch('/api/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ source: url, language: language })
            });

            timers.forEach(t => clearTimeout(t));

            const data = await res.json();
            if (data.success) {
                updateProgress(100, 'Analysis Complete!', 'step5');
                setTimeout(() => {
                    processingCard.classList.add('hidden');
                    workspaceSection.classList.remove('hidden');
                    renderResults(data);
                }, 600);
            } else {
                const errorMsg = data.detail || data.error || data.message || 'Unknown error during pipeline execution.';
                processingStepTitle.textContent = `Error: ${errorMsg}`;
                alert(`Error processing video: ${errorMsg}`);
                setTimeout(() => processingCard.classList.add('hidden'), 3000);
            }
        } catch (err) {
            timers.forEach(t => clearTimeout(t));
            console.error('Pipeline error:', err);
            alert(`Failed to connect to LUMORA AI server: ${err.message || err}`);
            processingCard.classList.add('hidden');
        }
    });

    function updateProgress(percent, statusText, stepId) {
        progressBarFill.style.width = `${percent}%`;
        processingStepTitle.textContent = statusText;
        
        ['step1', 'step2', 'step3', 'step4', 'step5'].forEach(id => {
            const el = document.getElementById(id);
            if (id === stepId) {
                el.classList.add('active');
            } else if (parseInt(id.replace('step', '')) < parseInt(stepId.replace('step', ''))) {
                el.classList.remove('active');
                el.classList.add('completed');
            }
        });
    }

    function renderResults(data) {
        if (data.metadata) renderMetadata(data.metadata);

        summaryContent.innerHTML = formatMarkdown(data.summary || "No summary available.");
        talksContent.innerHTML = formatMarkdown(data.key_talks || "No key talks extracted.");
        actionItemsContent.innerHTML = formatMarkdown(data.action_items || "No action items extracted.");
        keyDecisionsContent.innerHTML = formatMarkdown(data.key_decisions || "No key decisions extracted.");
        openQuestionsContent.innerHTML = formatMarkdown(data.open_questions || "No open questions extracted.");

        fullTranscriptText = data.transcript || "";
        transcriptContent.textContent = fullTranscriptText;
    }

    function formatMarkdown(text) {
        if (!text) return "";
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/^# (.*$)/gim, '<h3>$1</h3>')
            .replace(/^## (.*$)/gim, '<h4>$1</h4>')
            .replace(/^\- (.*$)/gim, '• $1<br>')
            .replace(/\n/g, '<br>');
    }

    // 4. Tab Navigation
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            const targetTab = btn.getAttribute('data-tab');
            const paneId = 'tab' + targetTab.charAt(0).toUpperCase() + targetTab.slice(1);
            document.getElementById(paneId).classList.add('active');
        });
    });

    // 5. Transcript Search Filter
    transcriptSearchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        if (!query) {
            transcriptContent.textContent = fullTranscriptText;
            return;
        }
        const sentences = fullTranscriptText.split('. ');
        const matches = sentences.filter(s => s.toLowerCase().includes(query));
        transcriptContent.innerHTML = matches.map(s => s.replace(new RegExp(query, 'gi'), match => `<mark style="background:#FF6B35; color:#fff; padding:2px 4px; border-radius:4px;">${match}</mark>`)).join('. ');
    });

    // 6. Floating Chatbot Bubble Logic
    chatToggleBtn.addEventListener('click', () => {
        chatModal.classList.toggle('hidden');
    });

    chatCloseBtn.addEventListener('click', () => {
        chatModal.classList.add('hidden');
    });

    chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const msg = chatInput.value.trim();
        if (!msg) return;
        sendChatMessage(msg);
        chatInput.value = '';
    });

    window.sendQuickPrompt = function(promptText) {
        chatModal.classList.remove('hidden');
        sendChatMessage(promptText);
    };

    window.copyContent = function(elementId) {
        const el = document.getElementById(elementId);
        if (el) {
            navigator.clipboard.writeText(el.innerText);
            alert('Content copied to clipboard!');
        }
    };

    async function sendChatMessage(question) {
        appendMessage(question, 'user');
        const loadingId = appendMessage('Thinking...', 'ai', true);

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question })
            });

            const data = await res.json();
            removeMessage(loadingId);

            if (data.answer) {
                appendMessage(data.answer, 'ai');
            } else {
                appendMessage('Sorry, I could not process your query.', 'ai');
            }
        } catch (err) {
            removeMessage(loadingId);
            appendMessage('Error communicating with LUMORA AI chat engine.', 'ai');
        }
    }

    function appendMessage(text, sender, isLoading = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}-message`;
        const msgId = 'msg_' + Date.now();
        msgDiv.id = msgId;

        const bubble = document.createElement('div');
        bubble.className = 'msg-bubble';
        bubble.innerHTML = formatMarkdown(text);

        if (isLoading) {
            bubble.style.fontStyle = 'italic';
            bubble.style.opacity = '0.7';
        }

        msgDiv.appendChild(bubble);
        chatBody.appendChild(msgDiv);
        chatBody.scrollTop = chatBody.scrollHeight;
        return msgId;
    }

    function removeMessage(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    // 7. Interactive Ambient Cosmic Particle Canvas
    const canvas = document.getElementById('gravityCanvas');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        let width = canvas.width = window.innerWidth;
        let height = canvas.height = window.innerHeight;

        window.addEventListener('resize', () => {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        });

        const particles = [];
        const numParticles = 45;
        const colors = [
            'rgba(168, 85, 247, ',
            'rgba(59, 130, 246, ',
            'rgba(236, 72, 153, '
        ];

        for (let i = 0; i < numParticles; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,
                radius: Math.random() * 2.8 + 0.8,
                color: colors[Math.floor(Math.random() * colors.length)],
                alpha: Math.random() * 0.45 + 0.15,
                speedX: (Math.random() - 0.5) * 0.45,
                speedY: (Math.random() - 0.5) * 0.45
            });
        }

        function animateCanvas() {
            ctx.clearRect(0, 0, width, height);
            particles.forEach(p => {
                p.x += p.speedX;
                p.y += p.speedY;

                if (p.x < 0) p.x = width;
                if (p.x > width) p.x = 0;
                if (p.y < 0) p.y = height;
                if (p.y > height) p.y = 0;

                ctx.beginPath();
                ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                ctx.fillStyle = p.color + p.alpha + ')';
                ctx.shadowBlur = 14;
                ctx.shadowColor = '#A855F7';
                ctx.fill();
            });
            requestAnimationFrame(animateCanvas);
        }
        animateCanvas();
    }
});
