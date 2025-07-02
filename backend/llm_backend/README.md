# 求职工作簿 API

这是一个基于FastAPI的用户认证系统，提供注册、登录等功能。

## 功能特性

- 用户注册
- 用户登录
- JWT令牌认证
- 密码加密存储
- 用户信息查询

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 环境配置

创建 `.env` 文件并配置以下环境变量：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=job_management

# JWT配置
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis配置（可选）
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
```

### 3. 启动服务

```bash
python run.py
```

或者使用uvicorn：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## API 端点

### 认证相关

#### 用户注册
- **POST** `/api/v1/auth/register`
- **请求体**:
```json
{
  "username": "用户名",
  "email": "user@example.com",
  "phone": "13800138000",
  "password": "密码",
  "confirm_password": "确认密码"
}
```

#### 用户登录
- **POST** `/api/v1/auth/login`
- **请求体**:
```json
{
  "email": "user@example.com",
  "password": "密码"
}
```

#### 获取当前用户信息
- **GET** `/api/v1/auth/me`
- **需要认证**: Bearer Token

#### 用户登出
- **POST** `/api/v1/auth/logout`

### 其他端点

- **GET** `/` - 根路径
- **GET** `/health` - 健康检查
- **GET** `/docs` - API文档（Swagger UI）

## 前端集成

### 登录请求示例

```javascript
const loginResponse = await fetch('/api/v1/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'password'
  })
});

const data = await loginResponse.json();
// 保存token
localStorage.setItem('token', data.access_token);
```

### 注册请求示例

```javascript
const registerResponse = await fetch('/api/v1/auth/register', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: '用户名',
    email: 'user@example.com',
    phone: '13800138000',
    password: 'password',
    confirm_password: 'password'
  })
});

const data = await registerResponse.json();
```

### 带认证的请求示例

```javascript
const response = await fetch('/api/v1/auth/me', {
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('token')}`
  }
});
```

## 数据库模型

### User 表结构

- `id`: 主键
- `username`: 用户名（唯一）
- `email`: 邮箱（唯一）
- `phone`: 手机号
- `password_hash`: 密码哈希
- `created_at`: 创建时间
- `updated_at`: 更新时间
- `status`: 用户状态（active/inactive/deleted）

## 安全特性

- 密码使用bcrypt加密存储
- JWT令牌用于身份验证
- 邮箱和用户名唯一性验证
- 用户状态管理

## 错误处理

API会返回标准的HTTP状态码和错误信息：

- `400`: 请求参数错误
- `401`: 认证失败
- `500`: 服务器内部错误

错误响应格式：
```json
{
  "detail": "错误信息"
}
``` 