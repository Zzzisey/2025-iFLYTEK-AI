import sys
import os
from pathlib import Path
# 将 backend/llm_backend 添加到 Python 路径中
# 这样就能够使用 'app' 模块的绝对路径
llm_backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if llm_backend_path not in sys.path:
    sys.path.insert(0, llm_backend_path)

# 使用绝对路径导入
from app.services.mock_interview.spark_service import SparkSTTService
from dotenv import load_dotenv

# 显式指定 .env 文件的路径
dotenv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '.env'))
load_dotenv(dotenv_path=dotenv_path)

audio_path = Path("E:/project/must-find-job/tts_output.mp3")
if not audio_path.exists():
    raise FileNotFoundError(f"音频文件不存在: {audio_path}")
stt_service = SparkSTTService(
            app_id=os.getenv("APP_ID"),
            api_key=os.getenv("API_KEY"),
            api_secret=os.getenv("API_SECRET"),
            audio_file=audio_path
        )
user_text = stt_service.get_text()

if user_text:
    print(f"识别成功: {user_text}")
else:
    print("语音识别失败！未能获取识别文本。")
