# must-find-job 项目运行指南

---

## 目录结构简述

- `backend/llm_backend/` —— 后端服务
- `frontend/job-management-system/` —— 前端

---

## 一、后端服务

### 1. 依赖安装

进入后端目录，安装依赖：

```bash
cd backend/llm_backend
pip install -r requirements.txt
```

> 推荐使用 Python 3.9+，建议使用虚拟环境。

### 2. 数据库配置

后端默认使用 **MySQL** 数据库，支持异步连接。你需要准备好 MySQL 服务，并创建数据库（默认名为 `find_job`）。

#### 数据库环境变量（可在项目根目录新建 `.env` 文件中配置）：

- `DB_HOST`：数据库主机（默认 `localhost`）
- `DB_PORT`：端口（默认 `3306`）
- `DB_USER`：用户名（默认 `root`）
- `DB_PASSWORD`：密码
- `DB_NAME`：数据库名

> 其它可选环境变量：Neo4j、Redis、JWT 等，详见 `backend/llm_backend/app/core/config.py`。

**示例 `.env.example` 文件内容：**

```
API_SECRET=xx
API_KEY=xx
APP_ID=xx
MODEL_NAME=xx

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=1234
DB_NAME=find_job

# 可选：Neo4j
NEO4J_URL=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
NEO4J_DATABASE=neo4j

# 可选：Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
```

### 3. 数据库初始化

首次启动服务时，会自动创建所有表（见 `main.py` 的 `lifespan` 逻辑），无需手动迁移。

### 4. 启动后端服务

```bash
python backend/llm_backend/run.py

```

- 默认 API 地址：http://localhost:8000
- 健康检查接口：http://localhost:8000/health
- 接口文档：http://localhost:8000/docs

---

## 二、前端服务

### 1. 依赖安装

```bash
cd frontend/job-management-system
pnpm install

```

### 2. 启动开发服务器

```bash
pnpm dev
```

- 默认访问地址：http://localhost:3000

---

## 系统架构介绍

### 总体架构

本项目采用前后端分离架构：
- **前端**：基于 Next.js + React 实现，负责页面渲染、用户交互、API 调用。
- **后端**：基于 FastAPI 实现，负责业务逻辑、数据处理、用户认证、与数据库交互。
- **数据库**：主要使用 MySQL，支持 Neo4j（图数据库，可选）、Redis（缓存，可选）。

### 架构图（简要文字版）

```
[浏览器/前端] <--HTTP/REST API--> [FastAPI后端服务] <--SQL/驱动--> [MySQL数据库]
                                                    |--(可选)--> [Neo4j 图数据库]
                                                    |--(可选)--> [Redis 缓存]
```

### 主要技术栈
- **前端**：Next.js、React、Tailwind CSS、Radix UI、TypeScript
- **后端**：FastAPI、SQLAlchemy（异步）、Pydantic、Uvicorn、JWT、aiomysql
- **数据库**：MySQL（主）、Neo4j（可选）、Redis（可选）

### 主要模块说明

#### 后端
- `app/main.py`/`run.py`：后端服务入口，自动初始化数据库表。
- `app/api/`：API 路由与接口实现（如用户、企业、职位、会话等）。
- `app/models/`：ORM 数据模型定义。
- `app/core/`：配置、数据库连接、认证安全等核心功能。
- `app/services/`：业务逻辑服务层。
- `app/schemas/`：Pydantic 数据校验与序列化模型。

#### 前端
- `app/`：页面与布局（Next.js 路由）。
- `components/`：UI 组件库。
- `hooks/`：自定义 React Hooks。
- `types/`：TypeScript 类型定义。

### 数据流简述
1. 用户通过前端页面进行注册、登录、职位管理等操作。
2. 前端通过 HTTP 请求调用后端 API。
3. 后端进行身份校验、业务处理，与数据库交互，返回数据。
4. 前端渲染数据并与用户交互。



