# 测试说明

## 测试脚本

`test_review_flow.py` - Playwright 测试脚本，测试复习流程的完整功能。

## 测试覆盖

1. ✅ 启动 FastAPI 服务（通过 `with_server.py`）
2. ✅ 创建测试牌组和卡片（通过 API）
3. ✅ 访问 `/review.html` 复习页面
4. ✅ 完成一次 'Good' 评级（点击"良好"按钮）
5. ✅ 验证卡片状态已更新（通过 API 查询）

## 前置要求

1. 安装 Python 依赖：
   ```bash
   pip install -r requirements.txt
   pip install playwright requests
   ```

2. 安装 Playwright 浏览器：
   ```bash
   playwright install chromium
   ```

## 运行测试

### Windows

```bash
tests\run_test.bat
```

### Linux/macOS

```bash
chmod +x tests/run_test.sh
tests/run_test.sh
```

### 手动运行

如果需要手动运行（服务器已启动的情况下）：

```bash
python tests/test_review_flow.py
```

## 测试流程说明

1. **创建测试数据**：通过 API 创建测试牌组和卡片
2. **前端测试**：使用 Playwright 访问复习页面，完成一次评级
3. **验证状态**：通过 API 查询验证卡片状态已正确更新

## 测试输出

测试会输出详细的步骤信息：
- ✅ 创建牌组和卡片
- ✅ 访问复习页面
- ✅ 完成评级操作
- ✅ 验证状态更新

如果测试失败，会保存截图到 `test_failure.png` 以便调试。
