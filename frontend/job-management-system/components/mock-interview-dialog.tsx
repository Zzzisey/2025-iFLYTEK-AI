"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { X, Mic, MicOff, Pause, RotateCcw, Volume2 } from "lucide-react"
import type { JobFile } from "@/types/job"

interface MockInterviewDialogProps {
  job: JobFile
  onClose: () => void
}

interface InterviewQuestion {
  id: string
  question: string
  category: "基础" | "技术" | "项目" | "行为"
  difficulty: "简单" | "中等" | "困难"
}

export function MockInterviewDialog({ job, onClose }: MockInterviewDialogProps) {
  const [isRecording, setIsRecording] = useState(false)
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [isPlaying, setIsPlaying] = useState(false)
  const [recordingTime, setRecordingTime] = useState(0)
  const [interviewStarted, setInterviewStarted] = useState(false)

  const timerRef = useRef<NodeJS.Timeout | null>(null)

  // 模拟面试问题
  const questions: InterviewQuestion[] = [
    {
      id: "1",
      question: "请简单介绍一下你自己，以及为什么想要应聘这个职位？",
      category: "基础",
      difficulty: "简单",
    },
    {
      id: "2",
      question: `你对${job.company}这家公司有什么了解？为什么想加入我们？`,
      category: "基础",
      difficulty: "简单",
    },
    {
      id: "3",
      question: "请介绍一个你最有成就感的项目，以及你在其中承担的角色。",
      category: "项目",
      difficulty: "中等",
    },
    {
      id: "4",
      question: "你如何处理工作中遇到的技术难题？能举个具体例子吗？",
      category: "技术",
      difficulty: "中等",
    },
    {
      id: "5",
      question: "描述一次你与团队成员意见不合的情况，你是如何解决的？",
      category: "行为",
      difficulty: "中等",
    },
  ]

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

  const startInterview = () => {
    setInterviewStarted(true)
    setCurrentQuestion(0)
    // 模拟语音播放问题
    setIsPlaying(true)
    setTimeout(() => setIsPlaying(false), 3000)
  }

  const toggleRecording = () => {
    if (isRecording) {
      setIsRecording(false)
      setRecordingTime(0)
    } else {
      setIsRecording(true)
      setRecordingTime(0)
    }
  }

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
    setInterviewStarted(false)
    setCurrentQuestion(0)
    setIsRecording(false)
    setRecordingTime(0)
    setIsPlaying(false)
  }

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`
  }

  const categoryColors = {
    基础: "bg-blue-100 text-blue-800",
    技术: "bg-green-100 text-green-800",
    项目: "bg-purple-100 text-purple-800",
    行为: "bg-orange-100 text-orange-800",
  }

  const difficultyColors = {
    简单: "bg-gray-100 text-gray-800",
    中等: "bg-yellow-100 text-yellow-800",
    困难: "bg-red-100 text-red-800",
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
                {job.company} - {job.position}
              </p>
            </div>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        <div className="p-6">
          {!interviewStarted ? (
            /* 开始页面 */
            <div className="text-center space-y-6">
              <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
                <Mic className="w-12 h-12 text-blue-600" />
              </div>

              <div>
                <h3 className="text-2xl font-bold text-gray-900 mb-2">准备开始模拟面试</h3>
                <p className="text-gray-600 max-w-2xl mx-auto">
                  我们为您准备了 {questions.length} 个面试问题，涵盖基础、技术、项目和行为等方面。
                  请确保您的麦克风正常工作，找一个安静的环境开始面试。
                </p>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto">
                {Object.entries(
                  questions.reduce(
                    (acc, q) => {
                      acc[q.category] = (acc[q.category] || 0) + 1
                      return acc
                    },
                    {} as Record<string, number>,
                  ),
                ).map(([category, count]) => (
                  <Card key={category}>
                    <CardContent className="p-4 text-center">
                      <Badge className={categoryColors[category as keyof typeof categoryColors]} variant="secondary">
                        {category}
                      </Badge>
                      <p className="text-2xl font-bold text-gray-900 mt-2">{count}</p>
                      <p className="text-sm text-gray-600">个问题</p>
                    </CardContent>
                  </Card>
                ))}
              </div>

              <div className="space-y-4">
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-2xl mx-auto">
                  <h4 className="font-medium text-blue-900 mb-2">面试提示</h4>
                  <ul className="text-sm text-blue-700 space-y-1">
                    <li>• 每个问题建议回答时间为 1-3 分钟</li>
                    <li>• 回答要结构清晰，可以使用 STAR 法则</li>
                    <li>• 保持自信，语速适中</li>
                    <li>• 可以随时暂停和重新开始</li>
                  </ul>
                </div>

                <Button size="lg" onClick={startInterview} className="px-8">
                  开始面试
                </Button>
              </div>
            </div>
          ) : (
            /* 面试进行中 */
            <div className="space-y-6">
              {/* 进度条 */}
              <div className="flex items-center justify-between">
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
                <Button variant="outline" size="sm" onClick={resetInterview}>
                  <RotateCcw className="w-4 h-4 mr-2" />
                  重新开始
                </Button>
              </div>

              {/* 当前问题 */}
              <Card className="bg-gradient-to-r from-blue-50 to-indigo-50 border-blue-200">
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex space-x-2">
                      <Badge
                        className={categoryColors[questions[currentQuestion].category as keyof typeof categoryColors]}
                      >
                        {questions[currentQuestion].category}
                      </Badge>
                      <Badge
                        className={
                          difficultyColors[questions[currentQuestion].difficulty as keyof typeof difficultyColors]
                        }
                        variant="outline"
                      >
                        {questions[currentQuestion].difficulty}
                      </Badge>
                    </div>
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
                  </div>

                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{questions[currentQuestion].question}</h3>

                  {isPlaying && (
                    <div className="flex items-center space-x-2 text-blue-600">
                      <Volume2 className="w-4 h-4 animate-pulse" />
                      <span className="text-sm">正在播放问题...</span>
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* 录音控制 */}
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

              {/* 操作按钮 */}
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
                      onClick={() => {
                        // 这里可以显示面试总结
                        onClose()
                      }}
                    >
                      完成面试
                    </Button>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
