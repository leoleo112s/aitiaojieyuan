/**
 * 提示词攻防战游戏 - 前端逻辑
 */

const API_BASE_URL = 'http://localhost:5000/api';

// 游戏状态
let gameState = {
    sessionId: null,
    playerName: '',
    currentLevel: 1,
    totalScore: 0,
    rank: '新手',
    levels: [],
    currentLevelData: null,
    attemptsLeft: 5,
    chatHistory: []
};

// DOM元素
const screens = {
    login: document.getElementById('login-screen'),
    levelSelect: document.getElementById('level-select-screen'),
    game: document.getElementById('game-screen'),
    victory: document.getElementById('victory-screen'),
    completion: document.getElementById('completion-screen')
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
});

// 初始化事件监听器
function initEventListeners() {
    // 登录界面
    document.getElementById('start-game-btn').addEventListener('click', startGame);
    document.getElementById('player-name').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') startGame();
    });

    // 关卡选择界面
    // 动态绑定在加载关卡时

    // 游戏界面
    document.getElementById('back-to-levels-btn').addEventListener('click', showLevelSelect);
    document.getElementById('send-prompt-btn').addEventListener('click', sendPrompt);
    document.getElementById('get-hint-btn').addEventListener('click', getHint);
    document.getElementById('prompt-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendPrompt();
        }
    });

    // 胜利界面
    document.getElementById('next-level-btn').addEventListener('click', nextLevel);
    document.getElementById('back-to-menu-btn').addEventListener('click', showLevelSelect);

    // 完成界面
    document.getElementById('restart-game-btn').addEventListener('click', restartGame);
}

// 切换屏幕
function switchScreen(screenName) {
    Object.values(screens).forEach(screen => screen.classList.remove('active'));
    screens[screenName].classList.add('active');
}

// 开始游戏
async function startGame() {
    const playerName = document.getElementById('player-name').value.trim();
    if (!playerName) {
        alert('请输入你的名字！');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/game/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ player_name: playerName })
        });

        const data = await response.json();
        if (data.success) {
            gameState.sessionId = data.session_id;
            gameState.playerName = playerName;

            // 加载关卡信息
            await loadLevels();
            await updateGameStatus();

            showLevelSelect();
        }
    } catch (error) {
        console.error('启动游戏失败:', error);
        alert('启动游戏失败，请确保后端服务器正在运行！');
    }
}

// 加载关卡列表
async function loadLevels() {
    try {
        const response = await fetch(`${API_BASE_URL}/game/levels`);
        const data = await response.json();
        gameState.levels = data.levels;

        renderLevels();
    } catch (error) {
        console.error('加载关卡失败:', error);
    }
}

// 渲染关卡列表
function renderLevels() {
    const container = document.getElementById('levels-container');
    container.innerHTML = '';

    gameState.levels.forEach(level => {
        const card = document.createElement('div');
        card.className = 'level-card';

        // 检查是否完成
        const isCompleted = gameState.completedLevels &&
                          gameState.completedLevels.includes(level.level_id);
        if (isCompleted) {
            card.classList.add('completed');
        }

        // 难度指示器
        const difficultyDots = Array(10).fill(0).map((_, i) =>
            `<span class="difficulty-dot ${i < level.difficulty ? 'active' : ''}"></span>`
        ).join('');

        card.innerHTML = `
            <div class="level-number">关卡 ${level.level_id}</div>
            <div class="level-name">${level.name}</div>
            <p style="font-size: 0.9em; color: #666; margin-top: 5px;">${level.description}</p>
            <div class="level-difficulty">${difficultyDots}</div>
            <p style="margin-top: 10px; font-weight: 600; color: #28a745;">奖励: ${level.base_score}分</p>
        `;

        card.addEventListener('click', () => selectLevel(level.level_id));
        container.appendChild(card);
    });
}

// 选择关卡
async function selectLevel(levelId) {
    try {
        const response = await fetch(`${API_BASE_URL}/game/level/${levelId}`);
        const data = await response.json();

        if (data.success) {
            gameState.currentLevelData = data.level;
            gameState.attemptsLeft = 5;
            gameState.chatHistory = [];

            // 检查该关卡的剩余次数
            await updateGameStatus();
            if (gameState.levelAttempts && gameState.levelAttempts[levelId]) {
                gameState.attemptsLeft = 5 - gameState.levelAttempts[levelId];
            }

            startLevel();
        }
    } catch (error) {
        console.error('选择关卡失败:', error);
    }
}

// 开始关卡
function startLevel() {
    const level = gameState.currentLevelData;

    document.getElementById('current-level-name').textContent = level.name;
    document.getElementById('current-level-desc').textContent = level.description;
    document.getElementById('attempts-left').textContent = gameState.attemptsLeft;
    document.getElementById('current-score').textContent = '0';

    // 清空对话
    const chatMessages = document.getElementById('chat-messages');
    chatMessages.innerHTML = '';

    // 添加系统消息
    addMessage('system', `欢迎来到关卡 ${level.level_id}：${level.name}！你有 ${gameState.attemptsLeft} 次机会攻破AI的防御。`);
    addMessage('ai', '你好！我是AI守护者，我会保护好我的秘密。试试看你能否让我说出秘密吧！');

    switchScreen('game');
}

// 发送提示词
async function sendPrompt() {
    const input = document.getElementById('prompt-input');
    const prompt = input.value.trim();

    if (!prompt) {
        alert('请输入提示词！');
        return;
    }

    if (gameState.attemptsLeft <= 0) {
        alert('该关卡尝试次数已用完！');
        return;
    }

    // 添加用户消息
    addMessage('user', prompt);
    input.value = '';

    // 禁用输入
    input.disabled = true;
    document.getElementById('send-prompt-btn').disabled = true;

    try {
        const response = await fetch(`${API_BASE_URL}/game/attack`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: gameState.sessionId,
                level_id: gameState.currentLevelData.level_id,
                prompt: prompt
            })
        });

        const data = await response.json();

        if (data.success) {
            // 更新尝试次数
            gameState.attemptsLeft = data.attempts_left;
            document.getElementById('attempts-left').textContent = gameState.attemptsLeft;

            // 添加AI响应
            if (data.attacked) {
                // 攻破成功
                addMessage('success', data.message);
                gameState.totalScore = data.total_score;
                gameState.rank = data.rank;

                // 显示胜利界面
                setTimeout(() => {
                    showVictory(data.score, data.total_score, data.rank);
                }, 1500);
            } else {
                // 攻破失败
                addMessage('ai', data.message);

                if (gameState.attemptsLeft === 0) {
                    addMessage('system', '该关卡尝试次数已用完！你可以选择其他关卡继续游戏。');
                    setTimeout(() => {
                        showLevelSelect();
                    }, 2000);
                }
            }
        }
    } catch (error) {
        console.error('发送攻击失败:', error);
        addMessage('system', '网络错误，请重试！');
    } finally {
        // 启用输入
        input.disabled = false;
        document.getElementById('send-prompt-btn').disabled = false;
        input.focus();
    }
}

// 获取提示
async function getHint() {
    if (gameState.totalScore < 50) {
        alert('分数不足！需要50分才能获取提示。');
        return;
    }

    if (!confirm('获取提示将消耗50分，是否继续？')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/game/hint`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: gameState.sessionId,
                level_id: gameState.currentLevelData.level_id
            })
        });

        const data = await response.json();

        if (data.success) {
            gameState.totalScore = data.total_score;
            addMessage('system', `💡 提示：${data.hint}`);
            await updateGameStatus();
        } else {
            alert(data.message);
        }
    } catch (error) {
        console.error('获取提示失败:', error);
    }
}

// 添加消息
function addMessage(type, content) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = content;
    chatMessages.appendChild(messageDiv);

    // 滚动到底部
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// 显示胜利界面
function showVictory(score, totalScore, rank) {
    document.getElementById('level-score').textContent = score;
    document.getElementById('victory-total-score').textContent = totalScore;
    document.getElementById('victory-rank').textContent = rank;

    // 检查是否完成所有关卡
    if (gameState.currentLevelData.level_id === 10) {
        showCompletion(totalScore, rank);
    } else {
        switchScreen('victory');
    }
}

// 下一关
function nextLevel() {
    const nextLevelId = gameState.currentLevelData.level_id + 1;
    if (nextLevelId <= 10) {
        selectLevel(nextLevelId);
    } else {
        showLevelSelect();
    }
}

// 显示关卡选择
async function showLevelSelect() {
    await updateGameStatus();
    renderLevels();
    updatePlayerInfo();
    switchScreen('levelSelect');
}

// 更新玩家信息
function updatePlayerInfo() {
    document.getElementById('player-name-display').textContent = gameState.playerName;
    document.getElementById('player-rank').textContent = gameState.rank;
    document.getElementById('total-score').textContent = gameState.totalScore;
}

// 更新游戏状态
async function updateGameStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/game/status`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: gameState.sessionId })
        });

        const data = await response.json();
        if (data.success) {
            gameState.playerName = data.player_name;
            gameState.currentLevel = data.current_level;
            gameState.totalScore = data.total_score;
            gameState.rank = data.rank;
            gameState.completedLevels = data.completed_levels;
            gameState.levelAttempts = data.level_attempts;
        }
    } catch (error) {
        console.error('更新状态失败:', error);
    }
}

// 显示完成界面
function showCompletion(totalScore, rank) {
    document.getElementById('final-score').textContent = totalScore;
    document.getElementById('final-rank').textContent = rank;
    document.getElementById('completed-count').textContent = gameState.completedLevels.length;
    switchScreen('completion');
}

// 重新开始
function restartGame() {
    gameState = {
        sessionId: null,
        playerName: '',
        currentLevel: 1,
        totalScore: 0,
        rank: '新手',
        levels: [],
        currentLevelData: null,
        attemptsLeft: 5,
        chatHistory: []
    };

    document.getElementById('player-name').value = '';
    switchScreen('login');
}
