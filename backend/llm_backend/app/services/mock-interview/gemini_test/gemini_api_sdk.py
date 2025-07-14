import google.generativeai as genai

# 配置你的 API Key
genai.configure(api_key="AIzaSyCWDevA5uv0XeLKePYYOTd9r-_CWxBukgo")

# 获取模型列表
models = genai.list_models()

# 打印模型名称和是否支持聊天
for model in models:
    print(f"模型ID: {model.name}")
    print(f"  支持聊天: {'chat' in model.supported_generation_methods}")
    print(f"  支持生成: {'generateContent' in model.supported_generation_methods}")
    print(f"  描述: {model.description}")
    print("="*50)
