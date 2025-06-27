"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { X, Send, Paperclip, Sparkles, FileText, HelpCircle } from "lucide-react"
import type { JobFile } from "@/types/job"
import { Mic } from "lucide-react"
import { MockInterviewDialog } from "./mock-interview-dialog"

interface ChatPanelProps {
  job: JobFile
  onClose: () => void
  onUpdateJob: (updates: Partial<JobFile>) => void
}

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
}

export function ChatPanel({ job, onClose, onUpdateJob }: ChatPanelProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      type: "assistant",
      content: `你好！我是你的求职助手。我已经了解了${job.company}的${job.position}岗位信息。我可以帮你：\n\n• 分析简历匹配度\n• 生成面试问题\n• 提供面试建议\n• 了解公司背景\n\n有什么我可以帮助你的吗？`,
      timestamp: new Date(),
    },
  ])
  const [inputValue, setInputValue] = useState("")
  const [showMockInterview, setShowMockInterview] = useState(false)

  const quickActions = [
    { icon: FileText, text: "分析简历匹配度", action: "请帮我分析一下我的简历与这个岗位的匹配度" },
    { icon: HelpCircle, text: "生成面试问题", action: "请为这个岗位生成一些可能的面试问题" },
    { icon: Sparkles, text: "面试建议", action: "请给我一些针对这个岗位的面试建议" },
    { icon: Mic, text: "模拟面试", action: "mock-interview" }, // 特殊标识
  ]

  const sendMessage = (content: string) => {
    if (!content.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      type: "user",
      content: content.trim(),
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInputValue("")

    // 模拟AI回复
    setTimeout(() => {
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: "assistant",
        content: `我正在分析你的问题："${content.trim()}"。基于${job.company}的${job.position}岗位信息，我会为你提供详细的分析和建议。`,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, aiMessage])
    }, 1000)
  }

  const handleQuickAction = (action: string) => {
    if (action === "mock-interview") {
      // 触发模拟面试
      setShowMockInterview(true)
    } else {
      sendMessage(action)
    }
  }

  return (
    <div className="w-96 bg-white border-l border-gray-200 flex flex-col">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-semibold text-gray-900">岗位助手</h3>
            <p className="text-sm text-gray-600">
              {job.company} - {job.position}
            </p>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose}>
            <X className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* 岗位信息卡片 */}
      <div className="p-4 border-b border-gray-200">
        <Card className="bg-blue-50 border-blue-200">
          <CardContent className="p-3">
            <div className="flex items-center justify-between mb-2">
              <h4 className="font-medium text-blue-900">{job.position}</h4>
              <Badge className="bg-blue-100 text-blue-800">{job.status}</Badge>
            </div>
            <p className="text-sm text-blue-700">
              {job.company} • {job.city}
            </p>
            <p className="text-sm text-blue-700">{job.salary}</p>
          </CardContent>
        </Card>
      </div>

      {/* 快捷操作 */}
      <div className="p-4 border-b border-gray-200">
        <p className="text-sm font-medium text-gray-700 mb-3">快捷操作</p>
        <div className="space-y-2">
          {quickActions.map((action, index) => (
            <Button
              key={index}
              variant="outline"
              size="sm"
              className="w-full justify-start text-left h-auto p-3"
              onClick={() => handleQuickAction(action.action)}
            >
              <action.icon className="w-4 h-4 mr-2 flex-shrink-0" />
              <span className="text-sm">{action.text}</span>
            </Button>
          ))}
        </div>
      </div>

      {/* 消息列表 */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div key={message.id} className={`flex ${message.type === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[80%] rounded-lg p-3 ${
                message.type === "user" ? "bg-blue-500 text-white" : "bg-gray-100 text-gray-900"
              }`}
            >
              <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              <p className={`text-xs mt-1 ${message.type === "user" ? "text-blue-100" : "text-gray-500"}`}>
                {message.timestamp.toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* 输入框 */}
      <div className="p-4 border-t border-gray-200">
        <div className="flex space-x-2">
          <div className="flex-1 relative">
            <Input
              placeholder="输入消息..."
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && sendMessage(inputValue)}
              className="pr-10"
            />
            <Button variant="ghost" size="sm" className="absolute right-1 top-1/2 transform -translate-y-1/2">
              <Paperclip className="w-4 h-4" />
            </Button>
          </div>
          <Button onClick={() => sendMessage(inputValue)}>
            <Send className="w-4 h-4" />
          </Button>
        </div>
      </div>
      {showMockInterview && (
        <MockInterviewDialog job={job} onClose={() => setShowMockInterview(false)} onUpdateJob={onUpdateJob} />
      )}
    </div>
  )
}
