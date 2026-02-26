"""
测试 SRS 算法中 Again 评分的行为
"""
import sys
sys.path.append('backend')

from srs import update_card

# 测试场景 1: 新卡片点击 Again
print("=" * 50)
print("测试 1: 新卡片 (type='new') 点击 Again (rating=0)")
print("=" * 50)

new_card = {
    'id': 1,
    'type': 'new',
    'ease': 2.5,
    'interval': None,
    'reps': 0,
    'lapses': 0,
    'due': 1704067200
}

print(f"原始卡片: reps={new_card['reps']}, type={new_card['type']}")

updated = update_card(new_card, rating=0)  # Again

print(f"更新后: reps={updated['reps']}, type={updated['type']}")
print(f"预期: reps=0 (不应增加)")
print(f"结果: {'✅ 正确' if updated['reps'] == 0 else '❌ 错误'}")
print()

# 测试场景 2: 新卡片点击 Good
print("=" * 50)
print("测试 2: 新卡片 (type='new') 点击 Good (rating=2)")
print("=" * 50)

new_card2 = {
    'id': 2,
    'type': 'new',
    'ease': 2.5,
    'interval': None,
    'reps': 0,
    'lapses': 0,
    'due': 1704067200
}

print(f"原始卡片: reps={new_card2['reps']}, type={new_card2['type']}")

updated2 = update_card(new_card2, rating=2)  # Good

print(f"更新后: reps={updated2['reps']}, type={updated2['type']}")
print(f"预期: reps=1 (应该增加)")
print(f"结果: {'✅ 正确' if updated2['reps'] == 1 else '❌ 错误'}")
print()

# 测试场景 3: 复习卡片点击 Again
print("=" * 50)
print("测试 3: 复习卡片 (type='review') 点击 Again (rating=0)")
print("=" * 50)

review_card = {
    'id': 3,
    'type': 'review',
    'ease': 2.5,
    'interval': 5.0,
    'reps': 3,
    'lapses': 0,
    'due': 1704067200
}

print(f"原始卡片: reps={review_card['reps']}, lapses={review_card['lapses']}, type={review_card['type']}")

updated3 = update_card(review_card, rating=0)  # Again

print(f"更新后: reps={updated3['reps']}, lapses={updated3['lapses']}, type={updated3['type']}")
print(f"预期: reps=3 (不应增加), lapses=1 (应该增加)")
print(f"结果: {'✅ 正确' if updated3['reps'] == 3 and updated3['lapses'] == 1 else '❌ 错误'}")
print()

# 测试场景 4: 复习卡片点击 Good
print("=" * 50)
print("测试 4: 复习卡片 (type='review') 点击 Good (rating=2)")
print("=" * 50)

review_card2 = {
    'id': 4,
    'type': 'review',
    'ease': 2.5,
    'interval': 5.0,
    'reps': 3,
    'lapses': 0,
    'due': 1704067200
}

print(f"原始卡片: reps={review_card2['reps']}, type={review_card2['type']}")

updated4 = update_card(review_card2, rating=2)  # Good

print(f"更新后: reps={updated4['reps']}, type={updated4['type']}")
print(f"预期: reps=4 (应该增加)")
print(f"结果: {'✅ 正确' if updated4['reps'] == 4 else '❌ 错误'}")
