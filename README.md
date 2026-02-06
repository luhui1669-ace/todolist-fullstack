# TodoList Fullstack

本仓库包含一个待办事项应用的**前后端**：

- **前端**：React（Vite）
- **后端**：FastAPI + SQLite

目录：

- `backend/`：FastAPI 后端服务（已实现 + 含测试）
- `front/`：React 前端（已实现页面与功能，并按接口规范接入后端）

---

## 后端：开发与运行

### 1) 环境准备

确保本机可用 `python3` 与 `pip3`。

在仓库根目录执行：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) 启动服务

默认会在 `backend/` 当前目录创建 `todos.db`。

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

健康检查：

- `GET /health` -> `{"ok": true}`

### 3) 指定数据库文件路径（可选）

通过环境变量 `TODO_DB_PATH` 指定 SQLite 文件路径：

```bash
export TODO_DB_PATH="/tmp/todos.db"
uvicorn app.main:app --reload --port 8000
```

---

## API 速查

Base path：`/api`

### 获取列表（筛选）

- `GET /api/todos?filter=all|active|completed`

### 新增任务

- `POST /api/todos`

Body:

```json
{ "title": "New task" }
```

### 更新完成状态

- `PATCH /api/todos/{id}`

Body:

```json
{ "completed": true }
```

### 删除单个

- `DELETE /api/todos/{id}` -> `204`

### 清除已完成 / 清除全部

- `DELETE /api/todos?mode=completed` -> `{ "deleted": n }`
- `DELETE /api/todos?mode=all` -> `{ "deleted": n }`

---

## 后端测试

```bash
cd backend
source .venv/bin/activate
python3 -m pytest -q
```

测试会为每个用例创建临时 SQLite 数据库，不会污染你的本地 `todos.db`。

---

## 前端：开发与运行

### 1) 安装依赖

```bash
cd front
npm install
```

### 2) 启动开发服务器

前端默认使用 Vite 开发代理，将 `/api` 转发到 `http://localhost:8000`（因此建议先启动后端）。

```bash
cd front
npm run dev
```

打开终端提示的本地地址即可访问页面。

### 3) 可选：指定后端地址（不走代理）

如果你希望前端直接请求后端（例如部署后），可设置环境变量：

```bash
cd front
export VITE_API_BASE_URL="http://localhost:8000"
npm run dev
```

---

## 一键启动（开发建议顺序）

开两个终端：

1) 启动后端

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

2) 启动前端

```bash
cd front
npm run dev
```

