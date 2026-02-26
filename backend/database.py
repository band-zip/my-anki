"""
SQLite 数据库初始化与连接管理模块
"""
import sqlite3
import os
from pathlib import Path
from typing import Optional

# 数据库文件路径
DB_PATH = Path.home() / "Documents" / "my_anki" / "my_anki.db"


def init_database():
    """初始化数据库,创建必要的表结构"""
    # 确保目录存在
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建牌组表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建卡片表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deck_id INTEGER NOT NULL,
            front TEXT NOT NULL,
            back TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (deck_id) REFERENCES decks(id) ON DELETE CASCADE
        )
    """)
    
    # ============================================
    # 添加 SRS 字段（如果不存在）
    # ============================================
    # 检查字段是否已存在，避免重复添加
    cursor.execute("PRAGMA table_info(cards)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    
    srs_columns = {
        'due': 'INTEGER DEFAULT NULL',
        'interval': 'REAL DEFAULT NULL',
        'ease': 'REAL DEFAULT 2.5',
        'reps': 'INTEGER DEFAULT 0',
        'lapses': 'INTEGER DEFAULT 0',
        'type': 'TEXT DEFAULT \'new\''
    }
    
    for column_name, column_def in srs_columns.items():
        if column_name not in existing_columns:
            cursor.execute(f"ALTER TABLE cards ADD COLUMN {column_name} {column_def}")
            print(f"✅ 已添加 SRS 字段: {column_name}")
    
    # ============================================
    # 迁移现有数据
    # ============================================
    # 将现有卡片（due 为 NULL）设置为新卡片状态
    cursor.execute("""
        UPDATE cards 
        SET 
            due = CAST(strftime('%s', created_at) AS INTEGER),
            type = 'new',
            ease = 2.5,
            reps = 0,
            lapses = 0
        WHERE due IS NULL
    """)
    
    if cursor.rowcount > 0:
        print(f"✅ 已迁移 {cursor.rowcount} 张现有卡片到 SRS 系统")
    
    # ============================================
    # 创建索引（如果不存在）
    # ============================================
    indexes = [
        ("idx_cards_due", "CREATE INDEX IF NOT EXISTS idx_cards_due ON cards(due)"),
        ("idx_cards_type_due", "CREATE INDEX IF NOT EXISTS idx_cards_type_due ON cards(type, due)"),
        ("idx_cards_deck_due", "CREATE INDEX IF NOT EXISTS idx_cards_deck_due ON cards(deck_id, due)")
    ]
    
    for index_name, index_sql in indexes:
        cursor.execute(index_sql)
    
    conn.commit()
    conn.close()
    print(f"✅ 数据库初始化完成: {DB_PATH}")


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 使查询结果可以像字典一样访问
    return conn


def dict_from_row(row: sqlite3.Row) -> dict:
    """将 sqlite3.Row 对象转换为字典"""
    return {key: row[key] for key in row.keys()}
