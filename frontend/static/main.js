// 全局状态
let currentDeckId = null;

// DOM 元素
const deckList = document.getElementById('deck-list');
const cardList = document.getElementById('card-list');
const cardSection = document.getElementById('card-section');
const currentDeckName = document.getElementById('current-deck-name');
const reviewCount = document.getElementById('review-count');

// 模态框
const modalDeck = document.getElementById('modal-deck');
const modalCard = document.getElementById('modal-card');

// 按钮
const btnAddDeck = document.getElementById('btn-add-deck');
const btnAddCard = document.getElementById('btn-add-card');
const btnBackToDecks = document.getElementById('btn-back-to-decks');
const btnCancelDeck = document.getElementById('btn-cancel-deck');
const btnCancelCard = document.getElementById('btn-cancel-card');

// 表单
const formDeck = document.getElementById('form-deck');
const formCard = document.getElementById('form-card');

// ==================== 初始化 ====================

document.addEventListener('DOMContentLoaded', () => {
    loadDecks();
    loadReviewStats();
    initEventListeners();
});

function initEventListeners() {
    // 牌组相关
    btnAddDeck.addEventListener('click', () => openModal(modalDeck));
    btnCancelDeck.addEventListener('click', () => closeModal(modalDeck));
    formDeck.addEventListener('submit', handleCreateDeck);

    // 卡片相关
    btnAddCard.addEventListener('click', () => openModal(modalCard));
    btnCancelCard.addEventListener('click', () => closeModal(modalCard));
    formCard.addEventListener('submit', handleCreateCard);
    btnBackToDecks.addEventListener('click', showDeckView);

    // 点击模态框背景关闭
    modalDeck.addEventListener('click', (e) => {
        if (e.target === modalDeck) closeModal(modalDeck);
    });
    modalCard.addEventListener('click', (e) => {
        if (e.target === modalCard) closeModal(modalCard);
    });
}

// ==================== 模态框控制 ====================

function openModal(modal) {
    modal.classList.add('active');
}

function closeModal(modal) {
    modal.classList.remove('active');
    // 清空表单
    modal.querySelector('form').reset();
}

// ==================== 视图切换 ====================

function showDeckView() {
    cardSection.style.display = 'none';
    document.querySelector('.section').style.display = 'block';
    currentDeckId = null;
    loadDecks();
}

function showCardView(deckId, deckName) {
    currentDeckId = deckId;
    currentDeckName.textContent = deckName;
    document.querySelector('.section').style.display = 'none';
    cardSection.style.display = 'block';
    loadCards(deckId);
}

// ==================== API 请求 ====================

async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '请求失败');
        }

        return await response.json();
    } catch (error) {
        alert('错误: ' + error.message);
        throw error;
    }
}

// ==================== 复习统计 ====================

async function loadReviewStats() {
    try {
        const cards = await apiRequest('/api/review/cards');
        reviewCount.textContent = cards.length;
    } catch (error) {
        console.error('加载复习统计失败:', error);
        reviewCount.textContent = '0';
    }
}

// ==================== 牌组操作 ====================

async function loadDecks() {
    try {
        const decks = await apiRequest('/api/decks');
        renderDecks(decks);
    } catch (error) {
        console.error('加载牌组失败:', error);
    }
}

function renderDecks(decks) {
    if (decks.length === 0) {
        deckList.innerHTML = `
            <div class="empty-state">
                <p>还没有牌组</p>
                <p>点击"新建牌组"开始创建吧!</p>
            </div>
        `;
        return;
    }

    deckList.innerHTML = decks.map(deck => `
        <div class="deck-card" onclick="showCardView(${deck.id}, '${deck.name}')">
            <h3>${deck.name}</h3>
            <p>${deck.description || '暂无描述'}</p>
            <div class="deck-card-footer">
                <span class="deck-card-count">📇 ${deck.card_count} 张卡片</span>
                <button class="btn btn-danger" onclick="event.stopPropagation(); deleteDeck(${deck.id})">删除</button>
            </div>
        </div>
    `).join('');
}

async function handleCreateDeck(e) {
    e.preventDefault();

    const name = document.getElementById('deck-name').value.trim();
    const description = document.getElementById('deck-description').value.trim();

    try {
        await apiRequest('/api/decks', {
            method: 'POST',
            body: JSON.stringify({ name, description }),
        });

        closeModal(modalDeck);
        loadDecks();
    } catch (error) {
        console.error('创建牌组失败:', error);
    }
}

async function deleteDeck(deckId) {
    if (!confirm('确定要删除这个牌组吗?所有卡片也会被删除!')) {
        return;
    }

    try {
        await apiRequest(`/api/decks/${deckId}`, {
            method: 'DELETE',
        });

        loadDecks();
        // 重新加载复习统计，因为删除了牌组和卡片
        loadReviewStats();
    } catch (error) {
        console.error('删除牌组失败:', error);
    }
}

// ==================== 卡片操作 ====================

async function loadCards(deckId) {
    try {
        const cards = await apiRequest(`/api/decks/${deckId}/cards`);
        renderCards(cards);
    } catch (error) {
        console.error('加载卡片失败:', error);
    }
}

function renderCards(cards) {
    if (cards.length === 0) {
        cardList.innerHTML = `
            <div class="empty-state">
                <p>这个牌组还没有卡片</p>
                <p>点击"新建卡片"开始添加吧!</p>
            </div>
        `;
        return;
    }

    cardList.innerHTML = cards.map(card => `
        <div class="card-item">
            <div class="card-item-header">
                <span style="color: #999; font-size: 0.85rem;">${new Date(card.created_at).toLocaleString('zh-CN')}</span>
                <button class="btn btn-danger" onclick="deleteCard(${card.id})">删除</button>
            </div>
            <div class="card-item-content">
                <div class="card-side">
                    <h4>正面</h4>
                    <p>${card.front}</p>
                </div>
                <div class="card-side">
                    <h4>背面</h4>
                    <p>${card.back}</p>
                </div>
            </div>
        </div>
    `).join('');
}

async function handleCreateCard(e) {
    e.preventDefault();

    const front = document.getElementById('card-front').value.trim();
    const back = document.getElementById('card-back').value.trim();

    try {
        await apiRequest('/api/cards', {
            method: 'POST',
            body: JSON.stringify({
                deck_id: currentDeckId,
                front,
                back,
            }),
        });

        closeModal(modalCard);
        loadCards(currentDeckId);
        // 重新加载复习统计，因为新增了卡片
        loadReviewStats();
    } catch (error) {
        console.error('创建卡片失败:', error);
    }
}

async function deleteCard(cardId) {
    if (!confirm('确定要删除这张卡片吗?')) {
        return;
    }

    try {
        await apiRequest(`/api/cards/${cardId}`, {
            method: 'DELETE',
        });

        loadCards(currentDeckId);
        // 重新加载复习统计，因为删除了卡片
        loadReviewStats();
    } catch (error) {
        console.error('删除卡片失败:', error);
    }
}
