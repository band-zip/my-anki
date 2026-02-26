#!/usr/bin/env python3
"""
Playwright 测试脚本：测试复习流程

测试流程：
1. 启动 FastAPI 服务
2. 创建测试牌组和卡片（通过 API）
3. 访问 /review.html
4. 完成一次 'Good' 评级
5. 验证卡片状态已更新（通过 API 查询）
"""

import json
import requests
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

BASE_URL = "http://127.0.0.1:8000"
API_BASE = f"{BASE_URL}/api"


def create_test_deck():
    """创建测试牌组"""
    response = requests.post(
        f"{API_BASE}/decks",
        json={
            "name": "测试牌组",
            "description": "用于测试的牌组"
        }
    )
    response.raise_for_status()
    deck = response.json()
    print(f"✅ 创建牌组: {deck['name']} (ID: {deck['id']})")
    return deck


def create_test_card(deck_id: int):
    """创建测试卡片"""
    response = requests.post(
        f"{API_BASE}/cards",
        json={
            "deck_id": deck_id,
            "front": "测试问题：什么是 Python？",
            "back": "测试答案：Python 是一种编程语言"
        }
    )
    response.raise_for_status()
    card = response.json()
    print(f"✅ 创建卡片: {card['front']} (ID: {card['id']})")
    return card


def get_card_by_id(card_id: int):
    """通过卡片 ID 获取卡片详情（通过牌组 API）"""
    # 先获取所有牌组
    decks_response = requests.get(f"{API_BASE}/decks")
    decks_response.raise_for_status()
    decks = decks_response.json()
    
    # 遍历牌组查找卡片
    for deck in decks:
        cards_response = requests.get(f"{API_BASE}/decks/{deck['id']}/cards")
        cards_response.raise_for_status()
        cards = cards_response.json()
        
        for card in cards:
            if card['id'] == card_id:
                return card
    
    return None


def find_card_in_review_list(card_id: int):
    """在待复习卡片列表中查找指定卡片"""
    review_cards = get_review_cards()
    for card in review_cards:
        if card['id'] == card_id:
            return card
    return None


def get_review_cards():
    """获取待复习卡片列表"""
    response = requests.get(f"{API_BASE}/review/cards")
    response.raise_for_status()
    return response.json()


def test_review_flow():
    """测试复习流程"""
    print("=" * 60)
    print("开始测试复习流程")
    print("=" * 60)
    
    # ==================== 步骤 1: 创建测试数据 ====================
    print("\n📝 步骤 1: 创建测试牌组和卡片")
    
    deck = create_test_deck()
    card = create_test_card(deck['id'])
    
    # 记录初始状态
    import time
    time.sleep(0.5)  # 等待数据库更新
    
    initial_card = get_card_by_id(card['id'])
    if initial_card:
        print(f"   初始状态: type={initial_card.get('type')}, reps={initial_card.get('reps')}, "
              f"ease={initial_card.get('ease')}, interval={initial_card.get('interval')}")
    else:
        # 如果通过牌组 API 找不到，尝试从待复习列表获取
        initial_card = find_card_in_review_list(card['id'])
        if initial_card:
            print(f"   初始状态（从待复习列表）: type={initial_card.get('type')}, "
                  f"reps={initial_card.get('reps')}, ease={initial_card.get('ease')}, "
                  f"interval={initial_card.get('interval')}")
        else:
            # 使用创建时返回的卡片数据作为初始状态
            initial_card = card
            print(f"   初始状态（使用创建时的数据）: type={initial_card.get('type')}, "
                  f"reps={initial_card.get('reps')}, ease={initial_card.get('ease')}, "
                  f"interval={initial_card.get('interval')}")
    
    # ==================== 步骤 2: 使用 Playwright 测试前端 ====================
    print("\n🌐 步骤 2: 访问复习页面并完成评级")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        try:
            # 访问复习页面
            print(f"   访问 {BASE_URL}/review.html")
            page.goto(f"{BASE_URL}/review.html")
            page.wait_for_load_state('networkidle')
            
            # 等待卡片加载
            print("   等待卡片加载...")
            page.wait_for_selector('#card-front', timeout=5000)
            
            # 验证卡片正面内容
            card_front_text = page.locator('#card-front').text_content()
            print(f"   卡片正面: {card_front_text}")
            
            # 验证显示答案按钮存在
            show_answer_btn = page.locator('#show-answer-btn')
            expect(show_answer_btn).to_be_visible()
            print("   ✅ 显示答案按钮可见")
            
            # 点击显示答案
            print("   点击'显示答案'按钮...")
            show_answer_btn.click()
            
            # 等待答案显示
            page.wait_for_selector('#card-back:not(.hidden)', timeout=2000)
            
            # 验证卡片背面内容
            card_back_text = page.locator('#card-back').text_content()
            print(f"   卡片背面: {card_back_text}")
            
            # 验证评级按钮显示
            rating_buttons = page.locator('#rating-buttons:not(.hidden)')
            expect(rating_buttons).to_be_visible()
            print("   ✅ 评级按钮已显示")
            
            # 点击"良好"按钮（rating=2）
            print("   点击'良好'按钮（Good, rating=2）...")
            good_button = page.locator('button[data-rating="2"]')
            expect(good_button).to_be_visible()
            good_button.click()
            
            # 等待 API 请求完成
            print("   等待评分完成...")
            page.wait_for_timeout(1000)  # 等待 API 请求完成
            
            print("   ✅ 评分完成")
            
        except Exception as e:
            print(f"   ❌ 前端测试失败: {e}")
            # 截图以便调试
            page.screenshot(path='test_failure.png', full_page=True)
            print("   已保存截图: test_failure.png")
            raise
        
        finally:
            browser.close()
    
    # ==================== 步骤 3: 验证卡片状态更新 ====================
    print("\n✅ 步骤 3: 验证卡片状态已更新")
    
    # 等待一下确保数据库已更新
    time.sleep(0.5)
    
    # 获取更新后的卡片（优先从待复习列表获取，因为可能还在列表中）
    updated_card = find_card_in_review_list(card['id'])
    
    if not updated_card:
        # 如果不在待复习列表中，从牌组 API 获取
        updated_card = get_card_by_id(card['id'])
    
    if not updated_card:
        raise AssertionError("无法获取更新后的卡片")
    
    print(f"   更新后状态:")
    print(f"     - type: {initial_card.get('type')} → {updated_card.get('type')}")
    print(f"     - reps: {initial_card.get('reps')} → {updated_card.get('reps')}")
    print(f"     - ease: {initial_card.get('ease')} → {updated_card.get('ease')}")
    print(f"     - interval: {initial_card.get('interval')} → {updated_card.get('interval')}")
    print(f"     - due: {updated_card.get('due')}")
    
    # 验证状态更新
    assert updated_card.get('reps') > initial_card.get('reps', 0), \
        f"reps 应该增加，但 {updated_card.get('reps')} <= {initial_card.get('reps', 0)}"
    
    assert updated_card.get('type') in ['learning', 'review'], \
        f"type 应该是 'learning' 或 'review'，但得到 {updated_card.get('type')}"
    
    assert updated_card.get('due') is not None, \
        "due 应该已设置"
    
    print("\n✅ 所有验证通过！")
    print("=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_review_flow()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
