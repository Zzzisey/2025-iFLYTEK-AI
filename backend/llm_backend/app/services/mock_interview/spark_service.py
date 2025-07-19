# -*- coding:utf-8 -*-
import _thread as thread
import base64
import datetime
import hashlib
import hmac
import json
import ssl
import time
from time import mktime
from typing import List, Dict
from urllib.parse import urlencode
from wsgiref.handlers import format_date_time

import websocket
from app.services.mock_interview.spark_client import SparkClient

# --- 语言大模型服务 (LLM) ---
class SparkLLMService:
    def __init__(self, app_id, api_key, api_secret, domain, spark_url):
        self.client = SparkClient(app_id, api_key, api_secret)
        self.domain = domain
        self.spark_url = spark_url
        self.answer = ""
        self.question = None

    def _on_open(self, ws):
        data = self._gen_params()
        ws.send(json.dumps(data))

    def _on_message(self, ws, message):
        data = json.loads(message)
        code = data['header']['code']
        if code != 0:
            print(f'LLM请求错误: {code}, {data}')
            ws.close()
            return

        choices = data["payload"]["choices"]
        status = choices["status"]
        content = choices["text"][0]["content"]
        self.answer += content
        if status == 2:
            ws.close()

    def _gen_params(self):
        return {
            "header": {"app_id": self.client.app_id, "uid": "1234"},
            "parameter": {
                "chat": {
                    "domain": self.domain,
                    "temperature": 0.8,
                    "max_tokens": 2048,
                    "top_k": 5,
                    "auditing": "default"
                }
            },
            "payload": {"message": {"text": self.question}}
        }

    def get_response(self, question: List[Dict[str, str]]) -> str:
        self.answer = ""
        self.question = question
        self.client.run(self.spark_url, self._on_open, self._on_message)
        return self.answer

# --- 语音合成服务 (TTS) ---
class SparkTTSService:
    def __init__(self, app_id, api_key, api_secret, text, vcn="x4_lingfeizhe_oral"):
        self.client = SparkClient(app_id, api_key, api_secret)
        self.text = text
        self.vcn = vcn
        self.audio_data = b""

    def _on_open(self, ws):
        data = self._gen_params()
        ws.send(json.dumps(data))

    def _on_message(self, ws, message):
        try:
            message = json.loads(message)
            code = message["header"]["code"]
            if code != 0:
                print(f"TTS请求错误: {code}, {message}")
                ws.close()
                return

            if "payload" in message:
                audio = message["payload"]["audio"]['audio']
                self.audio_data += base64.b64decode(audio)
                status = message["payload"]['audio']["status"]
                if status == 2:
                    ws.close()
        except Exception as e:
            print(f"TTS消息处理异常: {e}")

    def _gen_params(self):
        text_b64 = base64.b64encode(self.text.encode('utf-8')).decode("UTF8")
        return {
            "header": {"app_id": self.client.app_id, "status": 2},
            "parameter": {
                "tts": {
                    "vcn": self.vcn,
                    "volume": 50,
                    "speed": 50,
                    "pitch": 50,
                    "audio": {
                        "encoding": "lame",
                        "sample_rate": 24000,
                        "channels": 1,
                        "bit_depth": 16,
                        "frame_size": 0
                    }
                }
            },
            "payload": {
                "text": {
                    "encoding": "utf8",
                    "compress": "raw",
                    "format": "plain",
                    "status": 2,
                    "text": text_b64
                }
            }
        }

    def get_audio(self) -> bytes:
        self.audio_data = b""
        tts_url = 'wss://cbm01.cn-huabei-1.xf-yun.com/v1/private/mcd9m97e6'
        self.client.run(tts_url, self._on_open, self._on_message)
        return self.audio_data

# --- 语音识别服务 (STT) ---
class SparkSTTService:
    """
    科大讯飞语音识别服务 (Speech to Text)。
    该服务通过WebSocket与讯飞服务器通信，将音频流实时转换为文本。
    """
    # 定义帧状态常量，用于标识音频数据流的不同阶段
    STATUS_FIRST_FRAME = 0      # 第一帧，包含业务参数
    STATUS_CONTINUE_FRAME = 1   # 中间帧，持续发送音频数据
    STATUS_LAST_FRAME = 2       # 最后一帧，表示音频发送完毕

    def __init__(self, app_id, api_key, api_secret, audio_file):
        """
        初始化语音识别服务。
        :param app_id: 应用ID (APPID)，在讯飞开放平台创建应用后获取。
        :param api_key: API密钥 (APIKey)，用于API身份验证。
        :param api_secret: API密钥Secret (APISecret)，用于签名生成。
        :param audio_file: 待识别的本地音频文件路径。
        """
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.audio_file = audio_file
        self.sentences = {}  # 用于按句子序号存储识别结果

        # iat (iFlytek Auto Transform) 语音听写服务的参数配置
        # domain: 指定模型领域，"iat"为通用领域，"slm"可能为特定或内部模型
        # language: 语言，"zh_cn"为中文普通话
        # accent: 口音，"mandarin"为普通话
        # dwa: 动态词汇，"wpgs"表示开启结果动态修正
        # result: 结果格式配置
        self.iat_params = {
            "domain": "slm", "language": "zh_cn", "accent": "mandarin", "dwa": "wpgs",
            "result": {"encoding": "utf8", "compress": "raw", "format": "plain"}
        }

    def _create_url(self):
        """
        创建WebSocket连接的URL。
        该URL包含了基于HMAC-SHA256的鉴权信息，确保请求的合法性。
        :return: 附带鉴权参数的WebSocket URL字符串。
        """
        # 讯飞语音识别WebSocket接口地址
        url = 'ws://iat.xf-yun.com/v1'
        
        # 1. 获取并格式化当前时间 (RFC1123格式)
        now = datetime.datetime.now()
        date = format_date_time(mktime(now.timetuple()))

        # 2. 构造用于签名的原始字符串
        signature_origin = "host: " + "iat.xf-yun.com" + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + "/v1 " + "HTTP/1.1"

        # 3. 使用HMAC-SHA256算法对原始字符串进行签名
        signature_sha = hmac.new(self.api_secret.encode('utf-8'), signature_origin.encode('utf-8'),
                                 digestmod=hashlib.sha256).digest()
        signature_sha_b64 = base64.b64encode(signature_sha).decode(encoding='utf-8')

        # 4. 构造HTTP授权头部字符串
        authorization_origin = "api_key=\"%s\", algorithm=\"%s\", headers=\"%s\", signature=\"%s\"" % (
            self.api_key, "hmac-sha256", "host date request-line", signature_sha_b64)
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')

        # 5. 将所有鉴权参数拼接到URL中
        v = {
            "authorization": authorization,
            "date": date,
            "host": "iat.xf-yun.com"
        }
        return url + '?' + urlencode(v)

    def _on_message(self, ws, message):
        """
        WebSocket消息回调函数，处理从服务器接收到的消息。
        :param ws: WebSocket实例。
        :param message: 服务器返回的JSON格式消息字符串。
        """
        try:
            # 解析JSON消息
            message_data = json.loads(message)
            code = message_data["header"]["code"]
            status = message_data["header"]["status"]

            # 检查请求是否成功
            if code != 0:
                print(f"STT请求错误：{code}, {message_data}")
                ws.close()
                return

            # 提取并处理识别结果
            payload = message_data.get("payload")
            if payload and "result" in payload:
                # 结果文本是Base64编码的，需要解码
                result_text_b64 = payload["result"]["text"]
                result_text_str = base64.b64decode(result_text_b64).decode('utf-8')
                result_data = json.loads(result_text_str)
                
                # 从结果中拼接句子
                sentence = ""
                for w in result_data.get('ws', []):  # 'ws'是词语列表
                    for cw in w.get('cw', []):   # 'cw'是候选词列表
                        sentence += cw.get('w', '') # 'w'是具体的词
                
                sn = result_data.get('sn', 1)

                # 检查是否为需要追加的标点
                is_punctuation_only = sentence and all(char in "。？！，、" for char in sentence)

                if is_punctuation_only:
                    self.sentences[sn] = self.sentences.get(sn, '') + sentence
                elif sentence: # 只有在句子不为空时才替换
                    self.sentences[sn] = sentence
            
            # 如果是最后一帧结果 (status=2)，则关闭WebSocket连接
            if status == 2:
                ws.close()
        except Exception as e:
            print(f"STT消息处理异常: {e}")

    def _on_error(self, ws, error):
        """WebSocket错误回调函数。"""
        print("### STT error:", error)

    def _on_close(self, ws, close_status_code, close_msg):
        """WebSocket关闭回调函数。"""
        pass  # 此处可以添加连接关闭后的清理逻辑

    def _on_open(self, ws):
        """WebSocket连接建立成功后的回调函数。"""
        # 连接建立后，开启一个新线程专门用于发送音频数据
        thread.start_new_thread(self._send_audio, (ws,))

    def _send_audio(self, ws):
        """
        从文件中读取音频数据，并分块发送到WebSocket服务器。
        :param ws: WebSocket实例。
        """
        frame_size = 1280  # 每帧音频数据的大小（字节），1280字节/帧
        intervel = 0.04    # 发送间隔（秒），模拟实时音频流，40ms
        status = self.STATUS_FIRST_FRAME  # 初始状态为第一帧

        try:
            with open(self.audio_file, 'rb') as f:
                while True:
                    # 读取一块音频数据
                    buf = f.read(frame_size)
                    
                    # 如果读取不到数据，说明文件已读完
                    if not buf:
                        status = self.STATUS_LAST_FRAME

                    # 将音频数据进行Base64编码
                    audio_b64 = str(base64.b64encode(buf), 'utf-8')
                    
                    # 根据帧状态构造不同的JSON数据包
                    if status == self.STATUS_FIRST_FRAME:
                        # 第一帧需要包含业务参数
                        d = {"header": {"status": 0, "app_id": self.app_id},
                             "parameter": {"iat": self.iat_params},
                             "payload": {"audio": {"audio": audio_b64, "sample_rate": 16000, "encoding": "raw"}}}
                        status = self.STATUS_CONTINUE_FRAME  # 更新状态为中间帧
                    elif status == self.STATUS_CONTINUE_FRAME:
                        # 中间帧只包含音频数据
                        d = {"header": {"status": 1, "app_id": self.app_id},
                             "parameter": {"iat": self.iat_params},
                             "payload": {"audio": {"audio": audio_b64, "sample_rate": 16000, "encoding": "raw"}}}
                    elif status == self.STATUS_LAST_FRAME:
                        # 最后一帧标记音频结束
                        d = {"header": {"status": 2, "app_id": self.app_id},
                             "parameter": {"iat": self.iat_params},
                             "payload": {"audio": {"audio": audio_b64, "sample_rate": 16000, "encoding": "raw"}}}
                    
                    # 发送数据
                    ws.send(json.dumps(d))
                    
                    # 如果是最后一帧，则结束发送
                    if status == self.STATUS_LAST_FRAME:
                        break
                    
                    # 等待一段时间再发送下一帧，以控制发送速率
                    time.sleep(intervel)
        except Exception as e:
            print(f"STT Error: An unexpected error occurred during audio sending: {e}")
            ws.close()

    def get_text(self) -> str:
        """
        启动语音识别过程并获取最终的识别文本。
        :return: 识别出的完整文本字符串。
        """
        # 每次调用前清空上次的识别结果
        self.sentences = {}
        
        # 创建带鉴权的WebSocket URL
        ws_url = self._create_url()
        
        # 初始化WebSocketApp，并设置回调函数
        ws = websocket.WebSocketApp(ws_url, on_message=self._on_message, on_error=self._on_error,
                                    on_close=self._on_close)
        ws.on_open = self._on_open
        
        # 运行WebSocket客户端，开始监听
        # sslopt={"cert_reqs": ssl.CERT_NONE} 用于禁用SSL证书验证，适用于本地测试或特定网络环境
        ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})
        
        # run_forever()是阻塞的，当连接关闭后，代码会继续执行到这里
        # 按句子序号排序并拼接所有句子
        sorted_sentences = sorted(self.sentences.items())
        final_answer = "".join([text for sn, text in sorted_sentences])
        return final_answer
