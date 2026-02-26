"""
间隔重复系统（Spaced Repetition System）模块

基于 Anki 的 SM-2 变体算法实现，用于管理卡片的复习调度和难度调整。
"""

import time
from typing import Dict, Any


# Anki SM-2 算法常量
DEFAULT_EASE = 2.5  # 默认难度因子
MIN_EASE = 1.3  # 最小难度因子
EASE_DECREMENT = 0.15  # 困难时减少的 ease 值
EASE_INCREMENT = 0.15  # 简单时增加的 ease 值
SECONDS_PER_DAY = 86400  # 一天的秒数

# 首次复习的固定间隔（天数）
FIRST_INTERVAL_AGAIN = 0.0  # Again: 立即重来（0 天）
FIRST_INTERVAL_HARD = 1.0  # Hard: 1 天后
FIRST_INTERVAL_GOOD = 1.0  # Good: 1 天后
FIRST_INTERVAL_EASY = 4.0  # Easy: 4 天后

# 学习阶段的间隔（秒）
LEARNING_INTERVAL_AGAIN = 60  # Again: 1 分钟后
LEARNING_INTERVAL_HARD = 600  # Hard: 10 分钟后
LEARNING_INTERVAL_GOOD = 3600  # Good: 1 小时后
LEARNING_INTERVAL_EASY = 86400  # Easy: 1 天后


def update_card(card: Dict[str, Any], rating: int) -> Dict[str, Any]:
    """
    根据用户评分更新卡片的 SRS 参数（基于 Anki SM-2 变体算法）。
    
    此函数实现了 Anki 的间隔重复算法，根据用户的复习表现调整卡片的
    难度因子（ease）、复习间隔（interval）和下次复习时间（due）。
    
    Args:
        card: 卡片字典，必须包含以下字段：
            - id: 卡片 ID
            - type: 卡片类型，'new'、'learning' 或 'review'
            - ease: 当前难度因子（REAL，默认 2.5）
            - interval: 当前复习间隔，天数（REAL，新卡片为 None）
            - reps: 复习次数（INTEGER，默认 0）
            - lapses: 遗忘次数（INTEGER，默认 0）
            - due: 下次复习时间，Unix 时间戳（INTEGER）
            其他字段（如 front、back、deck_id 等）会被保留在返回的字典中。
        
        rating: 用户评分，整数，取值范围 0-3：
            - 0: Again（重来）- 答错了，需要重新学习
            - 1: Hard（困难）- 答对了但很困难
            - 2: Good（良好）- 答对了，正常难度
            - 3: Easy（简单）- 答对了，很简单
    
    Returns:
        更新后的卡片字典，包含所有原始字段和更新后的 SRS 字段：
            - type: 更新后的卡片类型
            - ease: 更新后的难度因子（范围 1.3 到无穷大）
            - interval: 更新后的复习间隔（天数）
            - reps: 更新后的复习次数
            - lapses: 更新后的遗忘次数
            - due: 更新后的下次复习时间（Unix 时间戳）
    
    Raises:
        ValueError: 如果 rating 不在 0-3 范围内
        KeyError: 如果 card 字典缺少必需的字段
    
    Algorithm Details:
        1. Ease Factor 调整：
           - Again (0): ease -= 0.15（最低 1.3）
           - Hard (1): ease -= 0.15（最低 1.3）
           - Good (2): ease 不变
           - Easy (3): ease += 0.15
        
        2. Interval 计算：
           - 新卡片（type='new'）或首次复习（reps=0）：
             * Again: 0 天（立即重来）
             * Hard: 1 天
             * Good: 1 天
             * Easy: 4 天
           - 学习中的卡片（type='learning'）：
             * Again: 1 分钟后
             * Hard: 10 分钟后
             * Good: 1 小时后
             * Easy: 1 天后
           - 复习中的卡片（type='review'）：
             * Again: 重置为学习状态，interval = None
             * Hard/Good/Easy: interval = interval * ease
        
        3. Due Time 计算：
           - 学习阶段：due = 当前时间 + interval（秒）
           - 复习阶段：due = 当前时间 + interval * 86400（秒）
        
        4. Type 状态转换：
           - new -> learning: 首次学习
           - learning -> review: 学习完成（Good 或 Easy）
           - review -> learning: 答错时重置（Again）
    
    Example:
        >>> card = {
        ...     'id': 1,
        ...     'type': 'new',
        ...     'ease': 2.5,
        ...     'interval': None,
        ...     'reps': 0,
        ...     'lapses': 0,
        ...     'due': 1704067200
        ... }
        >>> updated = update_card(card, rating=2)  # Good
        >>> updated['type']
        'review'
        >>> updated['interval']
        1.0
        >>> updated['reps']
        1
    """
    # ============================================
    # 参数验证
    # ============================================
    if not isinstance(rating, int) or rating < 0 or rating > 3:
        raise ValueError(
            f"rating 必须在 0-3 范围内，当前值: {rating}。"
            "0=Again, 1=Hard, 2=Good, 3=Easy"
        )
    
    # 检查必需字段
    required_fields = ['id', 'type']
    missing_fields = [field for field in required_fields if field not in card]
    if missing_fields:
        raise KeyError(f"card 字典缺少必需字段: {missing_fields}")
    
    # 创建卡片副本，避免修改原始字典
    updated_card = card.copy()
    
    # 获取当前字段值，使用默认值如果不存在
    card_type = updated_card.get('type', 'new')
    ease = updated_card.get('ease', DEFAULT_EASE)
    interval = updated_card.get('interval')
    reps = updated_card.get('reps', 0)
    lapses = updated_card.get('lapses', 0)
    current_time = int(time.time())
    
    # ============================================
    # 更新 Ease Factor
    # ============================================
    if rating == 0:  # Again
        ease = max(MIN_EASE, ease - EASE_DECREMENT)
    elif rating == 1:  # Hard
        ease = max(MIN_EASE, ease - EASE_DECREMENT)
    elif rating == 2:  # Good
        # ease 不变
        pass
    elif rating == 3:  # Easy
        ease = ease + EASE_INCREMENT
    
    updated_card['ease'] = round(ease, 2)  # 保留 2 位小数
    
    # ============================================
    # 根据卡片类型和评分计算 Interval 和 Due
    # ============================================
    if card_type == 'new':
        # 新卡片首次学习
        if rating == 0:  # Again
            interval_days = FIRST_INTERVAL_AGAIN
            due_time = current_time + LEARNING_INTERVAL_AGAIN
            updated_card['type'] = 'learning'
        elif rating == 1:  # Hard
            interval_days = FIRST_INTERVAL_HARD
            due_time = current_time + int(LEARNING_INTERVAL_HARD)
            updated_card['type'] = 'learning'
        elif rating == 2:  # Good
            interval_days = FIRST_INTERVAL_GOOD
            due_time = current_time + int(LEARNING_INTERVAL_GOOD)
            updated_card['type'] = 'review'  # Good 直接进入复习阶段
            reps += 1
        elif rating == 3:  # Easy
            interval_days = FIRST_INTERVAL_EASY
            due_time = current_time + int(interval_days * SECONDS_PER_DAY)
            updated_card['type'] = 'review'  # Easy 直接进入复习阶段
            reps += 1
        
        updated_card['interval'] = interval_days
    
    elif card_type == 'learning':
        # 学习中的卡片
        if rating == 0:  # Again
            interval_days = None
            due_time = current_time + LEARNING_INTERVAL_AGAIN
            updated_card['type'] = 'learning'  # 保持学习状态
        elif rating == 1:  # Hard
            interval_days = None
            due_time = current_time + LEARNING_INTERVAL_HARD
            updated_card['type'] = 'learning'  # 保持学习状态
        elif rating == 2:  # Good
            interval_days = FIRST_INTERVAL_GOOD
            due_time = current_time + int(interval_days * SECONDS_PER_DAY)
            updated_card['type'] = 'review'  # 进入复习阶段
            reps += 1
        elif rating == 3:  # Easy
            interval_days = FIRST_INTERVAL_EASY
            due_time = current_time + int(interval_days * SECONDS_PER_DAY)
            updated_card['type'] = 'review'  # 进入复习阶段
            reps += 1
        
        updated_card['interval'] = interval_days
    
    elif card_type == 'review':
        # 复习中的卡片
        if rating == 0:  # Again - 答错了，重置为学习状态
            interval_days = None
            due_time = current_time + LEARNING_INTERVAL_AGAIN
            updated_card['type'] = 'learning'  # 重置为学习状态
            lapses += 1
            # reps 不增加（因为答错了）
            # 注意：这里不更新 reps，保持原值
        else:
            # Hard/Good/Easy - 答对了
            if interval is None or interval == 0:
                # 如果 interval 为空或 0，使用首次复习间隔
                if rating == 1:  # Hard
                    interval_days = FIRST_INTERVAL_HARD
                elif rating == 2:  # Good
                    interval_days = FIRST_INTERVAL_GOOD
                else:  # Easy
                    interval_days = FIRST_INTERVAL_EASY
            else:
                # 正常复习：interval = interval * ease
                interval_days = interval * ease
            
            due_time = current_time + int(interval_days * SECONDS_PER_DAY)
            updated_card['type'] = 'review'  # 保持复习状态
            reps += 1  # 只有答对时才增加 reps
        
        updated_card['interval'] = round(interval_days, 2) if interval_days is not None else None
    
    # ============================================
    # 更新其他字段
    # ============================================
    # 注意：reps 已经在各个分支中更新（review 阶段 rating=0 时不更新）
    updated_card['reps'] = reps
    updated_card['lapses'] = lapses
    updated_card['due'] = due_time
    
    return updated_card


def get_due_cards(conn, deck_id: int = None, limit: int = None) -> list:
    """
    获取需要复习的卡片列表。
    
    Args:
        conn: 数据库连接对象（sqlite3.Connection）
        deck_id: 可选，指定牌组 ID。如果为 None，返回所有牌组的待复习卡片
        limit: 可选，限制返回的卡片数量
    
    Returns:
        待复习卡片列表，按 due 时间升序排列。每个卡片是一个字典。
    
    Note:
        此函数假设 conn.row_factory 已设置为 sqlite3.Row（在 database.py 中设置）。
        返回的字典使用 row.keys() 获取字段名。
    """
    current_time = int(time.time())
    
    query = """
        SELECT * FROM cards 
        WHERE due <= ? AND type != 'new'
    """
    params = [current_time]
    
    if deck_id is not None:
        query += " AND deck_id = ?"
        params.append(deck_id)
    
    query += " ORDER BY due ASC"
    
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    
    cursor = conn.cursor()
    cursor.execute(query, params)
    
    # 将 sqlite3.Row 转换为字典
    rows = cursor.fetchall()
    return [{key: row[key] for key in row.keys()} for row in rows]
