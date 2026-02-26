#!/bin/bash
# 运行复习流程测试脚本
# 使用 with_server.py 启动 FastAPI 服务并运行测试

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_DIR="$PROJECT_ROOT/.claude/skills/webapp-testing"

# 切换到项目根目录
cd "$PROJECT_ROOT"

# 使用 with_server.py 启动 FastAPI 服务并运行测试
python "$SKILLS_DIR/scripts/with_server.py" \
  --server "cd backend && python main.py" \
  --port 8000 \
  -- python tests/test_review_flow.py
