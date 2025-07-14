import cv2
import pyaudio
import wave
import threading
import numpy as np
import time
from queue import Queue
import webrtcvad
import os
import threading
import torch
from funasr import AutoModel
import pygame
import edge_tts
import asyncio
from time import sleep
import langid
from langdetect import detect
import re
from modelscope.pipelines import pipeline
import sys
sys.path.append(os.getcwd()) 
import SparkApi
from llm_api.llm_wrapper import get_response
from llm_api.config import Config
import json
from datetime import datetime
from resume_utils import (
    extract_text_from_resume_auto,
    build_interview_context_from_extracted_text,
    get_default_context
)

# --- 配置huggingFace国内镜像 ---
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 参数设置
AUDIO_RATE = 16000        # 音频采样率
AUDIO_CHANNELS = 1        # 单声道
CHUNK = 1024              # 音频块大小
VAD_MODE = 3              # VAD 模式 (0-3, 数字越大越敏感)
OUTPUT_DIR = "./output"
folder_path = "./Test_QWen2_VL/"   # 输出目录
NO_SPEECH_THRESHOLD = 1.5   # 无效语音阈值，单位：秒
resume_mode = 1  # ← 改成 1 表示启用简历模式
resume_path = r"E:\Z_VMIP\Spark\ASR-LLM-TTS\resumes\resume_1.docx"
INTERVIEW_LOG_DIR = "./interview_log"
is_playing_response = False
audio_file_count = 0
audio_file_count_tmp = 0

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(folder_path, exist_ok=True)
os.makedirs(INTERVIEW_LOG_DIR, exist_ok=True) 

# 队列用于音频和视频同步缓存
audio_queue = Queue()
video_queue = Queue()

# 全局变量
last_active_time = time.time()
recording_active = True
segments_to_save = []
saved_intervals = []
last_vad_end_time = 0  # 上次保存的 VAD 有效段结束时间

# 初始化 WebRTC VAD
vad = webrtcvad.Vad()
vad.set_mode(VAD_MODE)

# 初始化对话上下文
# 初始化 text_context
if resume_mode == 1:
    try:
        resume_text = extract_text_from_resume_auto(resume_path)
        text_context = build_interview_context_from_extracted_text(resume_text)
        print("✅ 成功构造简历面试 prompt")
    except Exception as e:
        print(f"❌ 简历提取失败，使用默认 prompt：{e}")
        text_context = get_default_context()
else:
    text_context = get_default_context()






# 音频录制线程
def audio_recorder():
    global audio_queue, recording_active, last_active_time, segments_to_save, last_vad_end_time
    
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=AUDIO_CHANNELS,
                    rate=AUDIO_RATE,
                    input=True,
                    frames_per_buffer=CHUNK)
    
    audio_buffer = []
    print("音频录制已开始")
    last_silent_log_time = 0  # ← 控制“静音中...”打印间隔
    
    while recording_active:
        data = stream.read(CHUNK)
        audio_buffer.append(data)
        
        if len(audio_buffer) * CHUNK / AUDIO_RATE >= 0.5:
            raw_audio = b''.join(audio_buffer)
            vad_result = check_vad_activity(raw_audio)
            
            if vad_result:
                print("🎤 检测到语音活动")
                last_active_time = time.time()
                segments_to_save.append((raw_audio, time.time()))
            else:
                current_time = time.time()
                if current_time - last_silent_log_time >= 10:
                    print("🔇 静音中...")
                    last_silent_log_time = current_time
            
            audio_buffer = []  # 清空缓冲区
        
        if time.time() - last_active_time > NO_SPEECH_THRESHOLD:
            if segments_to_save and segments_to_save[-1][1] > last_vad_end_time:
                save_audio_video()
                last_active_time = time.time()
    
    stream.stop_stream()
    stream.close()
    p.terminate()

# 视频录制线程
def video_recorder():
    global video_queue, recording_active
    
    cap = cv2.VideoCapture(0)  # 使用默认摄像头
    print("视频录制已开始")
    
    while recording_active:
        ret, frame = cap.read()
        if ret:
            video_queue.put((frame, time.time()))
            
            # 实时显示摄像头画面
            cv2.imshow("Real Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):  # 按 Q 键退出
                break
        else:
            print("无法获取摄像头画面")
    
    cap.release()
    cv2.destroyAllWindows()

# 检测 VAD 活动
def check_vad_activity(audio_data):
    # 将音频数据分块检测
    num, rate = 0, 0.5
    step = int(AUDIO_RATE * 0.02)  # 20ms 块大小
    flag_rate = round(rate * len(audio_data) // step)

    for i in range(0, len(audio_data), step):
        chunk = audio_data[i:i + step]
        if len(chunk) == step:
            if vad.is_speech(chunk, sample_rate=AUDIO_RATE):
                num += 1

    if num > flag_rate:
        return True
    return False

# 保存音频和视频
def save_audio_video():
    pygame.mixer.init()

    global segments_to_save, video_queue, last_vad_end_time, saved_intervals
    global audio_file_count

    if not segments_to_save:
        return

    # 停止当前播放的音频
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        print("检测到新的有效音，已停止当前音频播放")

    # 获取有效段时间范围
    start_time = segments_to_save[0][1]
    end_time = segments_to_save[-1][1]

    # 检查是否与前一段重叠
    if saved_intervals and saved_intervals[-1][1] >= start_time:
        print("当前片段与之前片段重叠，跳过保存")
        segments_to_save.clear()
        return

    # 构建保存路径
    audio_file_count += 1
    audio_output_path = f"{OUTPUT_DIR}/audio_{audio_file_count}.wav"

    # 保存音频
    audio_frames = [seg[0] for seg in segments_to_save]
    wf = wave.open(audio_output_path, 'wb')
    wf.setnchannels(AUDIO_CHANNELS)
    wf.setsampwidth(2)  # 16-bit PCM
    wf.setframerate(AUDIO_RATE)
    wf.writeframes(b''.join(audio_frames))
    wf.close()
    print(f"音频保存至 {audio_output_path}")

    # 启动推理线程
    inference_thread = threading.Thread(target=Inference, args=(audio_output_path,))
    inference_thread.start()

    # 更新已保存区间
    saved_intervals.append((start_time, end_time))

    # 清空片段缓冲区
    segments_to_save.clear()


# --- 播放音频 -
def play_audio(file_path):
    global is_playing_response
    try:
        is_playing_response = True
        pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(1)
        print("播放完成！")
    except Exception as e:
        print(f"播放失败: {e}")
    finally:
        is_playing_response = False
        pygame.mixer.quit()

async def amain(TEXT, VOICE, OUTPUT_FILE) -> None:
    """Main function"""
    communicate = edge_tts.Communicate(TEXT, VOICE)
    await communicate.save(OUTPUT_FILE)

import os

def is_folder_empty(folder_path):
    """
    检测指定文件夹内是否有文件。
    
    :param folder_path: 文件夹路径
    :return: 如果文件夹为空返回 True，否则返回 False
    """
    # 获取文件夹中的所有条目（文件或子文件夹）
    entries = os.listdir(folder_path)
    # 检查是否存在文件
    for entry in entries:
        # 获取完整路径
        full_path = os.path.join(folder_path, entry)
        # 如果是文件，返回 False
        if os.path.isfile(full_path):
            return False
    # 如果没有文件，返回 True
    return True


# -------- SenceVoice 语音识别 --模型加载-----
model_dir = r'E:\Z_VMIP\Spark\ASR-LLM-TTS\SenseVoiceSmall'
model_senceVoice = AutoModel( model=model_dir, trust_remote_code=True, )


class ChatMemory:
    def __init__(self, max_length=2048):
        self.history = []
        self.max_length = max_length  # 最大输入长度

    def add_to_history(self, user_input, model_response):
        """
        添加用户输入和模型响应到历史记录。
        """
        self.history.append(f"User: {user_input}")
        self.history.append(f"system: {model_response}")

    def get_context(self):
        """
        获取拼接后的对话上下文。
        """
        context = "\n".join(self.history)
        # 截断上下文，使其不超过 max_length
        if len(context) > self.max_length:
            context = context[-self.max_length :]
        return context
    
# -------- memory 初始化 --------
memory = ChatMemory(max_length=512)
# -------- 面试记录初始化 --------
interview_log = []
last_question = None  # ← 记录上一轮的 AI 问题

def system_introduction(text):
    global audio_file_count
    global folder_path
    text = text
    print("LLM output:", text)
    used_speaker = "zh-CN-XiaoyiNeural"
    asyncio.run(amain(text, used_speaker, os.path.join(folder_path,f"sft_tmp_{audio_file_count}.mp3")))
    play_audio(f'{folder_path}/sft_tmp_{audio_file_count}.mp3')

def Inference(TEMP_AUDIO_FILE=f"{OUTPUT_DIR}/audio_0.wav"):
    global audio_file_count
    global last_question
    global interview_log

    input_file = TEMP_AUDIO_FILE
    res = model_senceVoice.generate(
        input=input_file,
        cache={},
        language="auto",
        use_itn=False,
    )
    prompt = res[0]['text'].split(">")[-1]
    print("🗣️ 语音识别结果:", prompt)

    prompt_tmp = prompt
    context = memory.get_context()
    prompt_full = f"{context}\nUser:{prompt_tmp}\n"

    output_text = get_response(prompt_tmp, text_context)
    memory.add_to_history(prompt_tmp, output_text)
    print(f"🧠 LLM回应：{output_text}")

    if last_question:
        interview_log.append({
            "question": last_question,
            "answer": prompt_tmp,
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S')
        })
    last_question = output_text

    text = output_text
    language, confidence = langid.classify(text)
    language_speaker = {
        "ja": "ja-JP-NanamiNeural",
        "fr": "fr-FR-DeniseNeural",
        "es": "ca-ES-JoanaNeural",
        "de": "de-DE-KatjaNeural",
        "zh": "zh-CN-XiaoyiNeural",
        "en": "en-US-AnaNeural",
    }

    used_speaker = language_speaker.get(language, "zh-CN-XiaoyiNeural")
    print("🌍 语种检测：", language, "▶️ 使用音色：", used_speaker)
    asyncio.run(amain(text, used_speaker, os.path.join(folder_path, f"sft_{audio_file_count}.mp3")))
    play_audio(f'{folder_path}/sft_{audio_file_count}.mp3')

def main():
    global recording_active

    try:
        print("🟢 语音助手已启动，按 Ctrl+C 可退出")
        audio_thread = threading.Thread(target=audio_recorder)
        audio_thread.daemon = True  # 主线程退出时强制退出子线程
        audio_thread.start()

        # 等待主线程中断
        while audio_thread.is_alive():
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\n🛑 收到中断信号，正在关闭...")
        recording_active = False
        audio_thread.join(timeout=2.0)
        print("🎤 音频线程已结束")

    finally:
        # 保存 interview log
        timestamp = datetime.now().strftime("%Y%m%d%H%M")
        filename = f"interview_log_{timestamp}.json"
        interview_log_path = os.path.join(INTERVIEW_LOG_DIR, filename)
        with open(interview_log_path, "w", encoding="utf-8") as f:
            json.dump(interview_log, f, ensure_ascii=False, indent=2)
        print(f"✅ 面试记录已保存到：{interview_log_path}")


if __name__ == "__main__":
    main()