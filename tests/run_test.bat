@echo off
REM 运行复习流程测试脚本（Windows 版本）
REM 使用 with_server.py 启动 FastAPI 服务并运行测试

set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%..
cd /d "%PROJECT_ROOT%"

REM 使用 with_server.py 启动 FastAPI 服务并运行测试
python .claude\skills\webapp-testing\scripts\with_server.py --server "cd backend && python main.py" --port 8000 -- python tests\test_review_flow.py
