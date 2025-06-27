"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent } from "@/components/ui/card"
import { X, Send, Search, TrendingUp, Target, Lightbulb } from "lucide-react"

interface GlobalChatProps {
  onClose: () => void
}

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
}

export function GlobalChat({ onClose }: GlobalChatProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      type: "assistant",
      content:
        "你好！我是全局智能助手，可以帮你分析所有求职数据，提供跨岗位的洞察和建议。我可以：\n\n• 分析求职进展和趋势\n• 对比不同岗位和公司\n• 提供求职策略建议\n• 生成求职复盘报告\n\n有什么想了解的吗？",
      timestamp: new Date(),
    },
  ])
  const [inputValue, setInputValue] = useState("")

  const quickQuestions = [
    { icon: TrendingUp, text: "分析我的求职进展", query: "请分析我目前的求职进展，包括投递成功率、面试转化率等" },
    { icon: Target, text: "推荐最匹配的岗位", query: "基于我的技能和经验，推荐最匹配的岗位" },
    { icon: Lightbulb, text: "优化求职策略", query: "根据我的求职数据，给出优化建议" },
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
        content: `基于你的所有求职数据分析，我发现了一些有趣的模式。让我为你详细分析："${content.trim()}"`,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, aiMessage])
    }, 1000)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl h-[80vh] flex flex-col">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">全局智能助手</h2>
              <p className="text-gray-600">跨岗位数据分析与求职策略建议</p>
            </div>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* 左侧：快捷问题 */}
          <div className="w-80 border-r border-gray-200 p-4">
            <h3 className="font-medium text-gray-900 mb-4">常用分析</h3>
            <div className="space-y-3">
              {quickQuestions.map((question, index) => (
                <Card
                  key={index}
                  className="cursor-pointer hover:bg-gray-50 transition-colors"
                  onClick={() => sendMessage(question.query)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-start space-x-3">
                      <question.icon className="w-5 h-5 text-blue-500 mt-0.5" />
                      <div>
                        <p className="font-medium text-sm text-gray-900">{question.text}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            <div className="mt-6">
              <h4 className="font-medium text-gray-900 mb-3">数据概览</h4>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">总岗位数</span>
                  <span className="font-medium">25</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">已投递</span>
                  <span className="font-medium">18</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">面试中</span>
                  <span className="font-medium">5</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">已获Offer</span>
                  <span className="font-medium">2</span>
                </div>
              </div>
            </div>
          </div>

          {/* 右侧：对话区域 */}
          <div className="flex-1 flex flex-col">
            {/* 消息列表 */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {messages.map((message) => (
                <div key={message.id} className={`flex ${message.type === "user" ? "justify-end" : "justify-start"}`}>
                  <div
                    className={`max-w-[70%] rounded-lg p-4 ${
                      message.type === "user" ? "bg-blue-500 text-white" : "bg-gray-100 text-gray-900"
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{message.content}</p>
                    <p className={`text-xs mt-2 ${message.type === "user" ? "text-blue-100" : "text-gray-500"}`}>
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {/* 输入框 */}
            <div className="p-6 border-t border-gray-200">
              <div className="flex space-x-3">
                <div className="flex-1 relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                  <Input
                    placeholder="询问跨岗位分析、求职策略等..."
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyPress={(e) => e.key === "Enter" && sendMessage(inputValue)}
                    className="pl-10"
                  />
                </div>
                <Button onClick={() => sendMessage(inputValue)}>
                  <Send className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
