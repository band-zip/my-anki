"""
检查数据库中卡片的实际状态
"""
import sys
import sqlite3
from pathlib import Path

# 数据库路径
DB_PATH = Path.home() / "Documents" / "my_anki" / "my_anki.db"

if not DB_PATH.exists():
    print(f"❌ 数据库文件不存在: {DB_PATH}")
    sys.exit(1)

print(f"📂 数据库路径: {DB_PATH}")
print("=" * 80)

# 连接数据库
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# 查询所有卡片的 SRS 状态
cursor.execute("""
    SELECT 
        id,
        front,
        type,
        reps,
        lapses,
        interval,
        ease,
        datetime(due, 'unixepoch', 'localtime') as due_time
    FROM cards
    ORDER BY id
""")

cards = cursor.fetchall()

if not cards:
    print("📭 数据库中没有卡片")
else:
    print(f"📊 找到 {len(cards)} 张卡片:\n")
    
    for card in cards:
        print(f"卡片 ID: {card['id']}")
        print(f"  正面: {card['front'][:50]}...")
        print(f"  类型: {card['type']}")
        print(f"  复习次数 (reps): {card['reps']}")
        print(f"  遗忘次数 (lapses): {card['lapses']}")
        print(f"  间隔 (interval): {card['interval']} 天")
        print(f"  难度 (ease): {card['ease']}")
        print(f"  下次复习: {card['due_time']}")
        print("-" * 80)

conn.close()

print("\n💡 提示:")
print("  - reps=0 且 type='new' → 新卡片，未复习")
print("  - reps=0 且 type='learning' → 学习中，点过 Again")
print("  - reps>0 且 type='review' → 已进入复习阶段")
print("  - lapses>0 → 曾经答错过")
