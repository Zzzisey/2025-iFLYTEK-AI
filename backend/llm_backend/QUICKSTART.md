# 求职工作簿 API 快速启动指南

## 🚀 快速开始

### 1. 环境准备

确保你已经安装了以下软件：
- Python 3.8+
- MySQL 数据库
- Redis（可选）

### 2. 安装依赖

```bash
cd backend/llm_backend
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件：

```bash
# 复制示例配置
cp .env.example .env
```

编辑 `.env` 文件，配置你的数据库连接信息：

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
```

### 4. 启动服务器

```bash
# 方式1：使用启动脚本
python start_server.py

# 方式2：使用uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 验证服务

访问以下地址验证服务是否正常：

- 🌐 服务器地址: http://localhost:8000
- 📚 API文档: http://localhost:8000/docs
- 🔍 健康检查: http://localhost:8000/health

### 6. 运行测试

```bash
python test_api.py
```

## 🔧 前端集成

### 1. 配置前端环境变量

在 `frontend/job-management-system/` 目录下创建 `.env.local` 文件：

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 2. 启动前端

```bash
cd frontend/job-management-system
npm install
npm run dev
```

## 📋 API 端点

### 认证相关

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/auth/register` | 用户注册 |
| POST | `/api/v1/auth/login` | 用户登录 |
| GET | `/api/v1/auth/me` | 获取当前用户信息 |
| POST | `/api/v1/auth/logout` | 用户登出 |

### 示例请求

#### 注册用户
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "phone": "13800138000",
    "password": "password123",
    "confirm_password": "password123"
  }'
```

#### 用户登录
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

## 🛠️ 开发工具

### 数据库管理

如果你使用MySQL，可以使用以下命令创建数据库：

```sql
CREATE DATABASE job_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 日志查看

服务器日志会显示在控制台中，包括：
- 请求日志
- 错误信息
- 数据库连接状态

## 🔒 安全注意事项

1. **生产环境配置**：
   - 修改 `SECRET_KEY` 为强密码
   - 配置 HTTPS
   - 限制 CORS 域名

2. **数据库安全**：
   - 使用强密码
   - 限制数据库访问权限
   - 定期备份

3. **API 安全**：
   - 启用请求频率限制
   - 验证输入数据
   - 记录安全事件

## 🐛 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查数据库服务是否启动
   - 验证连接参数是否正确
   - 确认数据库用户权限

2. **端口被占用**
   - 修改端口号：`uvicorn app.main:app --port 8001`
   - 或者停止占用端口的进程

3. **依赖安装失败**
   - 升级 pip：`pip install --upgrade pip`
   - 使用虚拟环境
   - 检查Python版本兼容性

### 获取帮助

如果遇到问题，可以：
1. 查看控制台错误信息
2. 检查日志文件
3. 访问 API 文档页面
4. 运行测试脚本验证功能

## 📞 支持

如有问题，请检查：
- 服务器是否正常启动
- 数据库连接是否正常
- 环境变量是否正确配置
- 网络连接是否正常 