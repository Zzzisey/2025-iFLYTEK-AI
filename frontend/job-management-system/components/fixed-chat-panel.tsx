"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Send, Paperclip, FileText, HelpCircle, TrendingUp, Target, Lightbulb, Sparkles, X, Plus, Clock } from "lucide-react"
import type { JobFile, JobFolder } from "@/types/job"
import { useAuth } from "@/hooks/AuthContext"
import { v4 as uuidv4 } from "uuid"
import { apiRequest, sendChatMessage, sendChatMessageStream } from "@/lib/api";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { getConversations, getConversationMessages } from "@/lib/api"
import ReactMarkdown from "react-markdown"

interface FixedChatPanelProps {
  draggedItems: { type: "jobs" | "folder"; jobs: JobFile[]; folder?: JobFolder } | null
  onDragEnd: () => void
  allJobs: JobFile[]
  currentJobs: JobFile[]
  analysisState: {
    mode: "global" | "job" | "folder"
    jobs: JobFile[]
    folders?: JobFolder[]
  } | null
  onAnalysisStateChange: (
    state: {
      mode: "global" | "job" | "folder"
      jobs: JobFile[]
      folders?: JobFolder[]
    } | null,
  ) => void
}

interface Message {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  mode: "global" | "job" | "folder"
  jobInfo?: JobFile[]
  folderInfo?: JobFolder
}

export function FixedChatPanel({
  draggedItems,
  onDragEnd,
  allJobs,
  currentJobs,
  analysisState,
  onAnalysisStateChange,
}: FixedChatPanelProps) {
  const { user } = useAuth()
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      type: "assistant",
      content:
        "你好！我是你的校招教练。你可以：\n\n• 拖拽岗位\n• 拖拽文件夹\n• 直接向我提问！\n\n有什么我可以帮助你的吗？",
      timestamp: new Date(),
      mode: "global",
    },
  ])
  const [inputValue, setInputValue] = useState("")
  const [isDragOver, setIsDragOver] = useState(false)
  const [isSending, setIsSending] = useState(false)

  const currentMode = analysisState?.mode || "global"
  const analysisJobs = analysisState?.jobs || []
  const analysisFolders = analysisState?.folders || []
  const mainFolder = analysisFolders[0] || null

  // 处理拖拽 - 整个面板都可以接收拖拽
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    // 只有当鼠标真正离开整个面板时才取消高亮
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX
    const y = e.clientY

    if (x < rect.left || x > rect.right || y < rect.top || y > rect.bottom) {
      setIsDragOver(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)

    if (draggedItems) {
      if (draggedItems.type === "jobs") {
        // 岗位分析叠加逻辑保持不变
        if (currentMode === "job") {
          const existingJobIds = new Set(analysisJobs.map((job) => job.id))
          const newJobsToAdd = draggedItems.jobs.filter((job) => !existingJobIds.has(job.id))

          if (newJobsToAdd.length > 0) {
            const updatedJobs = [...analysisJobs, ...newJobsToAdd]
            const newState = {
              mode: "job" as const,
              jobs: updatedJobs,
            }
            onAnalysisStateChange(newState)
          }
        } else {
          // 切换到岗位分析模式（无自动消息）
          const existingJobIds = new Set(analysisJobs.map((job) => job.id))
          const newJobsToAdd = draggedItems.jobs.filter((job) => !existingJobIds.has(job.id))
          const updatedJobs = [...analysisJobs, ...newJobsToAdd]
          const newState = {
            mode: "job" as const,
            jobs: updatedJobs,
          }
          onAnalysisStateChange(newState)
        }
      } else if (draggedItems.type === "folder" && draggedItems.folder) {
        // 文件夹分析叠加逻辑
        if (currentMode === "folder") {
          // 合并文件夹和岗位，彻底去重
          const folderMap = new Map(analysisFolders.map(f => [f.id, f]))
          folderMap.set(draggedItems.folder.id, draggedItems.folder)
          const newFolders = Array.from(folderMap.values())
          const existingJobIds = new Set(analysisJobs.map((job) => job.id))
          const newJobsToAdd = draggedItems.jobs.filter((job) => !existingJobIds.has(job.id))
          const updatedJobs = [...analysisJobs, ...newJobsToAdd]
          const newState = {
            mode: "folder" as const,
            jobs: updatedJobs,
            folders: newFolders,
          }
          onAnalysisStateChange(newState)
        } else {
          // 切换到文件夹分析模式（无自动消息），保证 folders 唯一
          const uniqueFolders = [draggedItems.folder]
          onAnalysisStateChange({
            mode: "folder" as const,
            jobs: draggedItems.jobs,
            folders: uniqueFolders,
          })
        }
      }
      onDragEnd()
    }
  }

  const quickActions = {
    global: [
      { icon: TrendingUp, text: "求职进展", action: "根据全部岗位的申请进度，写求职建议报告" },
      { icon: Target, text: "推荐岗位", action: "推荐现有岗位中最匹配我技能与能力的岗位" },
      { icon: Lightbulb, text: "优化策略", action: "基于现有求职情况，给出提升我的整体求职竞争力的策略建议" },
    ],
    job: [
      { icon: FileText, text: "简历匹配", action: "分析我的简历与该岗位的匹配情况" },
      { icon: HelpCircle, text: "求职侦探", action: "搜索一下企业的最新报道，分析该企业存在的就业风险" },
      { icon: Sparkles, text: "面试准备", action: "针对该岗位生成10道面试问题并给出回答策略" },
    ],
    folder: [
      { icon: TrendingUp, text: "进展分析", action: "分析文件夹内求职进展，分析现有岗位取舍，给出调整求职策略" },
      { icon: Target, text: "岗位对比", action: "对文件夹内各个岗位进行对比分析" },
      { icon: Lightbulb, text: "策略建议", action: "怎样提升该文件夹中岗位的申请效率" },
    ],
  }

  // conversationId 由后端生成
  const [conversationId, setConversationId] = useState<number | null>(null)

  // 新增：初始化新会话时从后端获取 conversation_id
  const startNewConversation = async () => {
    try {
      const data = await apiRequest("/chat/conversation/", {
        method: "POST"
      });
      if (data.conversation_id) {
        setConversationId(data.conversation_id)
      } else {
        throw new Error(data.message || "无法创建新会话")
      }
    } catch (e: any) {
      alert("新会话创建失败: " + (e.message || e))
    }
  }

  // 首次加载时自动创建新会话
  useEffect(() => {
    if (conversationId === null) {
      startNewConversation()
    }
  }, [conversationId])

  const sendMessage = async (content: string) => {
    if (!content.trim() || !user?.id || conversationId === null || isSending) return
    setIsSending(true)

    const userMessage: Message = {
      id: Date.now().toString(),
      type: "user",
      content: content.trim(),
      timestamp: new Date(),
      mode: currentMode,
      jobInfo: analysisJobs.length > 0 ? analysisJobs : undefined,
      folderInfo: mainFolder || undefined,
    }

    setMessages((prev) => [...prev, userMessage])
    setInputValue("")

    // 构造请求体
    let jobs = undefined
    let folders = undefined
    if (currentMode === "job") {
      jobs = analysisJobs.map((job) => String(job.id))
    } else if (currentMode === "folder") {
      folders = analysisFolders.map((folder) => String(folder.id))
    }

    // 流式 assistant 消息
    const assistantMsgId = (Date.now() + 1).toString()
    const assistantMessage: Message = {
      id: assistantMsgId,
      type: "assistant",
      content: "",
      timestamp: new Date(),
      mode: currentMode,
      jobInfo: analysisJobs.length > 0 ? analysisJobs : undefined,
      folderInfo: mainFolder || undefined,
    }
    setMessages((prev) => [...prev, assistantMessage])

    try {
      const stream = await sendChatMessageStream({
        message: content.trim(),
        mode: currentMode,
        jobs,
        folders,
        user: String(user.id),
        conversation_id: String(conversationId),
      })
      let fullReply = ""
      for await (const chunk of stream) {
        fullReply += chunk
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMsgId ? { ...msg, content: fullReply } : msg
          )
        )
      }
      // 最终时间戳可用当前时间
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMsgId ? { ...msg, timestamp: new Date() } : msg
        )
      )
      setIsSending(false)
    } catch (e: any) {
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMsgId
            ? {
                ...msg,
                content: "AI 服务暂时不可用，请稍后再试。\n" + (e.message || e),
                timestamp: new Date(),
              }
            : msg
        )
      )
      setIsSending(false)
    }
  }

  // 新对话功能
  const welcomeMessage: Message = {
    id: Date.now().toString(),
    type: "assistant",
    content:
      "你好！我是你的校招教练。你可以：\n\n• 拖拽岗位\n• 拖拽文件夹\n• 直接向我提问！\n\n有什么我可以帮助你的吗？",
    timestamp: new Date(),
    mode: "global",
  }

  const handleNewChat = () => {
    setMessages([welcomeMessage])
    onAnalysisStateChange(null)
    setConversationId(null) // 触发 useEffect 重新创建新会话
  }

  // 历史对话弹窗
  const [historyOpen, setHistoryOpen] = useState(false)
  const [historyList, setHistoryList] = useState<any[]>([])
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historySearch, setHistorySearch] = useState("")
  const [historyError, setHistoryError] = useState("")

  // 获取历史对话
  const fetchHistory = async () => {
    setHistoryLoading(true)
    setHistoryError("")
    try {
      const res = await getConversations()
      setHistoryList(res.conversations || [])
    } catch (e: any) {
      setHistoryError(e.message || "获取历史对话失败")
    } finally {
      setHistoryLoading(false)
    }
  }

  // 打开历史对话弹窗
  const handleHistoryClick = () => {
    setHistoryOpen(true)
    fetchHistory()
  }

  // 切换会话
  const handleSelectConversation = async (conv: any) => {
    setHistoryOpen(false)
    setConversationId(conv.id)
    // 拉取消息摘要
    try {
      const msgRes = await getConversationMessages(conv.id)
      // 只取前10条
      const msgs = (msgRes.messages || []).slice(0, 10)
      // 转换为 Message[]
      setMessages(
        msgs.map((m: any) => ({
          id: String(m.id),
          type: m.sender === "user" ? "user" : "assistant",
          content: m.content,
          timestamp: new Date(m.sent_time),
          mode: m.mode || "global",
        }))
      )
    } catch (e) {
      setMessages([
        {
          id: "1",
          type: "assistant",
          content: "加载历史消息失败",
          timestamp: new Date(),
          mode: "global",
        },
      ])
    }
    onAnalysisStateChange(null)
  }

  const switchToGlobalMode = () => {
    onAnalysisStateChange(null)
  }

  // 修正 id 类型为 number
  const removeJob = (jobId: number) => {
    if (!analysisState) return

    const updatedJobs = analysisJobs.filter((job) => job.id !== jobId)
    if (updatedJobs.length === 0) {
      switchToGlobalMode()
    } else {
      onAnalysisStateChange({
        ...analysisState,
        jobs: updatedJobs,
      })
    }
  }

  const removeFolder = (folderId: number) => {
    if (!analysisState || !analysisFolders.length) return
    // 移除该文件夹
    const updatedFolders = analysisFolders.filter((f) => f.id !== folderId)
    // 移除属于该文件夹的岗位
    const updatedJobs = analysisJobs.filter((job) => job.folder_id !== folderId)
    if (updatedFolders.length === 0) {
      switchToGlobalMode()
    } else {
      onAnalysisStateChange({
        ...analysisState,
        jobs: updatedJobs,
        folders: updatedFolders,
      })
    }
  }

  const getModeInfo = () => {
    if (currentMode === "global") {
      return { badge: "全局分析", color: "bg-blue-100 text-blue-800" }
    } else if (currentMode === "folder") {
      return { badge: "文件夹分析", color: "bg-purple-100 text-purple-800" }
    } else {
      return { badge: "岗位分析", color: "bg-green-100 text-green-800" }
    }
  }

  const modeInfo = getModeInfo()

  return (
    <div
      className={`fixed right-0 top-16 bottom-0 w-96 bg-white border-l border-gray-200 flex flex-col z-30 transition-all duration-200 ${
        isDragOver ? "bg-blue-50 border-l-blue-300" : ""
      }`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      {/* 拖拽提示覆盖层 */}
      {isDragOver && (
        <div className="absolute inset-0 bg-blue-100 bg-opacity-80 flex items-center justify-center z-50 pointer-events-none">
          <div className="text-center">
            <div className="w-16 h-16 bg-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
              {currentMode === "job" ? (
                <Plus className="w-8 h-8 text-white" />
              ) : (
                <Target className="w-8 h-8 text-white" />
              )}
            </div>
            <p className="text-lg font-semibold text-blue-700">
              {currentMode === "job" ? "添加到当前分析" : "开始分析"}
            </p>
            <p className="text-sm text-blue-600">{currentMode === "job" ? "将与现有岗位一起分析" : "松开以开始分析"}</p>
          </div>
        </div>
      )}

      {/* 头部 */}
      <div className="p-4 border-b border-gray-200 ">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <h3 className="font-semibold text-gray-900">和教练对话</h3>
            <Badge className={modeInfo.color}>{modeInfo.badge}</Badge>
          </div>
          <div className="flex items-center space-x-2">
            <Button variant="ghost" size="icon" onClick={handleNewChat} title="新对话">
              <Plus className="w-5 h-5" />
            </Button>
            <Button variant="ghost" size="icon" onClick={handleHistoryClick} title="历史对话">
              <Clock className="w-5 h-5" />
            </Button>
            {currentMode !== "global" && (
              <Button variant="ghost" size="sm" onClick={switchToGlobalMode}>
                切换到全局
              </Button>
            )}
          </div>
        </div>

        {/* 拖拽区域 - 只在全局模式下显示 */}
        {/* {currentMode === "global" && (
          <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg">
            <div className="text-center">
              <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-2">
                <Target className="w-6 h-6 text-gray-400" />
              </div>
              <p className="text-sm text-gray-600">拖拽岗位或文件夹到这里</p>
            </div>
          </div>
        )} */}

        {/* 当前分析对象信息 - 调整布局 */}
        {currentMode !== "global" && (
          <div className="mt-2 flex flex-wrap gap-2 items-center">
            {currentMode === "folder" && analysisFolders.length > 0 ? (
              <div className="flex flex-wrap gap-2 items-center">
                {/* 文件夹 badge 支持自动换行，每个可单独移除 */}
                {analysisFolders.map((folder) => (
                  <Badge
                    key={folder.id}
                    variant="outline"
                    className="text-xs bg-purple-50 text-purple-700 border-purple-200 whitespace-nowrap flex items-center pr-1"
                  >
                    <span className="truncate max-w-[90px]">📁 {folder.folder_name}</span>
                    <button
                      onClick={() => removeFolder(folder.id)}
                      className="hover:bg-purple-200 rounded-full p-0.5 ml-1"
                      title="移除该文件夹"
                    >
                      <X className="w-2.5 h-2.5" />
                    </button>
                  </Badge>
                ))}
                <span className="text-xs text-gray-500 ml-2">共{analysisJobs.length}岗位</span>
              </div>
            ) : (
              <div className="space-y-1">
                <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                  <span>拖拽更多岗位到此面板可叠加分析</span>
                </div>
                <div className="flex flex-wrap gap-1 max-h-16 overflow-y-auto">
                  {analysisJobs.map((job) => (
                    <Badge
                      key={job.id}
                      variant="outline"
                      className="text-xs bg-green-50 text-green-700 border-green-200 px-2 py-0.5 flex items-center space-x-1 max-w-32"
                    >
                      <span className="truncate">
                        {job.position_name} - {job.workplace}
                      </span>
                      <button onClick={() => removeJob(job.id)} className="hover:bg-green-200 rounded-full p-0.5 ml-1">
                        <X className="w-2.5 h-2.5" />
                      </button>
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

      </div>

      {/* 消息列表 */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div key={message.id} className={`flex ${message.type === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[85%] rounded-lg p-3 ${
                message.type === "user"
                  ? message.mode === "job"
                    ? "bg-green-500 text-white"
                    : message.mode === "folder"
                      ? "bg-purple-500 text-white"
                      : "bg-blue-500 text-white"
                  : "bg-gray-100 text-gray-900"
              }`}
            >
              {message.type === "assistant" && (
                <div className="flex items-center space-x-2 mb-1">
                  <Badge
                    variant="outline"
                    className={`text-xs ${
                      message.mode === "job"
                        ? "border-green-300 text-green-700"
                        : message.mode === "folder"
                          ? "border-purple-300 text-purple-700"
                          : "border-blue-300 text-blue-700"
                    }`}
                  >
                    {message.mode === "job" ? "岗位分析" : message.mode === "folder" ? "文件夹分析" : "全局分析"}
                  </Badge>
                </div>
              )}
              <p className="text-sm whitespace-pre-wrap">
                {message.type === "assistant" && message.content === "" ? (
                  "思考中..."
                ) : message.type === "assistant" ? (
                  <ReactMarkdown
                    components={{
                      h1: ({node, ...props}) => <h1 className="text-lg font-bold mt-2 mb-1" {...props} />,
                      h2: ({node, ...props}) => <h2 className="text-base font-semibold mt-2 mb-1" {...props} />,
                      h3: ({node, ...props}) => <h3 className="text-base font-semibold mt-2 mb-1" {...props} />,
                      ul: ({node, ...props}) => <ul className="list-disc pl-5 my-1" {...props} />,
                      ol: ({node, ...props}) => <ol className="list-decimal pl-5 my-1" {...props} />,
                      li: ({node, ...props}) => <li className="mb-0.5" {...props} />,
                      strong: ({node, ...props}) => <strong className="font-bold" {...props} />,
                      code: ({node, ...props}) => <code className="bg-gray-100 px-1 rounded text-xs" {...props} />,
                      p: ({node, ...props}) => <p className="mb-1" {...props} />,
                      a: ({node, ...props}) => <a className="text-blue-600 underline" target="_blank" rel="noopener noreferrer" {...props} />,
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                ) : (
                  message.content
                )}
              </p>
              <p
                className={`text-xs mt-1 ${
                  message.type === "user"
                    ? message.mode === "job"
                      ? "text-green-100"
                      : message.mode === "folder"
                        ? "text-purple-100"
                        : "text-blue-100"
                    : "text-gray-500"
                }`}
              >
                {message.timestamp.toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* 输入框和快捷操作 */}
      <div className="p-4 border-t border-gray-200 space-y-3">
        {/* 快捷操作 - 横向排列 */}
        <div className="flex space-x-2 overflow-x-auto">
          {quickActions[currentMode].map((action, index) => (
            <Button
              key={index}
              variant="outline"
              size="sm"
              className="flex-shrink-0 text-xs px-3 py-1"
              onClick={() => sendMessage(action.action)}
              disabled={isSending}
            >
              <action.icon className="w-3 h-3 mr-1" />
              {action.text}
            </Button>
          ))}
        </div>

        {/* 输入框 */}
        <div className="flex space-x-2">
          <div className="flex-1 relative">
            <Input
              placeholder={
                currentMode === "job"
                  ? "询问岗位相关问题..."
                  : currentMode === "folder"
                    ? "询问文件夹分析问题..."
                    : "询问全局分析问题..."
              }
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && sendMessage(inputValue)}
              className="pr-10"
              disabled={isSending}
            />
            <Button variant="ghost" size="sm" className="absolute right-1 top-1/2 transform -translate-y-1/2" disabled={isSending}>
              <Paperclip className="w-4 h-4" />
            </Button>
          </div>
          <Button onClick={() => sendMessage(inputValue)} disabled={isSending}>
            <Send className="w-4 h-4" />
          </Button>
        </div>
      </div>
      <Dialog open={historyOpen} onOpenChange={setHistoryOpen}>
        <DialogContent className="max-w-xl w-full">
          <DialogHeader>
            <DialogTitle>历史对话</DialogTitle>
          </DialogHeader>
          <div className="mb-2">
            <Input
              placeholder="搜索对话..."
              value={historySearch}
              onChange={e => setHistorySearch(e.target.value)}
              className="mb-2"
            />
          </div>
          <div className="max-h-80 overflow-y-auto space-y-2">
            {historyLoading ? (
              <div className="text-center text-gray-400 py-8">加载中...</div>
            ) : historyError ? (
              <div className="text-center text-red-500 py-8">{historyError}</div>
            ) : historyList.length === 0 ? (
              <div className="text-center text-gray-400 py-8">暂无历史对话</div>
            ) : (
              historyList
                .filter(c => !historySearch || String(c.id).includes(historySearch))
                .map(conv => (
                  <div
                    key={conv.id}
                    className="p-3 rounded-lg border hover:bg-gray-50 cursor-pointer"
                    onClick={() => handleSelectConversation(conv)}
                  >
                    <div className="font-medium text-base text-gray-900 truncate">对话 {conv.id}</div>
                    <div className="text-xs text-gray-500 truncate mt-1" style={{fontSize:'13px',lineHeight:'18px',maxWidth:'100%'}}>
                      {/* 这里可扩展为摘要，现只显示创建时间 */}
                      {conv.created_at ? new Date(conv.created_at).toLocaleString() : ""}
                    </div>
                  </div>
                ))
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}
