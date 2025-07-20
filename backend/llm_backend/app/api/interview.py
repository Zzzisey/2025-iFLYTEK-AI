import json
import os
import shutil
import time
import uuid
from typing import List
from datetime import datetime

from dotenv import load_dotenv
from fastapi import (APIRouter, Depends, File, Form, HTTPException, Path, Query,
                   Request, UploadFile)
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.interview_session import InterviewSession
from app.models.job import Job
from app.models.interview_report import InterviewReport
from app.models.enterprise import Enterprise
from app.services.mock_interview.fixed_questions import \
    generate_interview_questions
from app.services.mock_interview.get_response import get_response
from app.services.mock_interview.resume_utils import (
    build_interview_context_from_extracted_text,
    extract_text_from_resume_auto, get_default_context)
from app.services.mock_interview.spark_service import (SparkSTTService,
                                                     SparkTTSService)
from app.services.mock_interview.generate_report import generate_report_from_log
from app.services.profile_service import ProfileService
from pydub import AudioSegment
load_dotenv()
router = APIRouter()

# --- 全局变量与初始化 ---

# 确保存放音频文件的根目录存在
AUDIO_OUTPUT_DIR = "output"
os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)


# --- Pydantic 模型 ---
class InterviewReportInfo(BaseModel):
    id: int
    company_name: str
    job_position: str
    session_id: str
    job_id: int
    created_at: datetime

    class Config:
        orm_mode = True

class ReportUpdate(BaseModel):
    content: str = Field(..., description="新的报告内容，Markdown格式")

# --- 辅助函数 ---

async def text_to_speech(text: str, output_path: str):
    """
    使用 SparkTTSService 将文本转换为语音，并保存到文件。
    """
    try:
        tts_service = SparkTTSService(
            app_id=os.getenv("APP_ID"),
            api_key=os.getenv("API_KEY"),
            api_secret=os.getenv("API_SECRET"),
            text=text
        )
        audio_data = await run_in_threadpool(tts_service.get_audio)
        with open(output_path, 'wb') as f:
            f.write(audio_data)
    except Exception as e:
        print(f"TTS failed: {e}")
        raise e


def get_session_audio_dir(session_id: str) -> str:
    """
    根据 session_id 获取并确保该会话专属的音频存储目录存在。
    """
    session_dir = os.path.join(AUDIO_OUTPUT_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)
    return session_dir


# --- API 接口 ---

@router.get("/fixed-questions", response_model=List[str])
async def get_fixed_questions(
    job_id: int = Query(..., description="岗位ID"),
    resume_id: int = Query(..., description="简历ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    根据岗位和简历，生成一组固定的面试问题。
    """
    # 1. 获取并验证岗位信息
    job = await db.get(Job, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="岗位不存在")

    # 2. 下载并提取简历文本
    service = ProfileService(db, current_user.id)
    try:
        resume_path = await service.download_resume_to_tmp(resume_id)
        # 在线程池中运行阻塞的简历提取操作，避免阻塞主事件循环
        resume_text = await run_in_threadpool(extract_text_from_resume_auto, resume_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"简历文本提取失败: {e}")
    finally:
        # 确保临时下载的简历文件被删除
        if 'resume_path' in locals() and os.path.exists(resume_path):
            os.remove(resume_path)

    # 3. 组合岗位描述(JD)文本
    jd_text = f"岗位名称：{job.position_name}\n工作地点：{job.workplace}\n岗位职责：{job.responsibilities}\n岗位要求：{job.requirement}"
    
    # 4. 调用大模型生成问题
    try:
        # 在线程池中运行阻塞的大模型调用
        questions = await run_in_threadpool(generate_interview_questions, resume_text, jd_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"大模型生成问题失败: {e}")
        
    return questions


@router.post("/mock-interview/start")
async def start_interview(
    resume_id: int = Form(...),
    job_id: int = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    开始一次新的模拟面试会话。
    """
    # 1. 验证岗位信息
    job = await db.get(Job, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="岗位不存在")

    # 2. 提取简历文本并构建面试上下文
    service = ProfileService(db, current_user.id)
    try:
        resume_path = await service.download_resume_to_tmp(resume_id)
        resume_text = await run_in_threadpool(extract_text_from_resume_auto, resume_path)
        job_text = (
            f"岗位名称：{job.position_name}\n"
            f"岗位职责：{job.responsibilities}\n"
            f"岗位要求：{job.requirement}"
        )
        text_context = await run_in_threadpool(build_interview_context_from_extracted_text, resume_text, job_text)
    except Exception:
        text_context = get_default_context() # 如果失败，则使用默认上下文

    finally:
        if 'resume_path' in locals() and os.path.exists(resume_path):
            os.remove(resume_path)

    # 3. 在数据库中创建并保存新的会话记录
    new_session = InterviewSession(
        user_id=current_user.id,
        job_id=job_id,
        resume_id=resume_id,
        text_context=json.dumps(text_context, ensure_ascii=False),
        last_question="请做一下自我介绍。" # 设置初始问题
    )
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session) # 刷新以获取数据库生成的数据（如session_id）

    # 4. 获取会话专属的音频存储目录（get_session_audio_dir会确保其存在）
    session_audio_dir = get_session_audio_dir(new_session.session_id)

    # 5. 生成第一个问题的语音文件
    initial_question = new_session.last_question
    audio_filename = "q_initial.mp3"
    audio_path = os.path.join(session_audio_dir, audio_filename)
    
    await text_to_speech(initial_question, audio_path)

    # 6. 返回会话ID和第一个问题的相关信息
    return {
        "session_id": new_session.session_id,
        "question_text": initial_question,
        "question_audio_url": f"/static/audio/{new_session.session_id}/{audio_filename}",
    }


@router.post("/mock-interview/answer")
async def answer(
    request: Request,
    session_id: str = Form(...),
    audio: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    提交对一个问题的回答，并获取下一个问题。
    """
    # 1. 从数据库中获取会话信息
    result = await db.execute(select(InterviewSession).where(InterviewSession.session_id == session_id))
    session = result.scalars().first()

    # 验证会话是否存在且属于当前用户
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="会话未找到")
    # 验证会话是否已结束
    if session.status != "ongoing":
        raise HTTPException(status_code=400, detail="本次面试会话已结束。")

    session_audio_dir = get_session_audio_dir(session.session_id)
    
    # 2. 保存用户上传的音频并进行格式转换和语音识别
    # 前端MediaRecorder默认生成webm，先保存为webm
    temp_audio_filename_webm = f"user_{len(session.interview_log) + 1}.webm"
    temp_audio_path_webm = os.path.join(session_audio_dir, temp_audio_filename_webm)

    with open(temp_audio_path_webm, "wb") as f:
        shutil.copyfileobj(audio.file, f)

    # 指定转换后符合STT要求的 pcm (raw) 文件路径
    converted_audio_filename_pcm = f"user_{len(session.interview_log) + 1}_converted.pcm"
    converted_audio_path_pcm = os.path.join(session_audio_dir, converted_audio_filename_pcm)

    # 使用 pydub 进行音频格式转换
    try:
        def convert_audio_with_pydub():
            """
            一个同步函数，用于在线程池中执行 pydub 的阻塞操作。
            """
            try:
                # 从 webm 文件加载音频
                audio = AudioSegment.from_file(temp_audio_path_webm, format="webm")
                # 设置参数并导出为 pcm (raw) 格式
                # 讯飞STT要求16k采样率、16bit位深(sample_width=2)、单声道的 pcm 音频
                audio.set_frame_rate(16000).set_channels(1).set_sample_width(2).export(
                    converted_audio_path_pcm, format="raw"
                )
            except Exception as e:
                # 捕获 pydub 内部可能发生的错误，例如找不到 ffmpeg
                print(f"Pydub conversion failed: {e}")
                # 在线程中，我们不能直接抛出 FastAPI 的 HTTPException，
                # 所以我们返回一个错误标识，或者重新抛出一个标准异常。
                raise e

        # 在线程池中运行转换函数
        await run_in_threadpool(convert_audio_with_pydub)

    except Exception as e:
        # 捕获来自 run_in_threadpool 的异常
        # 这可能是 pydub 找不到 ffmpeg 的 FileNotFoundError，或其他错误
        raise HTTPException(
            status_code=500,
            detail=f"音频处理失败，请确保 ffmpeg 已正确安装并配置在系统路径中。错误: {e}"
        )

    # 增加对转换后文件有效性的检查
    if not os.path.exists(converted_audio_path_pcm) or os.path.getsize(converted_audio_path_pcm) == 0:
        raise HTTPException(
            status_code=500,
            detail="音频转换后文件无效或为空，可能是原始音频无声音或转换失败。"
        )

    try:
        # 将相对路径转换为绝对路径，以确保STT服务能找到文件
        audio_path = os.path.abspath(converted_audio_path_pcm)
        stt_service = SparkSTTService(
            app_id=os.getenv("APP_ID"),
            api_key=os.getenv("API_KEY"),
            api_secret=os.getenv("API_SECRET"),
            audio_file=audio_path
        )
        user_text = await run_in_threadpool(stt_service.get_text)
        if not user_text:
            raise HTTPException(status_code=500, detail="语音识别结果为空。")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音识别失败: {e}")
    finally:
        # 清理临时文件 (暂时禁用以进行调试)
        if os.path.exists(temp_audio_path_webm):
            # os.remove(temp_audio_path_webm)
            pass
        if os.path.exists(converted_audio_path_pcm):
            # os.remove(converted_audio_path_pcm)
            pass

    # 3. 获取大模型的回复
    # 基于会话初始上下文和最近的5轮历史记录，构建完整的对话上下文
    # 注意：需创建副本，避免直接修改数据库会话中的原始上下文
    full_text_context = json.loads(session.text_context)
    # 只保留最近的5轮对话记录以控制上下文长度
    recent_log = session.interview_log[-5:]
    for item in recent_log:
        full_text_context.append({"role": "assistant", "content": item['question']})
        full_text_context.append({"role": "user", "content": item['answer']})

    try:
        # 在线程池中运行阻塞的大模型调用
        # get_response函数内部会处理历史记录的裁剪
        output_text = await run_in_threadpool(get_response, user_text, full_text_context)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM调用失败: {e}")

    # 4. 更新数据库中的会话日志和状态
    new_log_entry = {
        "question": session.last_question,
        "answer": user_text,
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S')
    }
    # 对于JSON字段的更新，需要先读取、修改再写回，以确保SQLAlchemy能检测到变化
    current_log = list(session.interview_log)
    current_log.append(new_log_entry)
    session.interview_log = current_log
    session.last_question = output_text # 更新最后一个问题为AI的新回复
    
    await db.commit()

    # 5. 合成AI回复的语音文件
    ai_audio_filename = f"ai_{len(session.interview_log)}.mp3"
    ai_audio_path = os.path.join(session_audio_dir, ai_audio_filename)
    
    await text_to_speech(output_text, ai_audio_path)

    # 6. 返回AI的回复信息
    return {
        "user_text": user_text,
        "reply_text": output_text,
        "reply_audio_url": f"/static/audio/{session_id}/{ai_audio_filename}",
        "is_finished": False,  # 此处可以根据轮数或特定回复来判断面试是否结束
    }


@router.post("/mock-interview/end")
async def end_interview(
    session_id: str = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    结束一次面试会话，生成报告，并清理相关资源。
    """
    # 1. 查找并验证会话
    result = await db.execute(select(InterviewSession).where(InterviewSession.session_id == session_id))
    session = result.scalars().first()

    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="会话未找到")
    
    if session.status == "finished":
        raise HTTPException(status_code=400, detail="面试已结束，请勿重复操作。")

    # 2. 生成面试报告
    try:
        report_content = await generate_report_from_log(session.interview_log)
        
        # 3. 创建并保存报告到数据库
        new_report = InterviewReport(
            interview_id=session.id,
            qa_json=session.interview_log,
            content=report_content
        )
        db.add(new_report)
        
    except Exception as e:
        # 即使报告生成失败，也要继续结束面试流程，但可以记录错误
        print(f"生成或保存面试报告时出错: {e}")
        # 此处选择继续，仅打印错误

    # 4. 更新数据库中的会话状态为“已完成”
    session.status = "finished"
    
    # 5. 提交数据库更改（报告和会话状态）
    await db.commit()

    # 6. 清理该会话产生的所有音频文件
    session_audio_dir = get_session_audio_dir(session.session_id)
    if os.path.isdir(session_audio_dir):
        shutil.rmtree(session_audio_dir) # 递归删除整个目录

    return {"message": "面试会话已成功结束。", "session_id": session_id}


@router.get("/reports", response_model=List[InterviewReportInfo])
async def get_all_reports(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    获取当前用户的所有面试报告列表。
    """
    stmt = (
        select(InterviewReport)
        .join(InterviewSession, InterviewReport.interview_id == InterviewSession.id)
        .where(InterviewSession.user_id == current_user.id)
        .options(
            joinedload(InterviewReport.interview_session)
            .joinedload(InterviewSession.job)
            .joinedload(Job.enterprise)
        )
        .order_by(desc(InterviewReport.create_time))
    )
    
    result = await db.execute(stmt)
    reports = result.scalars().unique().all()

    response_data = []
    for report in reports:
        session = report.interview_session
        if not session or not session.job:
            continue
            
        job = session.job
        enterprise = job.enterprise
        
        response_data.append(
            InterviewReportInfo(
                id=report.id,
                company_name=enterprise.name if enterprise else "未知公司",
                job_position=job.position_name,
                session_id=session.session_id,
                job_id=session.job_id,
                created_at=report.create_time,
            )
        )
    return response_data


@router.get("/reports/{report_id}/content", response_model=dict)
async def get_report_content(
    report_id: int = Path(..., description="报告ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    获取单个面试报告的详细内容。
    """
    stmt = (
        select(InterviewReport)
        .join(InterviewSession, InterviewReport.interview_id == InterviewSession.id)
        .where(
            InterviewReport.id == report_id,
            InterviewSession.user_id == current_user.id
        )
    )
    result = await db.execute(stmt)
    report = result.scalars().first()

    if not report:
        raise HTTPException(status_code=404, detail="报告未找到")

    return {"content": report.content}


