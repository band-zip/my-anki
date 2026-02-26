# My Anki - 本地 Anki 替代品

一个仅限本机使用的 Web 应用,支持创建牌组、添加卡片,并通过浏览器访问。数据持久化到 SQLite 文件。

## 技术栈

- **前端**: 原生 HTML/CSS/JavaScript (无框架)
- **后端**: Python 3.8+ / FastAPI / Uvicorn
- **数据库**: SQLite (使用 Python 内置 sqlite3 模块)
- **运行模式**: 本地开发模式 (127.0.0.1:8000)

## 项目结构

```
my_anki/
├── backend/
│   ├── main.py          # FastAPI 应用入口
│   └── database.py      # SQLite 初始化与连接管理
├── frontend/
│   ├── index.html       # 主页面 (牌组+卡片管理)
│   └── static/
│       ├── style.css    # 样式文件
│       └── main.js      # 前端逻辑
├── requirements.txt     # Python 依赖
├── .gitignore          # Git 忽略规则
└── README.md           # 本文档
```

## 安装与运行

### 1. 安装依赖

```bash
cd my_anki
pip3 install -r requirements.txt
```

### 2. 启动服务

```bash
cd backend
python3 main.py
```

服务将在 **http://127.0.0.1:8000** 启动。

### 3. 访问应用

在浏览器中打开: **http://127.0.0.1:8000**

## 功能说明

### 牌组管理

- **创建牌组**: 点击"新建牌组"按钮,输入牌组名称和描述
- **查看牌组**: 主页面显示所有牌组及卡片数量
- **删除牌组**: 点击牌组卡片上的"删除"按钮 (会同时删除所有卡片)

### 卡片管理

- **进入牌组**: 点击牌组卡片进入卡片管理页面
- **创建卡片**: 点击"新建卡片"按钮,输入正面和背面内容
- **查看卡片**: 卡片以列表形式展示,正面和背面并排显示
- **删除卡片**: 点击卡片上的"删除"按钮
- **返回牌组**: 点击"返回牌组"按钮回到主页面

## 数据存储

数据库文件位置: `~/Documents/my_anki/my_anki.db`

该文件会在首次启动时自动创建,包含以下表结构:

### decks 表 (牌组)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键,自增 |
| name | TEXT | 牌组名称 (唯一) |
| description | TEXT | 牌组描述 |
| created_at | TIMESTAMP | 创建时间 |

### cards 表 (卡片)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键,自增 |
| deck_id | INTEGER | 所属牌组 ID (外键) |
| front | TEXT | 卡片正面内容 |
| back | TEXT | 卡片背面内容 |
| created_at | TIMESTAMP | 创建时间 |

## API 接口

### 牌组相关

- `GET /api/decks` - 获取所有牌组
- `POST /api/decks` - 创建新牌组
- `DELETE /api/decks/{deck_id}` - 删除牌组

### 卡片相关

- `GET /api/decks/{deck_id}/cards` - 获取指定牌组的所有卡片
- `POST /api/cards` - 创建新卡片
- `DELETE /api/cards/{card_id}` - 删除卡片

### 健康检查

- `GET /api/health` - 服务健康检查

## 安全约束

- **网络绑定**: 仅绑定到 127.0.0.1,禁止公网访问
- **用户系统**: 无用户认证,仅限单用户本地使用
- **数据隔离**: 数据存储在本地 SQLite 文件中

## 开发说明

### 启动开发服务器 (带热重载)

```bash
cd backend
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 数据库操作

所有数据库操作使用 Python 内置的 `sqlite3` 模块,无需额外 ORM。

### 前端开发

前端使用原生 JavaScript,无需构建工具。修改文件后刷新浏览器即可看到效果。

## 常见问题

### Q: 如何备份数据?

A: 直接复制 `~/Documents/my_anki/my_anki.db` 文件即可。

### Q: 如何重置数据库?

A: 删除 `~/Documents/my_anki/my_anki.db` 文件,重启服务即可自动创建新数据库。

### Q: 能否在其他设备访问?

A: 不可以。应用仅绑定到 127.0.0.1,只能在本机访问。这是出于安全考虑的设计。

### Q: 如何停止服务?

A: 在运行服务的终端按 `Ctrl+C` 即可停止。

## 许可证

本项目仅供学习和个人使用。

---

**祝你学习愉快!** 📚✨
