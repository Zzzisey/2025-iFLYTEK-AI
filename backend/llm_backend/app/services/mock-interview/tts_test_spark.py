import websocket
import base64
import hashlib
import hmac
import json
import time
import ssl
import threading
import urllib.parse
from datetime import datetime
import pygame

# ==== 用户配置 ====
APPID = "9e5a9b8b"
APIKey = "a3d782ad8d3b84b609505c0caf73c767"
APISecret = "MzAyMzU3MmM3YTQ3NDkwNDQ2N2M4MDVh"
URL = "wss://cbm01.cn-huabei-1.xf-yun.com/v1/private/mcd9m97e6"
OUTPUT_FILE = "tts_output.mp3"
VOICE_NAME = "xiaoyun"  # 可选：xiaoyun, xiaoyan, etc

# === 签名生成工具 ===
def create_url():
    host = urllib.parse.urlparse(URL).netloc
    path = urllib.parse.urlparse(URL).path
    now = datetime.utcnow()
    date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
    signature_origin = f"host: {host}\ndate: {date}\nGET {path} HTTP/1.1"
    signature_sha = hmac.new(APISecret.encode(), signature_origin.encode(), hashlib.sha256).digest()
    signature = base64.b64encode(signature_sha).decode()
    authorization_origin = f'api_key="{APIKey}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
    authorization = base64.b64encode(authorization_origin.encode()).decode()
    v = {
        "authorization": authorization,
        "date": date,
        "host": host
    }
    url = URL + '?' + urllib.parse.urlencode(v)
    return url

# === TTS 执行类 ===
class WsParam:
    def __init__(self, text):
        self.url = create_url()
        self.text = text

class XFTTSClient:
    def __init__(self, text):
        self.ws_param = WsParam(text)
        self.audio_data = b""
        self.ws = None

    def on_message(self, ws, message):
        data = json.loads(message)
        if data['code'] != 0:
            print(f"❌ 错误: {data['message']} (code {data['code']})")
            return
        audio = base64.b64decode(data['data']['audio'])
        self.audio_data += audio
        if data["data"]["status"] == 2:  # 结束
            with open(OUTPUT_FILE, "wb") as f:
                f.write(self.audio_data)
            print("✅ 音频已保存为:", OUTPUT_FILE)
            self.play_audio(OUTPUT_FILE)
            ws.close()

    def on_error(self, ws, error):
        print("❌ WebSocket 错误:", error)

    def on_close(self, ws, code, msg):
        print("🔌 连接关闭")

    def on_open(self, ws):
        req = {
            "common": {"app_id": APPID},
            "business": {
                "aue": "lame",
                "sfl": 1,
                "tte": "utf8",
                "ent": "intp65",
                "vcn": VOICE_NAME,
                "pitch": 50,
                "speed": 50,
                "volume": 50
            },
            "data": {
                "status": 2,
                "text": base64.b64encode(self.ws_param.text.encode()).decode()
            }
        }
        ws.send(json.dumps(req))

    def run(self):
        self.ws = websocket.WebSocketApp(
            self.ws_param.url,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close,
            on_open=self.on_open
        )
        self.ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})

    def play_audio(self, path):
        pygame.mixer.init()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.quit()

# === 入口 ===
if __name__ == "__main__":
    while True:
        text = input("\n请输入要朗读的文字（输入 q 退出）：\n> ")
        if text.lower().strip() == "q":
            break
        client = XFTTSClient(text)
        client.run()
