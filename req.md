# 待办事项应用（TodoList）技术架构文档

## 1. 原始需求（摘录）

- **页面**：标题 + 新任务表单（输入框/添加按钮）+ 待办列表
- **样式**：现代简洁；主体居中；最大宽度 800px；输入框/按钮美观；列表项有间距；hover 有反馈
- **功能**：新增；标记完成（加 `completed` 类划线）；删除；筛选（全部/未完成/已完成）；清除已完成；清除全部
- **技术栈约束**：前端 React；后端 FastAPI；数据库 SQLite
- **目录**：`backend/`、`front/`

## 2. 目标与范围

实现一个**单用户**待办事项应用，数据持久化到 SQLite，通过 FastAPI 提供 REST API，React 实现 UI 与交互。本文档定义可落地的技术架构、数据库 SQL、以及 API 接口说明。

## 3. 总体架构

### 3.1 架构风格

- **前后端分离**：React（UI/交互）⇄ FastAPI（业务/API）⇄ SQLite（持久化）
- **通信**：HTTP + JSON
- **接口前缀**：`/api`

### 3.2 关键设计点

- **完成状态**：后端以 `0/1` 存储；对外可返回 boolean（推荐），前端渲染时用 `completed` 类控制划线
- **筛选**：支持后端筛选（更一致）或前端本地筛选（二选一；推荐后端筛选）
- **批量清理**：提供“清除已完成”“清除全部”两个批量删除语义

## 4. 项目结构（推荐）

```text
.
├─ backend/
│  ├─ app/
│  │  ├─ main.py              # FastAPI 入口（挂载路由/CORS）
│  │  ├─ db.py                # SQLite 连接与初始化
│  │  ├─ models.py            # Pydantic：请求/响应模型
│  │  ├─ repo.py              # 数据访问（SQL CRUD）
│  │  └─ routers/
│  │     └─ todos.py          # /api/todos 路由
│  └─ requirements.txt
└─ front/
   ├─ src/
   │  ├─ api/                 # fetch/axios 封装
   │  ├─ components/
   │  ├─ App.tsx
   │  └─ styles.css
   └─ package.json
```

## 5. 技术要求（实现层面）

### 5.1 前端（React）

- 表单提交新增 todo，成功后清空输入框
- 列表项包含“完成”“删除”按钮
- 完成后为该列表项根元素增加 `completed` class
- 底部筛选：`all / active / completed`
- 批量按钮：“清除已完成”“清除全部”
- UI：容器 `max-width: 800px; margin: 0 auto;`，按钮/列表 hover 反馈

### 5.2 后端（FastAPI）

- REST API：列表/新增/更新完成状态/删除/批量清除
- 校验：`title` 不可为空（trim 后），建议限制长度（如 200）
- CORS：开发环境放行前端 dev server 源（如 `http://localhost:5173` / `http://localhost:3000`）

### 5.3 数据库（SQLite）

- 单表满足需求
- 常用查询：按 `completed` 过滤 + 创建时间排序，建议建组合索引

## 6. 数据库设计（SQL）

### 6.1 建表与索引

```sql
-- todos 表：存储待办事项
CREATE TABLE IF NOT EXISTS todos (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  title      TEXT    NOT NULL CHECK (length(trim(title)) > 0 AND length(title) <= 200),
  completed  INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
  created_at TEXT    NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- 按完成状态过滤 + 创建时间排序
CREATE INDEX IF NOT EXISTS idx_todos_completed_created_at
ON todos (completed, created_at DESC);
```

### 6.2 说明

- `completed` 使用 `0/1`
- `title` 使用 `CHECK` 约束，避免空与超长
- 时间字段用 SQLite `datetime('now')` 生成

## 7. API 接口说明

### 7.1 通用约定

- **Base path**：`/api`
- **Content-Type**：`application/json`
- **排序**：默认 `created_at desc, id desc`
- **错误码**
  - `400`：参数不合法（如 title 为空）
  - `404`：id 不存在
  - `500`：服务端错误

### 7.2 数据结构

#### Todo（响应）

```json
{
  "id": 1,
  "title": "Buy milk",
  "completed": false,
  "createdAt": "2026-02-06T12:34:56Z",
  "updatedAt": "2026-02-06T12:34:56Z"
}
```

#### 列表响应

```json
{
  "items": [ /* Todo[] */ ]
}
```

### 7.3 接口明细

#### 1) 获取任务列表（可筛选）

- **GET** `/api/todos`
- **Query**
  - `filter`: `all | active | completed`（默认 `all`）
- **200 Response**

```json
{ "items": [{ "id": 1, "title": "Buy milk", "completed": false, "createdAt": "...", "updatedAt": "..." }] }
```

#### 2) 新增任务

- **POST** `/api/todos`
- **Body**

```json
{ "title": "New task" }
```

- **201 Response**

```json
{ "id": 2, "title": "New task", "completed": false, "createdAt": "...", "updatedAt": "..." }
```

#### 3) 更新任务（完成/未完成）

- **PATCH** `/api/todos/{id}`
- **Body**

```json
{ "completed": true }
```

- **200 Response**

```json
{ "id": 2, "title": "New task", "completed": true, "createdAt": "...", "updatedAt": "..." }
```

> 需求只要求“完成”一次即可；实现上也可支持反向切换（增强体验）。

#### 4) 删除单个任务

- **DELETE** `/api/todos/{id}`
- **204 Response**：无 body

#### 5) 清除已完成 / 清除全部（批量删除）

- **DELETE** `/api/todos`
- **Query**
  - `mode=completed`：清除已完成
  - `mode=all`：清除全部
- **200 Response**

```json
{ "deleted": 3 }
```

## 8. 前端样式规范（落地要点）

- **容器**：居中、最大宽度 800px、上下留白
- **输入框**：圆角、边框、focus 阴影/边框高亮
- **按钮**：主按钮（添加）、次按钮（完成/删除/清除），hover/active 变化（颜色/阴影/位移）
- **列表项**：卡片感（背景、圆角、间距、轻阴影），hover 强调
- **完成态**：`.completed { text-decoration: line-through; opacity: 0.6; }`

## 9. 验收清单

- [ ] 新增：点击添加创建任务并清空输入框
- [ ] 完成：点击完成后该项应用 `completed` 样式（划线）
- [ ] 删除：点击删除后该项移除
- [ ] 筛选：全部/未完成/已完成显示正确
- [ ] 清除已完成：仅删除已完成项
- [ ] 清除全部：删除全部项