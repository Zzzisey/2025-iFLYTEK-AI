"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { X, Mic, MicOff, Pause, RotateCcw, Volume2, FileText, Download, Loader2 } from "lucide-react"
import VoiceWaveform from "@/components/ui/voice-waveform"
import type { JobFile } from "@/types/job"
import { ScrollArea } from "@/components/ui/scroll-area"
import { getResumes, downloadResume, getFixedQuestions, startMockInterview, submitMockInterviewAnswer, endMockInterview } from "@/lib/api"
import type { Resume } from "@/types/job"

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface MockInterviewDialogProps {
  job: JobFile
  companyName: string
  onClose: () => void
}


export function MockInterviewDialog({ job, companyName, onClose }: MockInterviewDialogProps) {
  const [isRecording, setIsRecording] = useState(false)
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [recordingTime, setRecordingTime] = useState(0)
  const [interviewStarted, setInterviewStarted] = useState(false)
  const [mode, setMode] = useState<'practice' | 'mock'>('practice')
  const [resumes, setResumes] = useState<Resume[]>([])
  const [selectedResumeId, setSelectedResumeId] = useState<number | null>(null)
  const [loadingResumes, setLoadingResumes] = useState(false)
  const [resumeError, setResumeError] = useState<string | null>(null)
  const [questions, setQuestions] = useState<string[]>([])
  const [loadingQuestions, setLoadingQuestions] = useState(false)
  const [questionsError, setQuestionsError] = useState<string | null>(null)
  const timerRef = useRef<NodeJS.Timeout | null>(null)
  const [showEndPage, setShowEndPage] = useState(false);
  const streamRef = useRef<MediaStream | null>(null);

  // 模拟面试状态
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [conversation, setConversation] = useState<{ speaker: 'ai' | 'user'; text: string; audioUrl?: string; isPlaying?: boolean }[]>([]);
  const [isSending, setIsSending] = useState(false);
  const [mockError, setMockError] = useState<string | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  // 面试报告状态
  const [interviewEnded, setInterviewEnded] = useState(false);
  const [isGeneratingReport, setIsGeneratingReport] = useState(false);
  const [reportContent, setReportContent] = useState<string | null>(null);

  // 练习模式问题（可根据需要动态生成）
  // const questions = [ ... ] // 删除原有写死的题目

  useEffect(() => {
    if (!interviewStarted) {
      setLoadingResumes(true)
      getResumes()
        .then((data) => setResumes(data))
        .catch((e) => setResumeError("获取简历列表失败"))
        .finally(() => setLoadingResumes(false))
    }
  }, [interviewStarted])

  useEffect(() => {
    if (isRecording) {
      timerRef.current = setInterval(() => {
        setRecordingTime((prev) => prev + 1)
      }, 1000)
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }
  }, [isRecording])

  const startInterview = async () => {
    if (!selectedResumeId) return;
    
    if (mode === 'practice') {
      setLoadingQuestions(true);
      setQuestionsError(null);
      try {
        const data = await getFixedQuestions(job.id, selectedResumeId);
        setQuestions(data);
        setInterviewStarted(true);
        setCurrentQuestion(0);
        setIsPlaying(true);
        // 模拟播放第一个问题
        setTimeout(() => setIsPlaying(false), 3000);
      } catch (e: any) {
        setQuestionsError(e.message || "获取面试题失败");
      } finally {
        setLoadingQuestions(false);
      }
    } else { // mode === 'mock'
      setIsSending(true);
      setMockError(null);
      try {
        const data = await startMockInterview(job.id, selectedResumeId);
        setSessionId(data.session_id);
        const initialQuestion = {
          speaker: 'ai' as const,
          text: data.question_text,
          audioUrl: `${API_URL}${data.question_audio_url}`,
          isPlaying: true,
        };
        setConversation([initialQuestion]);
        playAudio(initialQuestion.audioUrl!);
        setInterviewStarted(true);
      } catch (e: any) {
        setMockError(e.message || "启动模拟面试失败");
      } finally {
        setIsSending(false);
      }
    }
  }

  const toggleRecording = async () => {
    if (isRecording) {
      // --- 停止录音 ---
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
        mediaRecorderRef.current.stop(); // onstop事件会处理后续逻辑
      }
      // 立即停止媒体流，释放麦克风
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      }
      setIsRecording(false);
    } else {
      // --- 开始录音 ---
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        setMockError("浏览器不支持录音功能。");
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        streamRef.current = stream; // 保存媒体流到ref
        mediaRecorderRef.current = new MediaRecorder(stream);
        audioChunksRef.current = [];

        mediaRecorderRef.current.ondataavailable = (event) => {
          audioChunksRef.current.push(event.data);
        };

        mediaRecorderRef.current.onstop = async () => {
          const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
          
          if (!sessionId) {
            setMockError("会话ID丢失，无法提交回答。");
            return;
          }
          
          // 提交回答
          setIsSending(true);
          setMockError(null);
          
          // 添加一个临时的“我的回答”占位符
          const tempUserMessage = { speaker: 'user' as const, text: "正在识别您的回答..." };
          setConversation(prev => [...prev, tempUserMessage]);

          try {
            const response = await submitMockInterviewAnswer(sessionId, audioBlob);
            
            const newAiResponse = {
              speaker: 'ai' as const,
              text: response.reply_text,
              audioUrl: `${API_URL}${response.reply_audio_url}`,
              isPlaying: true,
            };
            
            // 更新对话：用真实识别文本替换占位符，并添加AI的新问题
            setConversation(prev => {
              const newConv = [...prev];
              // 找到并更新最后一个用户消息
              const lastMessageIndex = newConv.findLastIndex(m => m.speaker === 'user');
              if (lastMessageIndex !== -1) {
                newConv[lastMessageIndex].text = response.user_text || "未能识别回答";
              }
              return [...newConv, newAiResponse];
            });

            playAudio(newAiResponse.audioUrl!);

          } catch (e: any) {
            setMockError(e.message || "提交回答失败");
            // 如果失败，移除占位符
            setConversation(prev => prev.filter(msg => msg !== tempUserMessage));
          } finally {
            setIsSending(false);
          }
        };

        mediaRecorderRef.current.start();
        setIsRecording(true);
        setRecordingTime(0);
      } catch (err) {
        setMockError("无法获取麦克风权限，请检查设置。");
        console.error("getUserMedia error:", err);
      }
    }
  };

  const nextQuestion = () => {
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion((prev) => prev + 1)
      setIsRecording(false)
      setRecordingTime(0)
      // 模拟播放下一个问题
      setIsPlaying(true)
      setTimeout(() => setIsPlaying(false), 3000)
    }
  }

  const resetInterview = () => {
    // 停止任何正在播放的音频
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    // 停止录音
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
      mediaRecorderRef.current.stop();
    }
    setInterviewStarted(false)
    setCurrentQuestion(0)
    setIsRecording(false)
    setRecordingTime(0)
    setIsPlaying(false)
    setSessionId(null)
    setConversation([])
    setMockError(null)
    setQuestions([])
    setQuestionsError(null)
  }

  const playAudio = (audioUrl: string) => {
    if (audioRef.current) {
      audioRef.current.pause();
    }
    audioRef.current = new Audio(audioUrl);
    audioRef.current.play();

    audioRef.current.onplay = () => {
      setConversation(prev => prev.map(msg => msg.audioUrl === audioUrl ? { ...msg, isPlaying: true } : { ...msg, isPlaying: false }));
    };
    audioRef.current.onended = () => {
      setConversation(prev => prev.map(msg => ({ ...msg, isPlaying: false })));
    };
    audioRef.current.onerror = () => {
      setMockError("音频播放失败");
      setConversation(prev => prev.map(msg => ({ ...msg, isPlaying: false })));
    }
  };

  const handleEndInterview = async () => {
    if (!sessionId) return;

    // 停止录音和音频
    if (isRecording) {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
            mediaRecorderRef.current.stop();
        }
        if (streamRef.current) {
            streamRef.current.getTracks().forEach(track => track.stop());
            streamRef.current = null;
        }
        setIsRecording(false);
    }
    if (audioRef.current) {
        audioRef.current.pause();
    }

    setShowEndPage(true);
    setMockError(null);

    try {
        await endMockInterview(sessionId);
        // The report will be generated in the background and accessible from the notification center.
    } catch (e: any) {
        console.error("Error ending interview:", e.message);
        setMockError(e.message || "结束面试时发生错误。");
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`
  }


  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-y-auto">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">模拟面试</h2>
              <p className="text-gray-600">
                {companyName} - {job.position_name}
              </p>
            </div>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>
        <div className="p-6 flex flex-col justify-center" style={{minHeight: '60vh'}}>
          {showEndPage ? (
            <div className="flex flex-col items-center justify-center h-full min-h-[50vh]">
              {mode === 'mock' ? (
                <>
                  <div className="text-3xl font-bold text-green-700 mb-4">恭喜你完成本次模拟面试</div>
                  <div className="w-full max-w-xl bg-green-50 border border-green-200 rounded-lg p-8 text-center text-green-800 mb-6">
                    <p className="text-lg font-semibold mb-2">
                       面试报告已生成
                      <span className="inline-block">🎉</span>
                    </p>
                    <p className="text-sm text-green-700">稍后你可以在面试报告查看。</p>
                  </div>
                </>
              ) : (
                <>
                  <div className="text-3xl font-bold text-blue-700 mb-4">练习已完成</div>
                  <div className="w-full max-w-xl bg-blue-50 border border-blue-200 rounded-lg p-8 text-center text-blue-800 mb-6">
                    <p className="text-lg font-semibold mb-2">
                      你已完成本次所有练习题 
                      <span className="inline-block">👍</span>
                    </p>
                    <p className="text-sm text-blue-700">可以尝试进行一场模拟面试来检验学习成果。</p>
                  </div>
                </>
              )}
            </div>
          ) : !interviewStarted ? (
            <div className="flex flex-col justify-center items-center h-full" style={{minHeight: '50vh'}}>
              <div className="flex flex-col items-center space-y-4 mb-6">
                <div className="inline-flex bg-gray-100 rounded-full p-1 shadow-sm">
                  <button
                    className={`px-6 py-2 rounded-full text-base font-semibold transition-all duration-200 focus:outline-none ${!mode || mode === 'practice' ? 'bg-blue-600 text-white shadow' : 'text-gray-700 hover:bg-blue-50'}`}
                    onClick={() => setMode('practice')}
                    type="button"
                  >
                    练习模式
                  </button>
                  <button
                    className={`px-6 py-2 rounded-full text-base font-semibold transition-all duration-200 focus:outline-none ${mode === 'mock' ? 'bg-indigo-600 text-white shadow' : 'text-gray-700 hover:bg-indigo-50'}`}
                    onClick={() => setMode('mock')}
                    type="button"
                  >
                    模拟模式
                  </button>
                </div>
                <div className="w-[700px] flex flex-col space-y-4 mb-6">
                  {/* 模式说明块 */}
                  {(!mode || mode === 'practice') && (
                    <div className="bg-blue-50 border-l-4 border-blue-400 p-4 rounded-lg text-left animate-fade-in w-full">
                      <div className="flex items-center mb-1">
                        <span className="inline-block w-2 h-2 bg-blue-400 rounded-full mr-2"></span>
                        <span className="font-semibold text-blue-700">练习模式</span>
                      </div>
                      <div className="text-gray-700 text-sm leading-relaxed">
                        语音作答，分题训练，支持单题反复练习。
                      </div>
                    </div>
                  )}
                  {mode === 'mock' && (
                    <div className="bg-indigo-50 border-l-4 border-indigo-400 p-4 rounded-lg text-left animate-fade-in w-full">
                      <div className="flex items-center mb-1">
                        <span className="inline-block w-2 h-2 bg-indigo-400 rounded-full mr-2"></span>
                        <span className="font-semibold text-indigo-700">模拟模式</span>
                      </div>
                      <div className="text-gray-700 text-sm leading-relaxed">
                        语音对话，连续问答，体验真实面试氛围。
                      </div>
                    </div>
                  )}
                  {/* 简历选择块 */}
                  <Card className="w-full mt-0">
                    <CardContent className="py-4">
                      <div className="flex items-center mb-2">
                        <FileText className="w-5 h-5 mr-2 text-blue-500" />
                        <span className="font-semibold text-gray-800">选择简历</span>
                      </div>
                      {resumeError && (
                        <div className="text-red-600 text-sm mb-2">{resumeError}</div>
                      )}
                      {loadingResumes ? (
                        <div className="text-gray-500 py-8 text-center">正在加载简历...</div>
                      ) : resumes.length === 0 ? (
                        <div className="text-gray-500 py-8 text-center">暂无可用简历，请先在个人中心上传。</div>
                      ) : (
                        <ScrollArea className="max-h-56 w-full pr-2">
                          <div className="space-y-2">
                            {resumes.map((resume) => (
                              <label
                                key={resume.id}
                                className={`flex items-center justify-between p-3 rounded-lg border cursor-pointer transition-colors ${selectedResumeId === resume.id ? "border-blue-500 bg-blue-50" : "border-gray-200 bg-white hover:bg-gray-50"}`}
                              >
                                <div className="flex items-center space-x-3">
                                  <input
                                    type="radio"
                                    name="resume"
                                    checked={selectedResumeId === resume.id}
                                    onChange={() => setSelectedResumeId(resume.id)}
                                    className="accent-blue-600 w-4 h-4"
                                  />
                                  <div>
                                    <div className="font-medium text-gray-900 text-sm">{resume.resume_name}</div>
                                    <div className="text-xs text-gray-500">上传时间: {new Date(resume.created_at).toLocaleDateString()}</div>
                                  </div>
                                </div>
                                <Button
                                  variant="ghost"
                                  size="icon"
                                  title="下载简历"
                                  onClick={e => { e.stopPropagation(); downloadResume(resume.id) }}
                                >
                                  <Download className="w-4 h-4" />
                                </Button>
                              </label>
                            ))}
                          </div>
                        </ScrollArea>
                      )}
                    </CardContent>
                  </Card>
                </div>
              </div>
              <div className="flex flex-row items-center justify-center space-x-4 mt-8">
                <Button
                  size="lg"
                  onClick={startInterview}
                  className="px-8"
                  disabled={!selectedResumeId || resumes.length === 0 || loadingQuestions || isSending}
                >
                  {loadingQuestions || isSending ? (
                    <span className="flex items-center">
                      加载中
                      <span className="dot-ellipsis ml-1">
                        <span className="dot">.</span>
                        <span className="dot">.</span>
                        <span className="dot">.</span>
                      </span>
                    </span>
                  ) : (
                    '开始面试'
                  )}
                </Button>
              </div>
            </div>
          ) : mode === 'practice' ? (
            // 练习模式面试进行中（原有UI）
            <div className="space-y-6">
              {/* 进度条、问题、录音控制、操作按钮等原有内容 */}
              {loadingQuestions ? (
                <div className="text-gray-500 py-8 text-center">正在加载面试题...</div>
              ) : questionsError ? (
                <div className="text-red-600 text-sm mb-2">{questionsError}</div>
              ) : questions.length === 0 ? (
                <div className="text-gray-500 py-8 text-center">暂无面试题</div>
              ) : (
                <>
                  <div className="flex items-center justify-between mb-4">
                    {/* 左侧：题号+进度条 */}
                    <div className="flex items-center space-x-4">
                      <span className="text-sm font-medium text-gray-700">
                        问题 {currentQuestion + 1} / {questions.length}
                      </span>
                      <div className="w-64 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}
                        />
                      </div>
                    </div>
                    {/* 右侧：播放+重置按钮 */}
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => {
                          setIsPlaying(!isPlaying)
                          // 这里可以实现真实的语音播放
                        }}
                      >
                        {isPlaying ? <Pause className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
                      </Button>
                      <Button variant="outline" size="sm" onClick={resetInterview}>
                        <RotateCcw className="w-4 h-4 mr-2" />
                        重新开始
                      </Button>
                    </div>
                  </div>
                  <Card className="bg-gradient-to-r from-blue-50 to-indigo-50 border-blue-200">
                    <CardContent className="p-6">
                      <h3 className="text-lg font-semibold text-gray-900 ">{questions[currentQuestion]}</h3>
                      {isPlaying && (
                        <div className="flex items-center space-x-2 text-blue-600 pt-4">
                          <Volume2 className="w-4 h-4 animate-pulse" />
                          <span className="text-sm">正在播放问题...</span>
                        </div>
                      )}
                    </CardContent>
                    
                  </Card>
                  <Card>
                    <CardContent className="p-6">
                      <div className="flex items-center justify-center space-x-6">
                        <div className="text-center">
                          <div
                            className={`w-20 h-20 rounded-full flex items-center justify-center transition-colors ${
                              isRecording ? "bg-red-100 border-4 border-red-300" : "bg-gray-100"
                            }`}
                          >
                            <Button
                              size="lg"
                              variant={isRecording ? "destructive" : "default"}
                              onClick={toggleRecording}
                              className="w-16 h-16 rounded-full"
                            >
                              {isRecording ? <MicOff className="w-6 h-6" /> : <Mic className="w-6 h-6" />}
                            </Button>
                          </div>
                          <p className="text-sm text-gray-600 mt-2">{isRecording ? "点击停止录音" : "点击开始录音"}</p>
                        </div>
                        {isRecording && (
                          <div className="text-center">
                            <div className="text-3xl font-mono font-bold text-red-600">{formatTime(recordingTime)}</div>
                            <p className="text-sm text-gray-600">录音时长</p>
                          </div>
                        )}
                      </div>
                      {isRecording && (
                        <div className="mt-4 flex justify-center">
                          <div className="flex space-x-1">
                            {[...Array(5)].map((_, i) => (
                              <div
                                key={i}
                                className="w-1 bg-red-500 rounded-full animate-pulse"
                                style={{
                                  height: `${Math.random() * 20 + 10}px`,
                                  animationDelay: `${i * 0.1}s`,
                                }}
                              />
                            ))}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                  <div className="flex justify-between">
                    <Button
                      variant="outline"
                      disabled={currentQuestion === 0}
                      onClick={() => setCurrentQuestion((prev) => prev - 1)}
                    >
                      上一题
                    </Button>
                    <div className="flex space-x-3">
                      {currentQuestion < questions.length - 1 ? (
                        <Button onClick={nextQuestion}>下一题</Button>
                      ) : (
                        <Button
                          onClick={() => setShowEndPage(true)}
                        >
                          完成面试
                        </Button>
                      )}
                    </div>
                  </div>
                </>
              )}
            </div>
          ) : (
            // 模拟模式页面
            <div className="flex flex-col h-full bg-white" style={{ minHeight: '60vh' }}>
              
                <div className="flex-grow relative flex flex-col items-center justify-center w-full max-w-3xl mx-auto p-4">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleEndInterview}
                    className="absolute top-4 right-4 z-10"
                    disabled={isSending}
                  >
                    结束面试
                  </Button>

                  {/* 上半部分：波形图和文字 */}
                  <div className="flex flex-col items-center">
                    <div className="h-24"> {/* 波形图容器 */}
                      {conversation.some(msg => msg.speaker === 'ai' && msg.isPlaying) && (
                        <VoiceWaveform />
                      )}
                    </div>
                    <div className="min-h-[6em] text-center mt-4"> {/* 文本容器 */}
                      {(() => {
                        const lastMessage = conversation[conversation.length - 1];
                        if (isSending) {
                          return <p className="text-lg text-gray-500 animate-pulse">正在思考...</p>;
                        }
                        if (lastMessage?.speaker === 'ai') {
                          return <p className="text-xl font-semibold text-gray-800">{lastMessage.text}</p>;
                        }
                        if (isRecording) {
                          return <p className="text-lg text-gray-500">请讲，我正在听...</p>;
                        }
                        return <p className="text-lg text-gray-500">请点击下方按钮开始回答</p>;
                      })()}
                    </div>
                    {mockError && <div className="mt-4 text-red-500 text-sm text-center bg-red-50 p-2 rounded-lg">{mockError}</div>}
                  </div>

                  {/* 下半部分：录音控制 */}
                  <div className="w-full p-4">
                    <div className="flex items-center justify-center space-x-8">
                      <div className="text-center">
                        <Button
                          size="lg"
                          variant={isRecording ? "destructive" : "default"}
                          onClick={toggleRecording}
                          className="w-20 h-20 rounded-full shadow-lg"
                          disabled={isSending}
                        >
                          {isRecording ? <MicOff className="w-8 h-8" /> : <Mic className="w-8 h-8" />}
                        </Button>
                        <p className="text-sm text-gray-600 font-medium">{isRecording ? "录音中..." : "点击回答"}</p>
                      </div>
                      {isRecording && (
                        <div className="text-center">
                          <div className="text-4xl font-mono font-bold text-red-500">{formatTime(recordingTime)}</div>
                          <p className="text-sm text-gray-500">录音时长</p>
                          <div className="flex justify-center items-center space-x-1 mt-2 h-6">
                            {[...Array(7)].map((_, i) => (
                              <div
                                key={i}
                                className="w-1 bg-red-400 rounded-full animate-pulse"
                                style={{
                                  height: `${[12, 18, 24, 18, 12, 16, 10][i]}px`,
                                  animationDelay: `${i * 0.15}s`,
                                  animationDuration: '1.2s'
                                }}
                              />
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
