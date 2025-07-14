# Gemini API 测试文件夹

这个文件夹包含了用于测试Google Gemini API的各种脚本。

## 📁 文件结构

```
gemini_test/
├── simple_gemini_test.py    # 简单API测试脚本
├── test_gemini_official.py  # 官方API测试脚本
├── chat_with_gemini.py      # 交互式对话脚本
├── requirements.txt         # 依赖文件
└── README.md               # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install google-genai==0.3.0
```

### 2. 运行简单测试

```bash
python simple_gemini_test.py
```

这个脚本会测试：
- 基本对话功能
- 中文对话
- 编程问题回答
- 可用模型列表

### 3. 运行交互式对话

```bash
python chat_with_gemini.py
```

这个脚本允许您与Gemini进行实时对话。

## 🔑 API密钥

所有脚本都已配置了您的API密钥：
```
AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo
```

## 📝 使用说明

### 基本测试
```bash
python simple_gemini_test.py
```

### 交互式对话
```bash
python chat_with_gemini.py
```

在交互式对话中：
- 输入 `quit` 或 `exit` 退出
- 输入 `clear` 清空对话历史
- 直接输入问题与Gemini对话

## 🤖 可用模型

脚本中使用的模型：
- `gemini-2.0-flash-exp` - 最新快速模型

## 🛠️ 故障排除

### 常见问题

1. **ImportError: No module named 'google'**
   ```bash
   pip install google-genai==0.3.0
   ```

2. **API密钥错误**
   - 检查API密钥是否正确
   - 确认API密钥未过期

3. **网络连接问题**
   - 确保网络连接正常
   - 检查防火墙设置

## 📊 测试结果

运行测试后，您应该看到类似以下的输出：

```
🚀 简单Gemini API测试
========================================
✅ 客户端创建成功

📝 测试1: 基本对话
✅ 响应: AI works by processing data through algorithms...

📝 测试2: 中文对话
✅ 响应: 人工智能是一种模拟人类智能的技术...

📝 测试3: 编程问题
✅ 响应: def factorial(n):...

🎉 所有测试通过！
```

## 🎯 下一步

测试成功后，您可以：
1. 将Gemini API集成到您的主项目中
2. 使用我们之前创建的 `llm_wrapper.py` 进行统一管理
3. 开始开发基于Gemini的应用

---

**注意**：请确保您的API密钥安全，不要将其提交到公共代码仓库中。 