"""
FastAPI 应用入口 - 本地 Anki 替代品
"""
from fastapi import FastAPI, HTTPException, Path, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import sqlite3
import time
from pathlib import Path as PathLib

from database import init_database, get_connection, dict_from_row
import srs

# ==================== 配置常量 ====================

# 每日新卡上限（可以后续改为用户配置）
DAILY_NEW_CARDS_LIMIT = 20

# 初始化 FastAPI 应用
app = FastAPI(title="My Anki", description="本地 Anki 替代品")

# 初始化数据库
init_database()

# 挂载静态文件
FRONTEND_DIR = PathLib(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND_DIR / "static"), name="static")


# ==================== Pydantic 模型 ====================

class DeckCreate(BaseModel):
    """创建牌组的请求模型"""
    name: str = Field(..., description="牌组名称", example="Python 基础")
    description: Optional[str] = Field(default="", description="牌组描述", example="Python 编程基础知识点")


class DeckResponse(BaseModel):
    """牌组响应模型"""
    id: int = Field(..., description="牌组 ID", example=1)
    name: str = Field(..., description="牌组名称", example="Python 基础")
    description: Optional[str] = Field(None, description="牌组描述", example="Python 编程基础知识点")
    created_at: str = Field(..., description="创建时间", example="2024-01-01T00:00:00")
    card_count: int = Field(default=0, description="卡片数量", example=10)


class CardCreate(BaseModel):
    """创建卡片的请求模型"""
    deck_id: int = Field(..., description="所属牌组 ID", example=1)
    front: str = Field(..., description="卡片正面内容", example="什么是 Python？")
    back: str = Field(..., description="卡片背面内容", example="Python 是一种高级编程语言")


class CardResponse(BaseModel):
    """卡片响应模型"""
    id: int = Field(..., description="卡片 ID", example=1)
    deck_id: int = Field(..., description="所属牌组 ID", example=1)
    front: str = Field(..., description="卡片正面内容", example="什么是 Python？")
    back: str = Field(..., description="卡片背面内容", example="Python 是一种高级编程语言")
    created_at: str = Field(..., description="创建时间", example="2024-01-01T00:00:00")
    due: Optional[int] = Field(None, description="下次复习时间 (Unix 时间戳)", example=1704067200)
    interval: Optional[float] = Field(None, description="复习间隔 (天数)", example=1.0)
    ease: float = Field(2.5, description="难度因子", example=2.5)
    reps: int = Field(0, description="复习次数", example=0)
    lapses: int = Field(0, description="遗忘次数", example=0)
    type: str = Field("new", description="卡片类型", example="new")


class GradeRequest(BaseModel):
    """评分请求模型"""
    card_id: int = Field(..., description="卡片 ID", example=1)
    rating: int = Field(..., description="评分 (0=Again, 1=Hard, 2=Good, 3=Easy)", example=2, ge=0, le=3)


# ==================== 根路由 ====================

@app.get(
    "/",
    tags=["前端"],
    summary="返回主页面",
    description="返回应用的主页面 HTML 文件",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回主页面",
            "content": {"text/html": {}}
        }
    }
)
async def read_root():
    """返回主页面"""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get(
    "/index.html",
    tags=["前端"],
    summary="返回主页面",
    description="返回应用的主页面 HTML 文件（别名路由）",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回主页面",
            "content": {"text/html": {}}
        }
    }
)
async def read_index_page():
    """返回主页面（别名路由）"""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get(
    "/review.html",
    tags=["前端"],
    summary="返回复习页面",
    description="返回复习卡片的 HTML 页面",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回复习页面",
            "content": {"text/html": {}}
        }
    }
)
async def read_review_page():
    """返回复习页面"""
    return FileResponse(FRONTEND_DIR / "review.html")


@app.get(
    "/settings.html",
    tags=["前端"],
    summary="返回设置页面",
    description="返回用户配置设置的 HTML 页面",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回设置页面",
            "content": {"text/html": {}}
        }
    }
)
async def read_settings_page():
    """返回设置页面"""
    return FileResponse(FRONTEND_DIR / "settings.html")


# ==================== 牌组 API ====================

@app.get(
    "/api/decks",
    tags=["牌组"],
    summary="获取所有牌组",
    description="获取系统中所有牌组列表，包括每个牌组的卡片数量",
    response_model=List[DeckResponse],
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回牌组列表",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "name": "Python 基础",
                            "description": "Python 编程基础知识点",
                            "created_at": "2024-01-01T00:00:00",
                            "card_count": 10
                        }
                    ]
                }
            }
        }
    }
)
async def get_decks():
    """获取所有牌组"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT d.*, COUNT(c.id) as card_count
        FROM decks d
        LEFT JOIN cards c ON d.id = c.deck_id
        GROUP BY d.id
        ORDER BY d.created_at DESC
    """)
    
    decks = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    
    return decks


@app.post(
    "/api/decks",
    tags=["牌组"],
    summary="创建新牌组",
    description="创建一个新的牌组。牌组名称必须唯一，如果名称已存在将返回错误",
    response_model=DeckResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "成功创建牌组",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "name": "Python 基础",
                        "description": "Python 编程基础知识点",
                        "created_at": "2024-01-01T00:00:00",
                        "card_count": 0
                    }
                }
            }
        },
        400: {
            "description": "牌组名称已存在",
            "content": {
                "application/json": {
                    "example": {"detail": "牌组名称已存在"}
                }
            }
        }
    }
)
async def create_deck(deck: DeckCreate):
    """创建新牌组"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO decks (name, description) VALUES (?, ?)",
            (deck.name, deck.description)
        )
        conn.commit()
        deck_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM decks WHERE id = ?", (deck_id,))
        new_deck = dict_from_row(cursor.fetchone())
        new_deck['card_count'] = 0
        
        conn.close()
        return new_deck
    
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="牌组名称已存在")


@app.delete(
    "/api/decks/{deck_id}",
    tags=["牌组"],
    summary="删除牌组",
    description="删除指定的牌组。删除牌组会同时删除该牌组下的所有卡片",
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功删除牌组",
            "content": {
                "application/json": {
                    "example": {"message": "牌组已删除"}
                }
            }
        },
        404: {
            "description": "牌组不存在",
            "content": {
                "application/json": {
                    "example": {"detail": "牌组不存在"}
                }
            }
        }
    }
)
async def delete_deck(
    deck_id: int = Path(..., description="要删除的牌组 ID", example=1, gt=0)
):
    """删除牌组"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
    
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="牌组不存在")
    
    conn.commit()
    conn.close()
    
    return {"message": "牌组已删除"}


# ==================== 卡片 API ====================

@app.get(
    "/api/decks/{deck_id}/cards",
    tags=["卡片"],
    summary="获取指定牌组的所有卡片",
    description="获取指定牌组下的所有卡片列表，按创建时间倒序排列",
    response_model=List[CardResponse],
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回卡片列表",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "deck_id": 1,
                            "front": "什么是 Python？",
                            "back": "Python 是一种高级编程语言",
                            "created_at": "2024-01-01T00:00:00"
                        }
                    ]
                }
            }
        },
        404: {
            "description": "牌组不存在",
            "content": {
                "application/json": {
                    "example": {"detail": "牌组不存在"}
                }
            }
        }
    }
)
async def get_cards(
    deck_id: int = Path(..., description="牌组 ID", example=1, gt=0)
):
    """获取指定牌组的所有卡片"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM cards WHERE deck_id = ? ORDER BY created_at DESC",
        (deck_id,)
    )
    
    cards = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()
    
    return cards


@app.post(
    "/api/cards",
    tags=["卡片"],
    summary="创建新卡片",
    description="在指定牌组中创建一张新卡片。需要提供卡片正面和背面内容",
    response_model=CardResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "成功创建卡片",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "deck_id": 1,
                        "front": "什么是 Python？",
                        "back": "Python 是一种高级编程语言",
                        "created_at": "2024-01-01T00:00:00"
                    }
                }
            }
        },
        404: {
            "description": "牌组不存在",
            "content": {
                "application/json": {
                    "example": {"detail": "牌组不存在"}
                }
            }
        }
    }
)
async def create_card(card: CardCreate):
    """创建新卡片"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 验证牌组是否存在
    cursor.execute("SELECT id FROM decks WHERE id = ?", (card.deck_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="牌组不存在")
    
    cursor.execute(
        "INSERT INTO cards (deck_id, front, back) VALUES (?, ?, ?)",
        (card.deck_id, card.front, card.back)
    )
    conn.commit()
    card_id = cursor.lastrowid
    
    cursor.execute("SELECT * FROM cards WHERE id = ?", (card_id,))
    new_card = dict_from_row(cursor.fetchone())
    
    conn.close()
    return new_card


@app.delete(
    "/api/cards/{card_id}",
    tags=["卡片"],
    summary="删除卡片",
    description="删除指定的卡片",
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功删除卡片",
            "content": {
                "application/json": {
                    "example": {"message": "卡片已删除"}
                }
            }
        },
        404: {
            "description": "卡片不存在",
            "content": {
                "application/json": {
                    "example": {"detail": "卡片不存在"}
                }
            }
        }
    }
)
async def delete_card(
    card_id: int = Path(..., description="要删除的卡片 ID", example=1, gt=0)
):
    """删除卡片"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="卡片不存在")
    
    conn.commit()
    conn.close()
    
    return {"message": "卡片已删除"}


# ==================== 复习 API ====================

@app.get(
    "/api/review/cards",
    tags=["复习"],
    summary="获取今日学习任务卡片",
    description="""
    获取今日学习任务卡片，遵循标准间隔重复系统调度策略：
    
    **调度规则：**
    1. 优先返回所有到期的复习卡和学习卡（due <= 当前时间，type IN ('learning', 'review')）
    2. 用剩余配额填充新卡片（type = 'new'），最多不超过每日新卡上限
    3. 新卡按创建时间升序排列（先进先出）
    4. 新卡的 due 字段保持为创建时间，不会被修改
    
    **示例场景：**
    - 每日新卡上限 = 20
    - 今天有 5 张到期复习卡 + 100 张新卡 → 返回 5 张复习卡 + 15 张新卡（共 20 张）
    - 明天若无到期卡 → 返回 20 张新卡
    - 后天有 25 张到期复习卡 → 返回 20 张复习卡 + 0 张新卡（共 20 张）
    
    **返回顺序：**
    1. 学习中的卡片（type='learning'）按 due 升序
    2. 复习中的卡片（type='review'）按 due 升序  
    3. 新卡片（type='new'）按 created_at 升序
    """,
    response_model=List[CardResponse],
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功返回今日学习任务卡片列表",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "deck_id": 1,
                            "front": "什么是 Python？",
                            "back": "Python 是一种高级编程语言",
                            "created_at": "2024-01-01T00:00:00",
                            "due": 1704067200,
                            "interval": 1.0,
                            "ease": 2.5,
                            "reps": 1,
                            "lapses": 0,
                            "type": "learning"
                        },
                        {
                            "id": 2,
                            "deck_id": 1,
                            "front": "什么是变量？",
                            "back": "变量是存储数据的容器",
                            "created_at": "2024-01-02T00:00:00",
                            "due": 1704153600,
                            "interval": None,
                            "ease": 2.5,
                            "reps": 0,
                            "lapses": 0,
                            "type": "new"
                        }
                    ]
                }
            }
        }
    }
)
async def get_review_cards():
    """
    获取今日学习任务卡片
    
    实现标准间隔重复系统的卡片调度策略：
    1. 优先返回所有到期的复习卡和学习卡
    2. 用剩余配额填充新卡片，不超过每日新卡上限
    3. 新卡按创建时间先进先出排序
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    current_time = int(time.time())
    
    # 第一步：获取所有到期的复习卡和学习卡（无数量限制）
    cursor.execute("""
        SELECT * FROM cards 
        WHERE due <= ? AND type IN ('learning', 'review')
        ORDER BY 
            CASE type 
                WHEN 'learning' THEN 1 
                WHEN 'review' THEN 2 
            END,
            due ASC
    """, (current_time,))
    
    due_cards = [dict_from_row(row) for row in cursor.fetchall()]
    due_cards_count = len(due_cards)
    
    # 第二步：计算新卡配额
    remaining_quota = max(0, DAILY_NEW_CARDS_LIMIT - due_cards_count)
    
    # 第三步：获取新卡片（如果还有配额）
    new_cards = []
    if remaining_quota > 0:
        cursor.execute("""
            SELECT * FROM cards 
            WHERE type = 'new'
            ORDER BY created_at ASC
            LIMIT ?
        """, (remaining_quota,))
        
        new_cards = [dict_from_row(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # 合并结果：到期卡片 + 新卡片
    result_cards = due_cards + new_cards
    
    return result_cards


@app.post(
    "/api/review/grade",
    tags=["复习"],
    summary="为卡片评分",
    description="对复习的卡片进行评分，系统会根据评分更新卡片的复习计划",
    response_model=CardResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "成功评分并返回更新后的卡片",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "deck_id": 1,
                        "front": "什么是 Python？",
                        "back": "Python 是一种高级编程语言",
                        "created_at": "2024-01-01T00:00:00",
                        "due": 1704153600,
                        "interval": 2.5,
                        "ease": 2.5,
                        "reps": 2,
                        "lapses": 0,
                        "type": "review"
                    }
                }
            }
        },
        404: {
            "description": "卡片不存在",
            "content": {
                "application/json": {
                    "example": {"detail": "卡片不存在"}
                }
            }
        },
        400: {
            "description": "评分参数错误",
            "content": {
                "application/json": {
                    "example": {"detail": "评分必须在 0-3 范围内"}
                }
            }
        }
    }
)
async def grade_card(grade_request: GradeRequest):
    """为卡片评分"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 获取卡片
    cursor.execute("SELECT * FROM cards WHERE id = ?", (grade_request.card_id,))
    card_row = cursor.fetchone()
    
    if not card_row:
        conn.close()
        raise HTTPException(status_code=404, detail="卡片不存在")
    
    # 转换为字典
    card = dict_from_row(card_row)
    
    try:
        # 使用 SRS 算法更新卡片
        updated_card = srs.update_card(card, grade_request.rating)
        
        # 更新数据库
        cursor.execute("""
            UPDATE cards 
            SET due = ?, interval = ?, ease = ?, reps = ?, lapses = ?, type = ?
            WHERE id = ?
        """, (
            updated_card['due'],
            updated_card['interval'],
            updated_card['ease'],
            updated_card['reps'],
            updated_card['lapses'],
            updated_card['type'],
            grade_request.card_id
        ))
        
        conn.commit()
        
        # 返回更新后的卡片
        cursor.execute("SELECT * FROM cards WHERE id = ?", (grade_request.card_id,))
        final_card = dict_from_row(cursor.fetchone())
        
        conn.close()
        return final_card
        
    except ValueError as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


# ==================== 健康检查 ====================

@app.get(
    "/api/health",
    tags=["系统"],
    summary="健康检查",
    description="检查服务运行状态，用于监控和健康检查",
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "服务正常运行",
            "content": {
                "application/json": {
                    "example": {
                        "status": "ok",
                        "message": "My Anki is running"
                    }
                }
            }
        }
    }
)
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "message": "My Anki is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
